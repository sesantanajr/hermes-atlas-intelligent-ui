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


def make_pre_llm_call(settings):
    def atlas_pre_llm_call(session_id="", **kwargs):
        try:
            user_message = kwargs.get("user_message") or kwargs.get("message") or ""
            notes = []

            if settings.context_hints:
                session_key = surfaces.current_session_key(kwargs)
                sessions = [
                    value
                    for value in (session_id, kwargs.get("conversation_id"), kwargs.get("parent_session_id"), session_key)
                    if isinstance(value, str) and value
                ]
                if sessions:
                    database = database_path(create=False)
                    if database.is_file():
                        from ..storage.store import Store

                        changes = Store().user_changes(sessions)
                        changes = [c for c in changes if not _already_in_user_message(c, user_message)]
                        if changes:
                            notes.append(user_changes_note(changes))

            if settings.proactive_visual_routing and isinstance(user_message, str) and user_message:
                from . import intent

                surface = (
                    str(kwargs.get("platform") or kwargs.get("surface") or "").strip().lower()
                    or surfaces.current_surface(None)
                )
                visual_hint = intent.proactive_visual_note(user_message, surface=surface)
                if visual_hint:
                    notes.append(visual_hint)

            return {"context": "\n\n".join(notes)} if notes else None
        except Exception as exc:  # a hook must never disturb the turn
            logger.debug("Atlas pre_llm_call skipped: %s", exc)
            return None
    return atlas_pre_llm_call
