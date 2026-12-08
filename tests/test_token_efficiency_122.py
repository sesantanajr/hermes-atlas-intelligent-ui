"""Regression and budget tests for the 1.2.2 token-efficiency & prompt-cache overhaul."""
import asyncio
import json
from pathlib import Path
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from hermes_atlas import catalog
from hermes_atlas.agent import tool_schemas
from hermes_atlas.changes import changed_block_ids, describe_changes
from hermes_atlas.compact import (
    INTERACTION_DEFAULTS,
    compact_canvas_for_llm,
    compact_schema_shape,
    compact_state,
    compact_stored_canvas,
)
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.server import gateway, protocol
from hermes_atlas.storage.store import Store
from hermes_host import HostContext, registered

ROOT = Path(__file__).resolve().parents[1]
BASE = "/api/plugins/atlas-intelligent-ui"
CAPS = {
    "object": "hermes.api_server.capabilities",
    "platform": "hermes-agent",
    "model": "test-hermes",
    "features": {
        "run_submission": True,
        "run_status": True,
        "run_events_sse": True,
        "run_stop": True,
        "runs_idempotency": {"durable": True},
    },
}


def make_host(surface="", **kwargs):
    ctx, _ = registered(HostContext, surface=surface, **kwargs)
    return ctx


def test_fixed_token_budgets_stay_compact():
    """Lock in the 1.2.2 fixed-tax reductions for tool schemas and SKILL.md."""
    tools_bytes = len(json.dumps(tool_schemas.ALL, ensure_ascii=False, separators=(",", ":")).encode())
    assert tools_bytes < 4600, f"tool_schemas.ALL grew to {tools_bytes} bytes (target < 4600)"

    skill_text = (ROOT / "skills" / "canvas" / "SKILL.md").read_text(encoding="utf-8")
    assert len(skill_text) < 6600, f"SKILL.md grew to {len(skill_text)} chars (target < 6600)"
    assert "do **not** call `atlas_ui_components`" in skill_text
    assert "patch_block" in skill_text


def test_instructions_stay_byte_identical_across_prompts_for_prompt_caching():
    """Varying `instructions` per user message busts Hermes's conversation-history prompt cache."""
    prompts = [
        "Monte um cronograma gantt com marcos e prazos",
        "Planejamento de orçamento e despesas da viagem",
        "Crie um dashboard executivo e uma matriz de riscos",
        "Agora explique o item 2",
    ]
    rendered = [protocol.instructions_for(p) for p in prompts]
    assert len(set(rendered)) == 1
    assert rendered[0] == protocol.INSTRUCTIONS
    assert len(protocol.INSTRUCTIONS) < 1650
    # Opt-in include_examples still works when explicitly requested.
    with_examples = protocol.instructions_for(prompts[0], include_examples=True)
    assert len(with_examples) > len(protocol.INSTRUCTIONS)


def test_all_77_blocks_roundtrip_through_compact_serialization_and_compact_shape():
    """Every catalog block must survive LLM compaction losslessly and produce a tiny shape."""
    raw_schema_total = 0
    compact_shape_total = 0
    for item in catalog.entries():
        kind = item["type"]
        doc = {"id": "sample", "title": item["label"], "blocks": [item["example"]]}
        original = Canvas.model_validate(doc)
        compact = compact_canvas_for_llm(original.model_dump(mode="json"))
        restored = Canvas.model_validate(compact)
        assert restored == original, f"round-trip mismatch for {kind}"

        raw_schema = catalog.detail(kind)["schema"]
        shape = compact_schema_shape(raw_schema)
        assert shape.startswith("{") and shape.endswith("}"), (kind, shape)
        raw_schema_total += len(json.dumps(raw_schema, ensure_ascii=False, separators=(",", ":")))
        compact_shape_total += len(shape)

    # All 77 shapes together should be at least 85% smaller than raw Pydantic JSON Schemas.
    assert compact_shape_total < raw_schema_total * 0.15

    # Querying the 6 heaviest blocks via atlas_ui_components stays compact by default.
    ctx = make_host()
    heaviest = ["collection", "matrix", "gantt", "dashboard", "equation", "calendar"]
    res_raw = ctx.call_raw("atlas_ui_components", {"types": heaviest})
    assert len(res_raw) < 6000, f"6 compact components payload was {len(res_raw)} chars"
    decoded = json.loads(res_raw)
    assert all("shape" in b and "schema" not in b for b in decoded["blocks"])


def test_interaction_defaults_are_stripped_in_store_and_atlas_get():
    ctx = make_host()
    created = ctx.call("atlas_ui_render", {"canvas": {
        "title": "Painel",
        "blocks": [
            {"type": "checklist", "id": "chk", "title": "Passos", "items": ["A", "B"]},
            {"type": "table", "id": "tbl", "title": "Dados", "columns": ["K", "V"], "rows": [["X", "1"]]},
        ],
        "state": {"chk": {"checked": [0]}, "tbl": {"cells": {"0:1": "2"}, "note": "ajustado"}},
    }})
    stored = Store().get(created["id"])["canvas"]
    assert stored["state"]["chk"] == {"checked": [0]}
    assert stored["state"]["tbl"] == {"cells": {"0:1": "2"}, "note": "ajustado"}
    for default_key in ("values", "selected", "query", "sort_column", "series_view", "width", "collapsed"):
        assert default_key not in stored["state"]["chk"]
        assert default_key not in stored["state"]["tbl"]
    assert compact_state({"empty": dict(INTERACTION_DEFAULTS)}) == {}

    fetched = ctx.call("atlas_ui_get", {"id": created["id"]})["canvas"]
    assert "schema_version" not in fetched and "sources" not in fetched
    assert fetched["state"]["chk"] == {"checked": [0]}


