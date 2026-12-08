import asyncio
import logging
import time
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import HTTPException
from . import gateway
from ..chat.delivery import FAILURE_NOTICE, present_event, present_reply
from ..chat.activity import step_event, summarize
from .protocol import extract, resolve_directive

logger = logging.getLogger(__name__)

TERMINAL = {'completed', 'failed', 'cancelled', 'interrupted'}
_WAITING = {'waiting_for_approval', 'waiting_for_clarification'}
_tasks = {}
_retry_after = {}


def _visible_event(event):
    kind = event.get('type') or event.get('event')
    if not isinstance(kind, str):
        return None
    if kind.startswith(('tool.', 'subagent.')):
        return step_event(event)
    return present_event(event)


def public(run):
    from .preview import decorate_live
    snapshot = {k: v for k, v in run.items() if k not in {'payload', 'request_hash', 'retry_window', 'terminal_output', 'events_truncated'}}
    if snapshot.get('events'):
        events = snapshot['events']
        snapshot['events'] = [item for event in events if (item := _visible_event(event)) is not None]
        activity = summarize(events, limited=run.get('events_truncated', len(events) >= 60), terminal=run['status'] in TERMINAL)
        if activity:
            snapshot['activity'] = activity
    return present_reply(snapshot, 'text') if run['status'] in TERMINAL else decorate_live(snapshot)


def ensure(store, id):
    key = (str(store.path), store.scope, id)
    if key in _tasks and not _tasks[key].done():
        return
    backoff = _retry_after.get(key)
    if backoff and time.monotonic() < backoff[1]:
        return
    task = asyncio.create_task(follow(store, id))
    _tasks[key] = task
    task.add_done_callback(lambda done: _tasks.pop(key, None) if _tasks.get(key) is done else None)


async def shutdown():
    tasks = list(_tasks.values())
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    _tasks.clear()
    _retry_after.clear()


