"""Atlas 2.0 correctness through the same router the Desktop gateway serves."""
from copy import deepcopy

import pytest
from pydantic import ValidationError

from hermes_atlas.agent import intent, rpc, tools
from hermes_atlas.catalog import entry
from hermes_atlas.render import render_canvas
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.storage.store import Store


def document(kind, **changes):
    sample = {**deepcopy(entry(kind)["example"]), "id": "a", **changes}
    return {"id": "studio", "title": "Example", "blocks": [sample]}


def api(method, path, data=None, query=None, status=200):
    response = rpc.http({"method": method, "path": path, "body": data, "query": query or {}})
    assert response["status"] == status, response
    return response["body"]


@pytest.mark.parametrize("prompt,kind", [
    ("Monte uma tabela dinâmica por semana", "pivot"),
    ("Build a pivot table with supplied data", "pivot"),
    ("Crie um gráfico de halteres", "dumbbell"),
    ("Build a dumbbell chart", "dumbbell"),
    ("Faça uma matriz de decisão ponderada", "scorecard"),
    ("Show a weighted decision matrix", "scorecard"),
])
def test_studio_discovery(prompt, kind):
    assert intent.plan_types(prompt, [], "") == [kind]
    assert kind in intent.proactive_visual_note(prompt, surface="desktop")


@pytest.mark.parametrize("kind,values", [
    ("pivot", {"aggregate": "total"}), ("pivot", {"axes": "swap"}),
    ("scorecard", {"w1": "-1"}), ("scorecard", {"w0": "11"}), ("scorecard", {"w3": "1"}),
    ("dumbbell", {"order": "big"}), ("dumbbell", {"w0": "1"}),
])
def test_state_must_belong_to_chart(kind, values):
    with pytest.raises(ValidationError):
        Canvas.model_validate({**document(kind), "state": {"a": {"values": values}}})


def test_weighted_scorecard_ties_missing_weights_and_checks():
    data = document("scorecard", criteria=[{"label": "Quality"}, {"label": "Cost"}],
                    options=[{"label": "A", "scores": [2, 8]}, {"label": "B", "scores": [9, 1]}])
    data["state"] = {"a": {"values": {"w0": "0", "w1": "10"}}}
    report = render_canvas(data, locale="en")
    assert "Cost ×10" in report and "| A | 2 | 8 | 8 |" in report
    data["state"]["a"]["values"]["w1"] = "0"
    assert "| B | 9 | 1 | — |" in render_canvas(data, locale="en")
    data["blocks"][0]["options"][0]["scores"] = [2]
    with pytest.raises(ValidationError, match="one score"):
        Canvas.model_validate(data)


def test_pivot_aggregates_repeats_preserves_zero_and_distinguishes_gaps():
    data = document("pivot", unit="h", entries=[
        {"row": "A", "column": "X", "value": -1}, {"row": "A", "column": "X", "value": 5},
        {"row": "B", "column": "Y", "value": 0}])
    assert "| A | 4 h | — |" in render_canvas(data)
    data["state"] = {"a": {"values": {"axes": "inverse", "aggregate": "mean"}}}
    assert "| X | 2 h | — |" in render_canvas(data)
    data["state"]["a"]["values"]["aggregate"] = "count"
    assert "| X | 2 | — |" in render_canvas(data)
    data["blocks"][0]["entries"] += [{"row": str(i), "column": "X", "value": i} for i in range(33)]
    with pytest.raises(ValidationError, match="32 distinct"):
        Canvas.model_validate(data)


def test_validation_is_read_only_and_returns_paths_without_echoing_private_values():
    body = document("dumbbell")
    assert api("POST", "/validate", body)["canvas"]["id"] == "studio"
    body["blocks"][0]["items"][0]["after"] = "private-value"
    rejected = api("POST", "/validate", body)
    assert rejected["issues"][0]["field"].endswith("items.0.after")
    assert "private-value" not in str(rejected)
    assert Store().list() == []


def test_desktop_rpc_accepts_large_illustrated_canvases_but_enforces_byte_limit():
    assert rpc.parse({"method": "PUT", "path": "/workspace", "body": {"padding": "x" * 750_000}})
    with pytest.raises(rpc.RpcRefused):
        rpc.parse({"method": "PUT", "path": "/workspace", "body": {"padding": "ç" * 600_000}})


def test_two_tabs_cannot_create_overwrite_discard_or_revive_a_competing_draft():
    base = document("pivot")
    api("POST", "/canvases", base)
    path = "/canvases/studio/draft"
    payload = {"canvas": {**base, "title": "First"}, "base_revision": 1, "expected_token": "absent"}
    token = api("PUT", path, payload)["token"]
    api("PUT", path, payload, status=409)
    changed = api("PUT", path, {**payload, "canvas": {**base, "title": "Second"}, "expected_token": token})
    api("DELETE", path, query={"expected_token": token}, status=409)
    api("POST", "/canvases", base, {"expected_revision": 1, "expected_draft_token": token}, 409)
    assert api("GET", path)["canvas"]["title"] == "Second"
    assert api("GET", "/canvases/studio")["revision"] == 1
    api("POST", "/canvases", changed["canvas"], {"expected_revision": 1, "expected_draft_token": changed["token"]})
    assert api("GET", path) is None
    api("PUT", path, payload, status=409)
    api("PUT", path, {**payload, "base_revision": 2, "expected_token": token}, status=409)


def test_agent_does_not_clobber_an_edit_made_while_preparing_its_patch(monkeypatch):
    base = document("scorecard")
    api("POST", "/canvases", base)

    def pause(self, data, kwargs):
        Store().save_draft(Canvas.model_validate({**base, "title": "Human edit"}), 1)
        return data

    monkeypatch.setattr(tools.Toolbox, "_prepare", pause)
    with pytest.raises(tools.ToolError, match="changed"):
        tools.Toolbox(None, None).update({"id": "studio", "expected_revision": 1,
                                        "operations": [{"op": "set", "field": "title", "text": "Agent edit"}]})
    assert Store().get("studio")["revision"] == 1
    assert Store().draft("studio")["canvas"]["title"] == "Human edit"


def test_open_workspace_inherits_inline_edits_and_agent_detects_a_concurrent_save():
    base = document("pivot")
    api("POST", "/canvases", base)
    draft = api("PUT", "/canvases/studio/draft", {"canvas": {**base, "title": "Inline"}, "base_revision": 1})
    workspace = {"canvas": {**base, "title": "Studio"}, "revision": 1, "draft_token": draft["token"]}
    api("PUT", "/workspace", workspace)
    store = Store()
    guards = {}
    assert store.live_state(store.get("studio"), snapshot=guards)["canvas"]["title"] == "Studio"
    workspace["canvas"]["title"] = "Edited again"
    api("PUT", "/workspace", workspace)
    with pytest.raises(ValueError, match="outra aba"):
        store.save(Canvas.model_validate(base), 1, consume_draft=True, **guards)
    assert store.draft("studio")["token"] == draft["token"]
    assert store.get("studio")["revision"] == 1
    saved = store.save(Canvas.model_validate(base), 1, consume_draft=True)
    store.sync_after_save(saved, 1, expected_open_token=guards["expected_open_token"])
    assert api("GET", "/workspace")["canvas"]["title"] == "Edited again"
