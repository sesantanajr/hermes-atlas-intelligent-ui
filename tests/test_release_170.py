"""Release 1.7.0 contracts. Only local fixtures and the Hermes host double."""

from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from hermes_atlas import catalog
from hermes_atlas.agent import canvas_ops, intent, tool_schemas, tools
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.storage.store import Store
from hermes_host import HostContext, registered


def wire_size(value):
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def test_plan_budget_and_catalogue_integrity():
    host, _ = registered(HostContext, surface="web")
    def components(**kw):
        return host.call("atlas_components", kw)

    legacy = components()
    assert legacy["count"] == 80
    assert wire_size(tool_schemas.ALL) <= 4443
    for item in catalog.entries():
        key = item["type"]
        result = components(format="plan", types=[key])
        assert result == {"success": True, "shapes": {key: catalog.compact_shape(key)}}
        assert wire_size(result) < wire_size(components(types=[key]))
        cue = intent.classify_visual_intent(f"Create a canvas with the {key} block")
        assert key in cue["types"]
        canvas = {"id": "sample", "title": "Sample", "blocks": [item["example"]]}
        assert canvas_ops.validate(canvas) == Canvas.model_validate(canvas)
    assert list(components(format="plan", types=["series", "metric", "series"])["shapes"]) == ["series", "metric"]
    assert components(format="plan", types=["unknown", "table"])["unmatched"] == ["unknown"]
    assert components(format="plan", q="dashboard", category="media")["shapes"] == {}
    assert not components(format="plan", q="a" * 161)["success"]
    assert components(format="plan")["shapes"] == {}
    result = components(format="plan", q="Dashboard de vendas")
    assert list(result["shapes"]) == ["metric", "series", "ranking"]
    assert wire_size(result) < wire_size(legacy) / 20


@pytest.mark.parametrize("query,expected", [
    ("Mostre um mapa de calor por hora", "heatmap"),
    ("Canvas with a heat map", "heatmap"),
    ("Mostre o mapa mental do projeto", "tree"),
    ("Crie um gráfico de dispersão", "scatter"),
    ("Faça um histograma da latência", "histogram"),
    ("Build a waterfall chart", "waterfall"),
    ("Crie um funil de conversão", "funnel"),
    ("Plot a time series", "series"),
    ("Build a decision tree", "decision_tree"),
    ("Show a monthly budget", "budget_planner"),
    ("Matriz de prioridades de produto", "matrix"),
    ("Monte um gráfico de rosca", "donut"),
    ("Crie um gráfico de bolhas", "bubble"),
])
def test_specific_format_precedes_broad_hints(query, expected):
    assert intent.plan_types(query, [], "") == [expected]
    assert expected in intent.proactive_visual_note(query)


def test_directives_and_provided_data():
    for text in ("Como criar um canvas?", "Show chart, JSON only", "Monte o dashboard somente CSV",
                 "Atlas UI está lento, melhore o dashboard"):
        assert not intent.proactive_visual_note(text)
    for text in ("Gráfico de preços de hoje, use apenas os dados fornecidos",
                 "Show a price chart for today, use only the attached CSV"):
        assert not intent.classify_visual_intent(text)["needs_live_search"]
    assert intent.plan_types("Canvas com histogram e scatter", [], "") == ["histogram", "scatter"]
    assert intent.plan_types("chart", [], "") == ["chart"]


def test_offline_turn_does_not_start_poster_workers(monkeypatch):
    from hermes_atlas.agent import thumbnails
    box = tools.Toolbox(None, SimpleNamespace(auto_thumbnails=True, inline_thumbnails=True))
    monkeypatch.setattr(thumbnails, "enrich_canvas_thumbnails", lambda *a, **kw: pytest.fail("poster request"))
    data = {"title": "Test", "blocks": [{"type": "collection", "title": "Items", "items": [{"title": "First"}]}]}
    for request in ("Faça um catálogo sem pesquisa", "Compare using provided data only"):
        assert box._prepare(data, {"user_message": request})["blocks"][0]["id"] == "b1"


