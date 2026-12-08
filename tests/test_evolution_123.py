"""Regression tests for Atlas Intelligent UI v1.2.3 token efficiency, streaming & stability fixes."""
from __future__ import annotations

import asyncio
import json
import threading
import time
from pathlib import Path
from uuid import uuid4

import httpx
from fastapi import HTTPException
from fastapi.testclient import TestClient

from hermes_atlas.agent import rpc
from hermes_atlas.changes import changed_block_ids, meaningful_canvas
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.server import app as atlas_app, gateway, runs
from hermes_atlas.storage.store import Store
from tests.test_token_efficiency_122 import make_host

ROOT = Path(__file__).resolve().parents[1]
BASE = "/api/plugins/atlas-intelligent-ui"


def _sample_canvas():
    return {
        "title": "Painel Q4",
        "description": "Dados de teste.",
        "blocks": [
            {"type": "table", "id": "tbl", "title": "Custos", "columns": ["Item", "Valor"], "rows": [["API", "100"], ["DB", "200"]]},
            {"type": "checklist", "id": "chk", "title": "Passos", "items": ["Revisar", "Publicar"]},
        ],
    }


def test_view_only_draft_and_workspace_clicks_never_trigger_pre_llm_call_or_unsaved_flag():
    ctx = make_host()
    created = ctx.call("atlas_ui_render", {"canvas": _sample_canvas()})
    cid = created["id"]
    store = Store()
    base = store.get(cid)["canvas"]

    # Sorting/filtering a table is strictly view-only.
    view_only = Canvas.model_validate({
        **base,
        "state": {"tbl": {"query": "API", "sort_column": 1, "sort_reverse": True}},
    })
    store.save_draft(view_only, 1)
    assert meaningful_canvas(view_only.model_dump(mode="json")) == meaningful_canvas(base)
    assert changed_block_ids(base, view_only.model_dump(mode="json")) == []
    assert ctx.fire("pre_llm_call", session_id=ctx.session_id) == []

    # atlas_ui_get must not flag view-only clicks as unsaved user edits.
    outline = ctx.call("atlas_ui_get", {"id": cid, "view": "outline"})
    assert "unsaved_user_changes" not in outline
    assert "changed_blocks" not in outline

    # Same for workspace-level view-only clicks.
    store.discard_draft(cid)
    store.save_workspace({"chat_id": None, "canvas": view_only.model_dump(mode="json"), "revision": 1, "theme": "system", "locale": "auto"}, {})
    assert ctx.fire("pre_llm_call", session_id=ctx.session_id) == []


def test_pre_llm_call_deduplicates_when_user_message_already_carries_canvas_summary():
    ctx = make_host()
    created = ctx.call("atlas_ui_render", {"canvas": _sample_canvas()})
    cid = created["id"]
    store = Store()
    base = store.get(cid)["canvas"]
    edited = Canvas.model_validate({**base, "state": {"chk": {"checked": [0]}}})
    store.save_draft(edited, 1)

    # Clicking "Enviar alterações ao chat" places the summary directly in user_message.
    msg = 'Atualizei o canvas “Painel Q4”:\n- Em “Passos”, marquei: Revisar.'
    hints = ctx.fire("pre_llm_call", session_id=ctx.session_id, user_message=msg)
    assert hints == []