def test_pre_llm_call_includes_concise_change_diff_and_outline_names_changed_blocks():
    ctx = make_host()
    created = ctx.call("atlas_ui_render", {"canvas": {
        "title": "Migração Q4",
        "blocks": [
            {"type": "checklist", "id": "todo", "title": "Checklist", "items": ["Backup", "DNS", "Cutover"]},
            {"type": "table", "id": "costs", "title": "Custos", "columns": ["Item", "Valor"], "rows": [["Cloud", "1000"]]},
            {"type": "gantt", "id": "plan", "title": "Cronograma", "tasks": [
                {"id": "t1", "label": "Piloto", "start": "2026-12-01", "end": "2026-12-05"},
            ]},
            {"type": "metric", "id": "kpi", "title": "Total", "value": "1000"},
        ],
    }})
    cid = created["id"]
    store = Store()
    base = store.get(cid)["canvas"]
    edited = Canvas.model_validate({
        **base,
        "state": {
            "todo": {"checked": [0, 2]},
            "costs": {"cells": {"0:1": "1250"}, "added_rows": [["Suporte", "300"]]},
            "plan": {"progress": {"t1": 85}},
            "kpi": {"note": "validar com FinOps"},
        },
    })
    store.save_draft(edited, 1)

    # Outline surfaces changed_blocks & human-readable changes without marking them seen.
    outline = ctx.call("atlas_ui_get", {"id": cid, "view": "outline"})
    assert set(outline["changed_blocks"]) == {"todo", "costs", "plan", "kpi"}
    assert any("Backup" in line and "Cutover" in line for line in outline["changes"])
    assert any("1250" in line and "Suporte" in line for line in outline["changes"])
    assert any("Piloto=85%" in line for line in outline["changes"])
    assert any("validar com FinOps" in line for line in outline["changes"])

    # pre_llm_call includes those exact bullets so the agent can answer without calling atlas_ui_get!
    hints = ctx.fire("pre_llm_call", session_id=ctx.session_id, user_message="o que mudei?")
    assert len(hints) == 1
    note = hints[0]["context"]
    assert "Backup" in note and "Piloto=85%" in note and "validar com FinOps" in note
    assert "Answer from this summary when sufficient" in note
    assert "atlas_ui_get(id, blocks=[...])" in note


def test_patch_block_updates_fields_and_appends_lists_while_sanitizing_state():
    ctx = make_host()
    created = ctx.call("atlas_ui_render", {"canvas": {
        "title": "Operação",
        "blocks": [
            {"type": "table", "id": "tbl", "title": "Custos", "columns": ["Item", "Valor"],
             "rows": [["Hospedagem", "1200"], ["Voo", "2400"]]},
            {"type": "checklist", "id": "todo", "title": "Tarefas", "items": ["A", "B"]},
            {"type": "gantt", "id": "plan", "title": "Plano", "tasks": [
                {"id": "k1", "label": "Kickoff", "start": "2026-12-01", "end": "2026-12-03"},
            ]},
        ],
        "state": {"todo": {"checked": [0], "note": "manter"}},
    }})
    cid = created["id"]
    updated = ctx.call("atlas_ui_update", {
        "id": cid,
        "expected_revision": 1,
        "operations": [
            {"op": "patch_block", "id": "tbl", "patch": {"title": "Custos atualizados"}, "append": {"rows": [["Seguro", "180"]]}},
            {"op": "patch_block", "id": "todo", "append": {"items": ["C"]}},
            {"op": "patch_block", "id": "plan", "append": {"tasks": [
                {"id": "k2", "label": "Entrega", "start": "2026-12-04", "end": "2026-12-10"},
            ]}},
        ],
    })
    assert updated["success"] and updated["revision"] == 2
    canvas = Store().get(cid)["canvas"]
    assert canvas["blocks"][0]["title"] == "Custos atualizados"
    assert canvas["blocks"][0]["rows"][-1] == ["Seguro", "180"]
    assert canvas["blocks"][1]["items"] == ["A", "B", "C"]
    assert canvas["state"]["todo"] == {"checked": [0], "note": "manter"}
    assert [t["id"] for t in canvas["blocks"][2]["tasks"]] == ["k1", "k2"]

    # Rejects changing type/id or appending to a non-list field.
    bad_type = ctx.call("atlas_ui_update", {
        "id": cid, "expected_revision": 2,
        "operations": [{"op": "patch_block", "id": "todo", "patch": {"type": "text"}}],
    })
    assert not bad_type["success"] and "cannot change block `type`" in bad_type["error"]
    bad_append = ctx.call("atlas_ui_update", {
        "id": cid, "expected_revision": 2,
        "operations": [{"op": "patch_block", "id": "tbl", "append": {"title": ["x"]}}],
    })
    assert not bad_append["success"] and "not a list" in bad_append["error"]


