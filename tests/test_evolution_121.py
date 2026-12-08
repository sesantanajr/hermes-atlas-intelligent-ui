"""Regression and capability tests for the 1.2.1 deep evolution pass."""
import asyncio
import json
import sqlite3
from contextlib import closing
from uuid import uuid4

import httpx
import pytest
from pydantic import ValidationError

from hermes_atlas import catalog
from hermes_atlas.agent import canvas_ops, cli, commands, surfaces
from hermes_atlas.render import render_block, render_canvas
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.server import gateway, protocol, runs
from hermes_atlas.storage.store import Store
from hermes_host import HostContext, registered

BASE_CANVAS = {
    "title": "Orçamento 2026",
    "blocks": [
        {"type": "checklist", "id": "todo", "title": "Tarefas", "items": ["Item 1", "Item 2", "Item 3"]},
        {"type": "table", "id": "tab", "title": "Custos", "columns": ["Item", "Valor"],
         "rows": [["Hospedagem", "1200"], ["Voo", "2400"]]},
    ],
}


def make_host(surface="", **kwargs):
    ctx, _ = registered(HostContext, surface=surface, **kwargs)
    return ctx


def test_store_casefold_accent_insensitive_and_null_safe(tmp_path):
    store = Store(tmp_path / "atlas.db")
    saved = store.save(Canvas.model_validate({"id": "c1", **BASE_CANVAS}))
    with closing(store.connect()) as db, db:
        db.execute(
            "INSERT INTO owned_canvases VALUES (?,?,?,?,?,?)",
            (store.scope, "null-title", 1, None, "2026-12-06T00:00:00+00:00", json.dumps(saved["canvas"])),
        )
    # Empty query skips UDF filtering and returns both rows cleanly.
    assert len(store.list()) == 2
    # Accent-insensitive query matches "Orçamento 2026" without crashing on the NULL title row.
    found = store.list(q="orcamento")
    assert [row["id"] for row in found] == ["c1"]
    store.put("conversation", "chat-1", {"id": "chat-1", "title": "Revisão Estratégica", "messages": []})
    store.put("conversation", "chat-null", {"id": "chat-null", "title": None, "messages": []})
    assert [row["id"] for row in store.conversations(q="revisao estrategica")] == ["chat-1"]


def test_update_and_export_preserve_unsaved_inline_draft_and_workspace_edits():
    ctx = make_host(settings={"locale": "pt-BR"})
    created = ctx.call("atlas_ui_render", {"canvas": BASE_CANVAS})
    cid = created["id"]
    store = Store()

    # User ticks item 0, adds a table row, and leaves a personal note in an inline draft.
    draft_canvas = Canvas.model_validate({
        **store.get(cid)["canvas"],
        "state": {
            "todo": {"checked": [0], "note": "Prioridade máxima"},
            "tab": {"cells": {"0:1": "1350"}, "added_rows": [["Seguro", "180"]]},
        },
    })
    store.save_draft(draft_canvas, 1)

    # Export without revision reflects live user edits.
    md_export = ctx.call("atlas_ui_export", {"id": cid, "format": "markdown"})
    with open(md_export["path"], encoding="utf-8") as fh:
        exported_md = fh.read()
    assert "- [x] Item 1" in exported_md and "Seguro (adicionado)" in exported_md

    # Agent updates canvas (adds a metric block): user draft state MUST survive into revision 2!
    updated = ctx.call("atlas_ui_update", {
        "id": cid,
        "expected_revision": 1,
        "operations": [{"op": "add_block", "block": {"type": "metric", "id": "m", "title": "Total", "value": 3930}}],
    })
    assert updated["success"] and updated["revision"] == 2
    rev2 = store.get(cid)["canvas"]
    assert rev2["state"]["todo"]["checked"] == [0]
    assert rev2["state"]["todo"]["note"] == "Prioridade máxima"
    assert rev2["state"]["tab"]["cells"] == {"0:1": "1350"}
    assert rev2["state"]["tab"]["added_rows"] == [["Seguro", "180"]]
    assert store.draft(cid) is None

    # Workspace edits also survive atlas_ui_update and advance workspace.current atomically.
    ws_canvas = {**rev2, "state": {**rev2["state"], "todo": {**rev2["state"]["todo"], "checked": [0, 2]}}}
    store.put("workspace", "current", {"chat_id": None, "canvas": ws_canvas, "revision": 2, "theme": "system"})
    updated3 = ctx.call("atlas_ui_update", {
        "id": cid,
        "expected_revision": 2,
        "operations": [{"op": "set", "field": "description", "text": "Atualizado."}],
    })
    assert updated3["success"] and updated3["revision"] == 3
    assert store.get(cid)["canvas"]["state"]["todo"]["checked"] == [0, 2]
    ws_after = store.doc("workspace", "current")
    assert ws_after["revision"] == 3 and ws_after["canvas"]["description"] == "Atualizado."