def test_create_run_deduplicates_repeated_saved_and_unsaved_canvas_and_marks_seen(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("ATLAS_HERMES_URL", "http://127.0.0.1:8642")

    captured = []

    def handler(request: httpx.Request):
        if request.url.path.endswith("/capabilities"):
            return httpx.Response(200, json={
                "object": "hermes.api_server.capabilities",
                "platform": "hermes-agent",
                "model": "test-model",
                "features": {
                    "run_submission": True,
                    "run_status": True,
                    "run_events_sse": True,
                    "run_stop": True,
                    "runs_idempotency": {"durable": True, "retention_seconds": 3600},
                },
            })
        if request.url.path.endswith("/runs"):
            body = json.loads(request.content)
            captured.append(body)
            return httpx.Response(202, json={"run_id": f"run_{len(captured)}", "status": "completed"})
        if request.url.path.endswith("/events"):
            return httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if "/runs/run_" in request.url.path:
            rid = request.url.path.rsplit("/", 1)[-1]
            return httpx.Response(200, json={"run_id": rid, "status": "completed", "output": "ok"})
        return httpx.Response(404)

    monkeypatch.setattr(gateway, "client", lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    gateway._capabilities.clear()

    store = Store()
    saved = store.save(Canvas.model_validate({"id": "c-dedup", **_sample_canvas()}), 0)
    chat_id = str(uuid4())
    session_id = f"atlas-{store.scope}-{chat_id}"
    store.link_canvas(saved["id"], saved["revision"], conversation_id=chat_id, session_id=session_id)

    edited_canvas = {**saved["canvas"], "state": {"chk": {"checked": [0]}}}
    store.save_workspace(
        {"chat_id": chat_id, "canvas": edited_canvas, "revision": 1, "theme": "system", "locale": "auto"},
        {},
    )

    def submit_and_wait(browser, payload):
        r = browser.post(BASE + "/runs", json=payload)
        assert r.status_code == 202, r.text
        run_id = r.json()["id"]
        for _ in range(40):
            if browser.get(BASE + "/runs/" + run_id).json()["status"] == "completed":
                break
            time.sleep(0.02)

    headers = {"X-Atlas-Token": atlas_app.app.state.access_token}
    with TestClient(atlas_app.app, base_url="http://127.0.0.1:8643", headers=headers) as browser:
        # Turn 1: saved canvas with unsaved edits -> sends concise outline + diff AND calls mark_seen.
        submit_and_wait(browser, {
            "request_id": str(uuid4()),
            "conversation_id": chat_id,
            "input": "Comente o que marquei",
            "context": {"canvas": edited_canvas, "revision": 1},
        })
        assert "Unsaved user edits:" in captured[0]["input"]
        # Because create_run called mark_seen, pre_llm_call must NOT inject the same edits a 2nd time!
        assert store.user_changes([chat_id, session_id]) == []

        # Turn 2: identical open saved canvas -> tiny unchanged marker instead of repeating outline & diffs.
        submit_and_wait(browser, {
            "request_id": str(uuid4()),
            "conversation_id": chat_id,
            "input": "E qual o próximo passo?",
            "context": {"canvas": edited_canvas, "revision": 1},
        })
        assert "[Atlas active canvas unchanged:" in captured[1]["input"]
        assert "Unsaved user edits:" not in captured[1]["input"]
        assert len(captured[1]["input"]) < len(captured[0]["input"])

        # Unsaved canvas (revision=0): Turn 1 sends compact JSON, Turn 2 sends tiny unchanged marker!
        unsaved_chat = str(uuid4())
        unsaved_canvas = {"id": "c-unsaved-123", **_sample_canvas()}
        submit_and_wait(browser, {
            "request_id": str(uuid4()),
            "conversation_id": unsaved_chat,
            "input": "Avalie este rascunho",
            "context": {"canvas": unsaved_canvas, "revision": 0},
        })
        submit_and_wait(browser, {
            "request_id": str(uuid4()),
            "conversation_id": unsaved_chat,
            "input": "Mais uma pergunta",
            "context": {"canvas": unsaved_canvas, "revision": 0},
        })
        assert "Canvas ativo (id=c-unsaved-123, unsaved):" in captured[2]["input"]
        assert "[Atlas active unsaved canvas unchanged:" in captured[3]["input"]
        assert len(captured[3]["input"]) < len(captured[2]["input"]) // 2


def test_workspace_put_compacts_empty_default_interaction_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("ATLAS_HERMES_URL", "http://127.0.0.1:8642")
    headers = {"X-Atlas-Token": atlas_app.app.state.access_token}
    with TestClient(atlas_app.app, base_url="http://127.0.0.1:8643", headers=headers) as browser:
        canvas = {"id": "c-ws", **_sample_canvas(), "state": {"chk": {"checked": [0]}}}
        res = browser.put(BASE + "/workspace", json={"canvas": canvas, "revision": 0, "theme": "dark"})
        assert res.status_code == 200
        stored_state = res.json()["canvas"]["state"]["chk"]
        assert stored_state == {"checked": [0]}


def test_atlas_components_broad_search_is_bounded():
    ctx = make_host()
    res = ctx.call("atlas_ui_components", {"q": "a"})
    assert len(res["matches"]) == 20
    assert res["truncated"] is True
    assert res["total"] > 20


def test_gateway_events_disables_read_timeout(monkeypatch):
    seen_timeouts = []

    class FakeResp:
        def raise_for_status(self):
            return None

        async def aiter_lines(self):
            if False:
                yield ""

    class FakeStreamCtx:
        async def __aenter__(self):
            return FakeResp()

        async def __aexit__(self, *args):
            return False

    class FakeClient:
        def stream(self, method, url, headers=None, timeout=None):
            seen_timeouts.append(timeout)
            return FakeStreamCtx()

    monkeypatch.setattr(gateway, "upstream", lambda: ("http://127.0.0.1:8642", {}))
    monkeypatch.setattr(gateway, "client", lambda: FakeClient())

    async def drain():
        async for _ in gateway.events("run_123"):
            pass

    asyncio.run(drain())
    assert len(seen_timeouts) == 1
    assert isinstance(seen_timeouts[0], httpx.Timeout)
    assert seen_timeouts[0].read is None


def test_runs_ensure_applies_backoff_after_failed_admission(tmp_path, monkeypatch):
    store = Store(tmp_path / "backoff.db")
    rid, cid = str(uuid4()), str(uuid4())
    store.reserve(rid, cid, {"input": "hi"}, "hi")
    attempts = []

    async def failing_request(method, path, *args, **kwargs):
        attempts.append((method, path))
        raise HTTPException(503, "gateway overloaded")

    monkeypatch.setattr(gateway, "request", failing_request)
    runs._tasks.clear()
    runs._retry_after.clear()

    async def exercise():
        runs.ensure(store, rid)
        await asyncio.sleep(0.05)
        # Immediate repeated ensure() calls (as triggered by 450ms GET /runs/{id}) must back off!
        runs.ensure(store, rid)
        runs.ensure(store, rid)
        await asyncio.sleep(0.05)

    asyncio.run(exercise())
    assert len(attempts) == 1


def test_skill_md_separates_strict_block_shapes():
    text = (ROOT / "skills/canvas/SKILL.md").read_text(encoding="utf-8")
    assert "tabs|timeline" not in text
    assert "ranking|waterfall" not in text
    assert "tabs: {items:" in text
    assert "timeline: {items:" in text
    assert "waterfall: {items:" in text
    assert len(text.encode("utf-8")) <= 6500


def test_rpc_run_cancels_task_on_timeout(monkeypatch):
    started = threading.Event()
    cancelled = threading.Event()

    async def slow():
        started.set()
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            cancelled.set()
            raise

    orig_wait = threading.Event.wait

    def fake_wait(self, timeout=None):
        if timeout == 90:
            orig_wait(started, 2.0)
            return False
        return orig_wait(self, timeout)

    monkeypatch.setattr(threading.Event, "wait", fake_wait)
    try:
        try:
            rpc._run(slow())
            raise AssertionError("Expected TimeoutError")
        except TimeoutError:
            pass
    finally:
        monkeypatch.setattr(threading.Event, "wait", orig_wait)

    assert cancelled.wait(2.0), "Timed-out RPC coroutine was not cancelled"