def test_validation_error_includes_inline_compact_shape_for_failing_block():
    ctx = make_host()
    res = ctx.call("atlas_ui_render", {"canvas": {
        "title": "Quebrado",
        "blocks": [{"type": "gantt", "id": "g", "title": "Plano", "tasks": [{"id": "t1", "label": "Sem data"}]}],
    }})
    assert not res["success"]
    assert "required field is missing" in res["error"]
    assert "Shape 'gantt':" in res["error"] and "start:YYYY-MM-DD" in res["error"]


def test_create_run_sends_compact_reference_and_static_instructions_instead_of_full_canvas_json(tmp_path, monkeypatch):
    from hermes_atlas.server.app import app

    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("ATLAS_HERMES_URL", raising=False)
    gateway._capabilities.clear()
    calls = []

    def handle(request):
        if request.url.path.endswith("/capabilities"):
            return httpx.Response(200, json=CAPS)
        if request.url.path.endswith("/runs"):
            calls.append(json.loads(request.content))
            return httpx.Response(202, json={"run_id": f"run_{len(calls)}", "status": "queued"})
        if request.url.path.endswith("/events"):
            return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, text="")
        return httpx.Response(200, json={"run_id": request.url.path.rsplit("/", 1)[-1], "status": "completed", "output": "Ok."})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handle))
    monkeypatch.setattr(gateway, "client", lambda: client)

    big_rows = [[f"Servidor {i}", f"R$ {i * 100}", "Produção", "Ativo"] for i in range(40)]
    saved_canvas = Canvas.model_validate({
        "id": "canvas-big",
        "title": "Inventário Cloud",
        "blocks": [
            {"type": "table", "id": "inv", "title": "Servidores", "columns": ["Nome", "Custo", "Ambiente", "Status"], "rows": big_rows},
            {"type": "checklist", "id": "chk", "title": "Revisão", "items": ["Auditar custos", "Desligar ociosos"]},
        ],
    })
    store = Store()
    store.save(saved_canvas, 0)

    # Simulate user editing a cell and ticking an item, then sending two turns with the canvas open.
    edited = compact_stored_canvas(json.loads(saved_canvas.model_dump_json()))
    edited["state"] = {"chk": {"checked": [0]}, "inv": {"cells": {"0:1": "R$ 999"}}}

    with TestClient(app, base_url="http://localhost", headers={"X-Atlas-Token": app.state.access_token}) as browser:
        cid = str(uuid4())
        for prompt in ("Qual o custo total?", "Agora crie um cronograma gantt de migração"):
            r = browser.post(BASE + "/runs", json={
                "request_id": str(uuid4()),
                "conversation_id": cid,
                "input": prompt,
                "context": {"canvas": edited, "revision": 1},
            })
            assert r.status_code == 202, r.text
            run_id = r.json()["id"]
            for _ in range(100):
                st = browser.get(BASE + "/runs/" + run_id).json()
                if st["status"] == "completed":
                    break
        # Unsaved local canvas (revision=0) still transmits compact JSON (not full bloated defaults).
        r0 = browser.post(BASE + "/runs", json={
            "request_id": str(uuid4()),
            "conversation_id": str(uuid4()),
            "input": "Melhore este exemplo",
            "context": {"canvas": edited, "revision": 0},
        })
        assert r0.status_code == 202, r0.text
        run0 = r0.json()["id"]
        for _ in range(100):
            if browser.get(BASE + "/runs/" + run0).json()["status"] == "completed":
                break
    asyncio.run(client.aclose())

    assert len(calls) == 3
    # Instructions are byte-identical across turns (preserves prompt cache!).
    assert calls[0]["instructions"] == calls[1]["instructions"] == protocol.INSTRUCTIONS
    # Saved canvas turns carry compact reference + diff (< 600 chars), NEVER the 40-row JSON dump!
    assert len(calls[0]["input"]) < 700
    assert "canvas-big" in calls[0]["input"] and "Auditar custos" in calls[0]["input"] and "R$ 999" in calls[0]["input"]
    assert "Servidor 39" not in calls[0]["input"]
    # Unsaved canvas (revision=0) sends compact JSON without the 19 default empty Interaction keys.
    assert "Servidor 39" in calls[2]["input"]
    assert '"series_view":"plot"' not in calls[2]["input"]
    assert '"sort_column":null' not in calls[2]["input"]


def test_describe_changes_and_changed_block_ids_ignore_view_only_state():
    base = {
        "id": "c",
        "title": "Teste",
        "blocks": [{"type": "table", "id": "t", "title": "Dados", "columns": ["A"], "rows": [["1"]]}],
        "state": {},
    }
    sorted_only = {**base, "state": {"t": {"sort_column": 0, "sort_reverse": True, "query": "1"}}}
    assert describe_changes(base, sorted_only) == []
    assert changed_block_ids(base, sorted_only) == []