def test_session_key_tracks_user_changes_across_session_rotation_and_skips_noop_drafts(monkeypatch):
    import sys
    import types

    env_state = {"HERMES_SESSION_KEY": "atlas:personal:chat-99:Atlas"}
    gw_pkg = types.ModuleType("gateway")
    sc_mod = types.ModuleType("gateway.session_context")
    sc_mod.get_session_env = lambda name, default="": env_state.get(name, default)
    gw_pkg.session_context = sc_mod
    monkeypatch.setitem(sys.modules, "gateway", gw_pkg)
    monkeypatch.setitem(sys.modules, "gateway.session_context", sc_mod)

    ctx = make_host("api_server", session_id="session-before-compression")
    created = ctx.call("atlas_ui_render", {"canvas": BASE_CANVAS})
    cid = created["id"]
    store = Store()

    # No-op draft (identical to saved canvas) must not trigger a false-positive hint.
    unchanged = Canvas.model_validate(store.get(cid)["canvas"])
    store.save_draft(unchanged, 1)
    assert ctx.fire("pre_llm_call", session_id="session-after-compression") == []

    # Real user edit is reported even after session_id rotated, thanks to HERMES_SESSION_KEY.
    changed = Canvas.model_validate({**store.get(cid)["canvas"], "state": {"todo": {"checked": [1]}}})
    store.save_draft(changed, 1)
    # Outline view does not mark changes as seen.
    assert ctx.call("atlas_ui_get", {"id": cid, "view": "outline"})["success"]
    hints = ctx.fire("pre_llm_call", session_id="session-after-compression")
    assert len(hints) == 1 and cid in hints[0]["context"]


def test_apply_operations_sanitizes_same_type_replace_and_edge_cases():
    canvas = {
        "id": "c",
        "title": "Teste",
        "blocks": [
            {"type": "checklist", "id": "chk", "title": "Lista", "items": ["A", "B", "C"]},
            {"type": "table", "id": "tbl", "title": "Tabela", "columns": ["C1", "C2"], "rows": [["1", "2"], ["3", "4"]]},
            {"type": "quiz", "id": "qz", "title": "Quiz", "question": "Q?",
             "options": [{"id": "o1", "label": "O1"}, {"id": "o2", "label": "O2"}],
             "answer_id": "o1", "explanation": "Exp"},
        ],
        "state": {
            "chk": {"checked": [0, 2], "width": "half", "note": "Nota mantida"},
            "tbl": {"cells": {"0:0": "X", "1:1": "Y"}, "added_rows": [["Extra", "9"]], "sort_column": 1},
            "qz": {"values": {"choice": "o2", "answer": "o2"}, "collapsed": True},
        },
    }
    edited = canvas_ops.apply_operations(canvas, [
        # Shrink checklist from 3 to 2 items -> index 2 pruned, index 0 + width + note preserved.
        {"op": "replace_block", "block": {"type": "checklist", "id": "chk", "title": "Lista", "items": ["A", "B"]}},
        # Change table to 1 row & 3 columns -> out-of-range cell 1:1 dropped, added_rows padded to 3 columns.
        {"op": "replace_block", "block": {"type": "table", "id": "tbl", "title": "Tabela",
                                          "columns": ["C1", "C2", "C3"], "rows": [["1", "2", "3"]]}},
        # Replace quiz with new option IDs -> stale answer dropped, collapsed=True preserved.
        {"op": "replace_block", "block": {"type": "quiz", "id": "qz", "title": "Quiz", "question": "Q2?",
                                          "options": [{"id": "n1", "label": "N1"}, {"id": "n2", "label": "N2"}],
                                          "answer_id": "n1", "explanation": "Exp"}},
        # move_block with before == id is a safe no-op.
        {"op": "move_block", "id": "chk", "before": "chk"},
        # set_state preserves non-default width & note.
        {"op": "set_state", "id": "chk", "state": {"checked": [1]}},
    ])
    validated = canvas_ops.validate(edited)
    assert validated.state["chk"].checked == [1]
    assert validated.state["chk"].width == "half" and validated.state["chk"].note == "Nota mantida"
    assert validated.state["tbl"].cells == {"0:0": "X"}
    assert validated.state["tbl"].added_rows == [["Extra", "9", ""]]
    assert validated.state["qz"].values == {} and validated.state["qz"].collapsed is True

    with pytest.raises(canvas_ops.CanvasError, match="non-empty block id"):
        canvas_ops.apply_operations(canvas, [{"op": "remove_block"}])