def test_analytics_aliases_preserve_gaps_units_and_identifiers():
    source = {"id": "draft", "title": "Dados", "blocks": [
        {"type": "series", "title": "Faturamento", "labels": ["Jan", "Fev", "Mar"],
         "series": [{"name": "São José", "data": ["1", None, "0%"]}]},
        {"type": "heatmap", "title": "Por dia", "rows": ["Seg"], "columns": ["A", "B"],
         "matrix": [["-4.5", None]]},
        {"type": "table", "title": "Valores", "rows": [{"x": 0}, {"y": "ok", "x": None}]},
        {"type": "map", "title": "Pontos", "pins": [{"name": "Centro", "latitude": 0, "longitude": 0}]},
    ]}
    original = deepcopy(source)
    model = canvas_ops.validate(source)
    assert source == original
    series, heatmap, table, map_block = model.blocks
    assert series.datasets[0].values == [1., None, 0.]
    assert series.datasets[0].id == "Sao-Jose"
    assert heatmap.values == [[-4.5, None]]
    assert table.columns == ["x", "y"] and table.rows == [["0", ""], ["", "ok"]]
    assert map_block.pins[0].lat == map_block.pins[0].lon == 0
    assert canvas_ops.validate(model.model_dump(mode="json")) == model


@pytest.mark.parametrize("block", [
    {"type": "table", "columns": ["X"], "rows": [{"x": "lost"}]},
    {"type": ["series"]}, {"type": "series", "id": []},
    {"type": "series", "labels": ["a"], "datasets": [{"label": "x", "values": ["NaN"]}]},
    {"type": "series", "labels": ["a"], "datasets": [{"label": "x", "values": [True]}]},
    {"type": "series", "labels": ["a"], "datasets": [{"label": "x", "values": ["1,200"]}]},
    {"type": "series", "labels": ["a"], "datasets": [{"label": "x", "values": [1, 2]}]},
])
def test_unusable_or_ambiguous_inputs_are_refused(block):
    with pytest.raises(canvas_ops.CanvasError):
        canvas_ops.validate({"id": "invalid", "title": "Test", "blocks": [{"title": "Test", **block}]})


def test_late_sync_does_not_discard_newer_draft():
    store = Store()
    canvas = Canvas.model_validate({"id": "draft", "title": "Example", "blocks": [
        {"id": "x", "type": "text", "title": "A", "text": "B"}]})
    store.save(canvas, 0)
    store.save_draft(canvas, 1)
    second = store.save(canvas, 1)
    store.sync_after_save(second, 1)
    assert not store.draft("draft")
    store.save_draft(canvas.model_copy(update={"title": "Edited by user"}), 2)
    store.sync_after_save(second, 1)
    assert store.draft("draft")["canvas"]["title"] == "Edited by user"


def test_changes_view_sends_the_draft_delta_without_unrelated_blocks():
    host, _ = registered(HostContext, surface="web")
    created = host.call("atlas_render", {"canvas": {"title": "Plan", "blocks": [
        {"id": "list", "type": "checklist", "title": "Tasks", "items": ["Check", "Ship"]},
        {"id": "notes", "type": "text", "title": "Notes", "text": "unrelated " * 550}]}})
    cid = created["id"]
    query = {"id": cid, "view": "changes"}
    assert host.call("atlas_get", query)["changed_blocks"] == []
    store = Store()
    draft = {**store.get(cid)["canvas"], "state": {"list": {"checked": [1]}}}
    store.save_draft(Canvas.model_validate(draft), 1)
    delta = host.call("atlas_get", query)
    assert delta["changed_blocks"] == ["list"] and "Ship" in str(delta["changes"])
    assert "unrelated" not in str(delta) and "canvas" not in delta and "blocks" not in delta
    assert wire_size(delta) < wire_size(host.call("atlas_get", {"id": cid})) / 12
    assert not host.call("atlas_get", {**query, "revision": 1})["success"]


def test_notification_failure_cannot_turn_a_committed_save_into_a_retry(monkeypatch):
    def unavailable(*args, **kwargs):
        raise OSError("unavailable")

    box = tools.Toolbox(None, SimpleNamespace(auto_thumbnails=False, inline_thumbnails=False, reply_style="text"))
    monkeypatch.setattr(Store, "sync_after_save", unavailable)
    monkeypatch.setattr(box, "_announce", unavailable)
    first = box.render({"canvas": {"title": "Example", "blocks": [
        {"id": "x", "title": "Test", "type": "text", "text": "Start"}]}})
    saved = box.update({"id": first["id"], "expected_revision": 1,
                        "operations": [{"op": "set", "field": "title", "text": "Updated"}]})
    assert saved["refresh_required"] is True
    assert saved["revision"] == 2 and saved["status"] == "updated"
    assert Store().get(first["id"])["revision"] == 2