async def follow(store, id):
    key = (str(store.path), store.scope, id)
    run = await asyncio.to_thread(store.doc, 'run', id)
    if not run or run['status'] in TERMINAL or run['status'] == 'unknown':
        _retry_after.pop(key, None)
        return
    stream_task = None
    stream_revision = 0
    terminal_seen = False
    terminal_event = asyncio.Event()
    def append_event(event):
        current = run['events']
        if len(current) >= 60:
            run['events_truncated'] = True
        run['events'] = current[-59:] + [event]
    async def persist():
        # Serialize a coherent snapshot; the SSE reader runs concurrently.
        return await asyncio.to_thread(store.checkpoint, run.copy())
    async def consume():
        nonlocal stream_revision, terminal_seen
        try:
            async for event in gateway.events(run['remote_id'], run.get('last_seq', -1)):
                seq = event.get('seq')
                if isinstance(seq, int):
                    if seq <= run.get('last_seq', -1):
                        continue
                    run['last_seq'] = seq
                kind = event.get('type') or event.get('event', '')
                if not isinstance(kind, str):
                    continue
                if kind == 'message.delta':
                    delta = event.get('delta')
                    if isinstance(delta, str):
                        run['text'] = (run['text'] + delta)[-1_000_000:]
                elif kind in ('run.completed','run.failed','run.cancelled','run.interrupted'):
                    if kind == 'run.completed' and isinstance(event.get('output'), str):
                        run['terminal_output'] = event['output']
                    terminal_seen = True
                    stream_revision += 1
                    terminal_event.set()
                    return
                elif kind == 'message.interim' and not event.get('already_streamed'):
                    visible = present_event(event)
                    if visible is not None:
                        append_event(visible)
                elif kind.startswith(('tool.', 'subagent.', 'approval.', 'clarify.')):
                    visible = _visible_event(event)
                    if visible is not None:
                        append_event(visible)
                stream_revision += 1
                # Persist at the polling cadence below; avoid one SQLite write per token.
        except (Exception,):
            # Polling is authoritative when the transient event buffer has expired.
            return
    try:
        if not run['remote_id']:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(run['created'])).total_seconds()
            if age >= run.get('retry_window', 23 * 3600):
                run.update(status='unknown', warning='A admissão ficou sem confirmação e a janela segura de repetição expirou. Verifique a sessão no Hermes antes de continuar.')
                await persist()
                _retry_after.pop(key, None)
                return
            result = await gateway.request('POST', '/runs', {k: v for k, v in run['payload'].items() if not k.startswith('_atlas_')}, key='atlas-' + store.scope + '-' + id)
            remote = result.get('run_id')
            if not isinstance(remote, str) or not remote.startswith('run_') or len(remote) > 150:
                raise HTTPException(502, 'O gateway não retornou uma identidade de execução válida.')
            # A replay can return 'completed' before we have its final output.
            # Keep the local run observable until Store.finish commits both records.
            _retry_after.pop(key, None)
            run.update(remote_id=remote, status='running')
            if not await persist():
                return
        stream_task = asyncio.create_task(consume())
        stream_started = time.monotonic()
        failures = 0
        saved_stream_revision = -1
        while True:
            try:
                status = await gateway.request('GET', '/runs/' + run['remote_id'])
                if status.get('run_id') != run['remote_id'] or not isinstance(status.get('status'), str):
                    raise HTTPException(502, 'Estado de execução incompatível.')
                failures = 0
                dirty = bool(run.get('connection_error'))
                for field in ('pending_controls', 'usage', 'runtime', 'admission_id', 'execution_generation', 'session_id'):
                    if field in status and status[field] != run.get(field):
                        run[field] = status[field]
                        dirty = True
                run['connection_error'] = None
                remote_status = status['status']
                if remote_status in TERMINAL:
                    # A terminal GET can precede the last tool receipt or output on SSE.
                    if not terminal_seen and stream_task and not stream_task.done():
                        await asyncio.wait({stream_task}, timeout=0.5)
                    if stream_task:
                        stream_task.cancel()
                        await asyncio.gather(stream_task, return_exceptions=True)
                    final = dict(run, status=remote_status)
                    if not terminal_seen and final.get('events'):
                        final['events_truncated'] = True
                    event_output = final.pop('terminal_output', None)
                    output = status.get('output')
                    if remote_status == 'completed' and output is None:
                        output = event_output
                    final['text'] = output if isinstance(output, str) else ''
                    if remote_status != 'completed' and not final['text']:
                        final['text'] = run['text']
                    if remote_status == 'completed':
                        try:
                            text, canvas, warning = extract(final['text'])
                            if canvas:
                                context = run['payload'].get('_atlas_context')
                                canvas.id = context['id'] if context else 'canvas-' + uuid4().hex
                                expected_rev = context['revision'] if context else 0
                                try:
                                    record = await asyncio.to_thread(store.save, canvas, expected_rev, id)
                                except ValueError:
                                    if context:
                                        canvas.id = 'canvas-' + uuid4().hex
                                        expected_rev = 0
                                        record = await asyncio.to_thread(store.save, canvas, 0, id)
                                    else:
                                        raise
                                await asyncio.to_thread(
                                    store.sync_after_save,
                                    record,
                                    expected_rev if context and record['id'] == context['id'] else None,
                                )
                                session_id = str(run.get('session_id') or run['payload'].get('session_id') or '')
                                await asyncio.to_thread(
                                    store.link_canvas,
                                    record['id'],
                                    record['revision'],
                                    conversation_id=run['conversation_id'],
                                    session_id=session_id,
                                )
                                from .. import events
                                events.canvas_saved(record, 'agent')
                                final['artifact'] = record
                            else:
                                # The model used atlas_ui_render and pointed at the result with ::atlas{...}.
                                text, referenced = await asyncio.to_thread(resolve_directive, text, store.get)
                                if referenced:
                                    final['artifact'] = referenced
                            final.update(text=text, warning=warning)
                            if not text and not final.get('artifact') and not warning:
                                final['delivery'] = 'silent'
                        except ValueError as exc:
                            final.update(status='failed', warning=str(exc))
                            if output is None and run['text']:
                                from .preview import decorate_live
                                preview = decorate_live({'text': run['text']})['text']
                                if preview.strip():
                                    final.update(text=preview, warning='O Hermes confirmou a conclusão sem fornecer a resposta final. O texto exibido é uma prévia recuperada.')
                    else:
                        final['warning'] = final.get('warning') or FAILURE_NOTICE[remote_status]
                    await asyncio.to_thread(store.finish, final)
                    _retry_after.pop(key, None)
                    return
                dirty = dirty or run['status'] != remote_status
                run['status'] = remote_status
                if dirty or stream_revision != saved_stream_revision:
                    saved_stream_revision = stream_revision
                    if not await persist():
                        return
                if remote_status == 'unknown':
                    _retry_after.pop(key, None)
                    return
                if stream_task.done() and time.monotonic() - stream_started > 5:
                    stream_task = asyncio.create_task(consume())
                    stream_started = time.monotonic()
                if not terminal_event.is_set():
                    if remote_status in _WAITING:
                        poll_delay = 2.0
                    elif not stream_task.done():
                        poll_delay = 1.5
                    else:
                        poll_delay = 0.5
                    if not stream_task.done():
                        try:
                            await asyncio.wait_for(terminal_event.wait(), timeout=poll_delay)
                        except TimeoutError:
                            pass
                    else:
                        await asyncio.sleep(poll_delay)
            except HTTPException as exc:
                failures += 1
                if run.get('connection_error') != str(exc.detail):
                    run['connection_error'] = str(exc.detail)
                    if not await persist():
                        return
                if failures >= 3:
                    return  # A subsequent GET resumes observation, never inference.
                await asyncio.sleep(min(failures * 2, 5))
    except HTTPException as exc:
        run['connection_error'] = str(exc.detail)
        if exc.status_code in {400,401,403,409,429} and not run['remote_id']:
            run.update(status='failed', warning=str(exc.detail))
            await asyncio.to_thread(store.finish, run)
            _retry_after.pop(key, None)
        else:
            if not run['remote_id']:
                attempts = (_retry_after.get(key, (0, 0.0))[0]) + 1
                _retry_after[key] = (attempts, time.monotonic() + min(30.0, 2.0 * (2 ** min(attempts - 1, 4))))
            await persist()
    except Exception:
        logger.exception("Atlas failed to follow run %s", id)
        run['connection_error'] = 'Falha ao acompanhar a execução. Reabra a conversa para consultar o estado no Hermes.'
        if not run['remote_id']:
            attempts = (_retry_after.get(key, (0, 0.0))[0]) + 1
            _retry_after[key] = (attempts, time.monotonic() + min(30.0, 2.0 * (2 ** min(attempts - 1, 4))))
        await persist()
    finally:
        if stream_task:
            stream_task.cancel()
            await asyncio.gather(stream_task, return_exceptions=True)