def test_unwrapped_render_valid_categories_delegated_hint_and_viewers():
    class DelegatedDesktop(HostContext):
        def in_delegated_child(self):
            return True

        def turn_client(self):
            return None

        def session_viewers(self):
            return [{"name": "hermes-desktop", "kind": "desktop"}]

    ctx, _ = registered(DelegatedDesktop, surface="desktop", client=False)
    # Unwrapped canvas dict in atlas_ui_render succeeds directly.
    res = ctx.call("atlas_ui_render", BASE_CANVAS)
    assert res["success"] and res["show"] == "file" and res["delegated"] is True
    assert "parent agent" in res["present"]

    # Unknown category returns valid_categories hint.
    comps = ctx.call("atlas_ui_components", {"category": "charts"})
    assert comps["matches"] == [] and "data" in comps["valid_categories"] and "planning" in comps["valid_categories"]


def test_slash_and_cli_commands_handle_numeric_titles_and_bad_formats(capsys):
    ctx = make_host(settings={"locale": "pt-BR"})
    created = ctx.call("atlas_ui_render", {"canvas": BASE_CANVAS})
    # Title ends with "2026" — `/atlas-ui show Orçamento 2026` must find it instead of treating 2026 as revision!
    shown = ctx.slash("atlas-ui", "show Orçamento 2026", platform="desktop")
    assert shown.startswith("# Orçamento 2026 (v1)")
    assert cli.main(["show", "Orçamento 2026"]) == 0
    assert "# Orçamento 2026 (v1)" in capsys.readouterr().out
    # Invalid export format produces bad_format instead of not_found.
    bad = ctx.slash("atlas-ui", f"export {created['id']} pdf")
    assert "Formato inválido" in bad


def test_markdown_fixes_slider_poll_quiz_calculator_and_code_fences():
    slider = {"id": "s", "type": "slider", "title": "Distância", "min": 10, "max": 50, "step": 5, "initial": None, "unit": "km"}
    assert "None" not in render_block(slider) and "10 km" in render_block(slider)

    poll = {"id": "p", "type": "poll", "title": "Voto", "options": [{"id": "a", "label": "Sim"}, {"id": "b", "label": "Não"}]}
    assert "(x) Não" in render_block(poll, {"values": {"choice": "b", "vote": "b"}})

    quiz = {"id": "q", "type": "quiz", "title": "Quiz", "question": "2+2?",
            "options": [{"id": "a", "label": "3"}, {"id": "b", "label": "4"}], "answer_id": "b", "explanation": "Soma."}
    wrong = render_block(quiz, {"values": {"choice": "a", "answer": "a"}})
    assert "(incorreta)" in wrong and "Correta: 4" in wrong

    calc = {"id": "c", "type": "calculator", "title": "Divisão", "operation": "split", "unit": "R$",
            "inputs": [{"label": "Total", "value": 100, "min": 0, "max": 200}, {"label": "Pessoas", "value": 0, "min": 0, "max": 10}]}
    assert "Resultado: indefinido" in render_block(calc) and "R$ indefinido" not in render_block(calc)

    code = {"id": "cd", "type": "code", "title": "Snippet", "language": "md", "code": "```js\nconsole.log(1)\n```"}
    rendered_code = render_block(code)
    assert "````md" in rendered_code

    callout = {"id": "co", "type": "callout", "title": "Aviso (recolhido?)", "body": "Linha 1\nLinha 2"}
    rendered_co = render_block(callout, {"collapsed": True})
    assert "(recolhido)" in rendered_co and "> Linha 1\n> Linha 2" in rendered_co


