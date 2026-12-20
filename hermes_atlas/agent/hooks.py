"""Lifecycle hooks.

``pre_llm_call`` closes the loop between a canvas and the conversation that made it: when the
user ticks, edits or saves a canvas the agent created, the next turn of that conversation
carries one short note saying so. The note is appended to the user message for that turn only
(Hermes never persists it) and each change is announced once.

Hook callbacks receive keyword arguments and must accept ``**kwargs``: Hermes adds fields over time.
"""
import logging

from ..runtime import database_path
from . import surfaces

logger = logging.getLogger(__name__)


def _describe(change):
    if change["kind"] == "revision":
        detail = f"the user saved revision {change['revision']} (you last wrote revision {change['agent_revision']})"
    else:
        detail = "the user has unsaved changes (ticks, answers, selections or edits)"
    head = f'- "{change["title"]}" (id {change["id"]}): {detail}'
    bullets = change.get("changes") or []
    if not bullets:
        return head
    return head + "\n" + "\n".join(f"  * {line}" for line in bullets)


def user_changes_note(changes):
    lines = "\n".join(_describe(change) for change in changes)
    has_details = any(change.get("changes") for change in changes)
    guidance = (
        "Answer from this summary when sufficient; call atlas_get(id, blocks=[...]) only if you need block JSON to update it."
        if has_details
        else "Read the current content with atlas_get(id, view='outline' or blocks=[...]) before you refer to it or update it."
    )
    return "[Atlas] The user changed canvases you created in this conversation:\n" + lines + "\n" + guidance


def _already_in_user_message(change, text):
    if not isinstance(text, str) or not text:
        return False
    title = change.get("title") or ""
    if not title or title not in text:
        return False
    lower = text.lower()
    return "atualizei o canvas" in lower or "updated the canvas" in lower


def _db_signature(database):
    """Scope negative lookups by file identity, including replacement and WAL checkpoints."""
    def stamp(path):
        st = path.stat()
        return st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size

    try:
        primary = stamp(database)
        try:
            wal = stamp(database.with_name(database.name + "-wal"))
        except FileNotFoundError:
            wal = None
        return str(database), primary, wal
    except OSError:
        return None


def make_pre_llm_call(settings):
    from threading import Lock
    from time import monotonic
    lock = Lock()
    clean = {}

    def changes_for(sessions):
        database = database_path(create=False)
        before = _db_signature(database)
        if before is None:
            return []
        key = (before, tuple(sessions))
        with lock:
            if clean.get(key, 0) > monotonic():
                return []
        from ..storage.store import Store
        changes = Store().user_changes(sessions)
        if not changes and before == _db_signature(database):
            with lock:
                if len(clean) >= 256:
                    clean.clear()
                clean[key] = monotonic() + 30
        return changes

    def atlas_pre_llm_call(session_id="", **kwargs):
        notes = []
        user_message = kwargs.get("user_message") or kwargs.get("message") or kwargs.get("user_task") or ""
        try:
            if settings.context_hints:
                ids = [s for s in (session_id, kwargs.get("conversation_id"), kwargs.get("parent_session_id"),
                                   surfaces.current_session_key(kwargs)) if isinstance(s, str) and s]
                if ids:
                    changes = [c for c in changes_for(list(dict.fromkeys(ids))) if not _already_in_user_message(c, user_message)]
                    if changes:
                        notes.append(user_changes_note(changes))
        except Exception as exc:
            logger.debug("Canvas edits unavailable (%s)", type(exc).__name__)

        try:
            if (isinstance(user_message, str) and user_message and settings.proactive_visual_routing
                    and getattr(settings, "reply_style", "auto") != "text"):
                from . import intent
                surface = (str(kwargs.get("platform") or kwargs.get("surface") or "").strip().lower()
                           or surfaces.current_surface(None))
                hint = intent.proactive_visual_note(user_message, surface=surface)
                if hint:
                    notes.append(hint)
        except Exception as exc:
            logger.debug("Visual routing unavailable (%s)", type(exc).__name__)
        return {"context": "\n\n".join(notes)} if notes else None

    return atlas_pre_llm_call