def test_schema_ergonomics_coercions_and_strict_guards():
    # Milestone without `end`, numeric Metric/Fact/Table cells, and empty slider state all validate.
    c = Canvas.model_validate({
        "id": "erg",
        "title": "Ergonomia",
        "blocks": [
            {"type": "gantt", "id": "g", "title": "Plano", "tasks": [
                {"id": "m1", "label": "Kickoff", "start": "2026-12-10", "milestone": True}]},
            {"type": "metric", "id": "mt", "title": "KPI", "value": 98.5},
            {"type": "facts", "id": "fc", "title": "Fatos", "entries": [{"label": "Ano", "value": 2026}]},
            {"type": "table", "id": "tb", "title": "Dados", "columns": ["A", "B"], "rows": [[1, None]]},
            {"type": "slider", "id": "sl", "title": "Volume", "min": 0, "max": 10, "step": 1},
        ],
        "state": {"sl": {"values": {"value": ""}}, "g": {"values": {"task": ""}}},
    })
    assert c.blocks[0].tasks[0].end == "2026-12-10"
    assert c.blocks[1].value == "98.5"
    assert c.blocks[3].rows == [["1", ""]]

    # Cycle in Gantt dependencies, bool numbers, credentials in Source.url, invalid checked/selected/fields rejected.
    for invalid in [
        {"id": "x", "title": "T", "blocks": [{"type": "gantt", "id": "g", "title": "G", "tasks": [
            {"id": "a", "label": "A", "start": "2026-12-01", "depends_on": ["b"]},
            {"id": "b", "label": "B", "start": "2026-12-02", "depends_on": ["a"]}]}]},
        {"id": "x", "title": "T", "blocks": [{"type": "chart", "id": "c", "title": "C", "points": [{"label": "A", "value": True}]}]},
        {"id": "x", "title": "T", "blocks": [{"type": "text", "id": "a", "title": "A", "text": "ok"}],
         "sources": [{"title": "Bad", "url": "https://user:secret@example.com/doc"}]},
        {"id": "x", "title": "T", "blocks": [{"type": "checklist", "id": "c", "title": "C", "items": ["A"]}],
         "state": {"c": {"checked": [5]}}},
        {"id": "x", "title": "T", "blocks": [{"type": "form", "id": "f", "title": "F",
                                              "fields": [{"id": "plan", "label": "Plano", "kind": "select", "options": ["Pro", "Team"]}]}],
         "state": {"f": {"fields": {"plan": "Enterprise"}}}},
    ]:
        with pytest.raises(ValidationError):
            Canvas.model_validate(invalid)


def test_catalog_bilingual_suggestions_and_multitoken_search():
    assert [m["type"] for m in catalog.search("grafico pizza")] == ["pie"]
    assert "gantt" in [s["type"] for s in catalog.suggestions("Monte um cronograma de projeto com marcos e prazos")]
    assert "budget_planner" in [s["type"] for s in catalog.suggestions("Planejamento de orçamento e despesas da viagem")]
    assert catalog.suggestions("0") == []


def test_gateway_sse_eof_flush_and_fenced_canvas_without_id(tmp_path, monkeypatch):
    # Fenced canvas omitting top-level `id` extracts cleanly.
    text, parsed, warning = protocol.extract('Aqui está:\n```atlas\n{"title":"Sem ID","blocks":[{"id":"b","type":"text","title":"T","text":"Oi"}]}\n```')
    assert warning is None and text == "Aqui está:" and parsed.title == "Sem ID"

    # SSE stream ending without trailing blank line still delivers final event.
    raw_sse = 'id: 7\nevent: message.delta\ndata: {"delta":"Final"}'
    transport = httpx.MockTransport(lambda req: httpx.Response(200, headers={"Content-Type": "text/event-stream"}, text=raw_sse))
    client = httpx.AsyncClient(transport=transport)
    monkeypatch.setattr(gateway, "client", lambda: client)

    async def collect():
        try:
            return [ev async for ev in gateway.events("run_1", -1)]
        finally:
            await client.aclose()

    received = asyncio.run(collect())
    assert received == [{"delta": "Final", "type": "message.delta", "seq": 7}]
