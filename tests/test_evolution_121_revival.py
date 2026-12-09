"""Tests for the 1.2.1 public contract restoration, multi-block composition guidance, and zero-retry normalizer."""
import pytest

import hermes_atlas
from hermes_atlas.agent import canvas_ops, tool_schemas
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.server import protocol
from hermes_atlas.storage.store import Store
from hermes_host import HostContext, registered


def make_host(**kwargs):
    ctx, _ = registered(HostContext, **kwargs)
    return ctx


def test_version_and_1_2_public_contract_are_restored():
    parts = tuple(int(p) for p in hermes_atlas.__version__.split("."))
    assert parts[:2] == (1, 2) and parts >= (1, 2, 1)
    assert tool_schemas.TOOLSET == "atlas"
    assert tool_schemas.NAMES == (
        "atlas_components",
        "atlas_render",
        "atlas_update",
        "atlas_get",
        "atlas_list",
        "atlas_export",
        "atlas_resources",
    )
    ctx = make_host()
    assert "atlas" in ctx.commands
    assert "atlas" in ctx.cli_commands


def test_multi_block_variety_and_no_duplicate_heading_guidance():
    assert "3-6 diverse" in tool_schemas.RENDER["description"]
    assert "NEVER a lone table" in tool_schemas.RENDER["description"]
    assert "collection" in tool_schemas.RENDER["description"]
    assert "comparison" in tool_schemas.RENDER["description"]
    assert "1-3 searches max" in tool_schemas.RENDER["description"]
    assert "3-6 diverse" in protocol.INSTRUCTIONS

    ctx = make_host(settings={"reply_style": "directive"})
    rendered = ctx.call("atlas_render", {
        "canvas": {
            "title": "Melhores filmes de 2026",
            "blocks": [{"type": "metric", "id": "m1", "title": "Escolha geral", "value": "Devoradores de Estrelas"}],
        },
    })
    assert rendered["success"] is True
    assert "do not write a Markdown heading repeating the canvas title" in rendered["present"]


def test_zero_retry_normalizer_accepts_common_llm_aliases_and_chrome_hints():
    ctx = make_host()
    raw_canvas = {
        "heading": "10 filmes de 2026 que valem seu tempo",
        "subtitle": "Curadoria multi-bloco com notas críticas e onde assistir.",
        "blocks": [
            {
                "type": "callout",
                "label": "Escolha para hoje",
                "text": "Se você curte terror e suspense, comece por Obsessão.",
                "tone": "info",
            },
            {
                "type": "collection",
                "id": "Destaques Críticos",
                "title": "Top escolhas",
                "width": "half",
                "items": [
                    {
                        "name": "Devoradores de Estrelas",
                        "summary": "Ficção científica com humor e coração.",
                        "score": "95%",
                        "metadata": {"Gênero": "Ficção científica", "Streaming": "Prime Video"},
                        "source": "https://example.com/devoradores",
                        "illustration": "orbit",
                    },
                    {
                        "label": "Obsessão",
                        "body": "Terror psicológico tenso do início ao fim.",
                        "score": "91",
                        "metadata": {"Gênero": "Terror", "Streaming": "Cinema"},
                        "illustration": "rain",
                    },
                ],
            },
            {
                "type": "donut",
                "title": "Mix por gênero",
                "width": "half",
                "data": [{"label": "Terror & Suspense", "value": 4}, {"label": "Ficção & Drama", "value": 6}],
            },
            {
                "type": "comparison",
                "title": "Qual dar play primeiro?",
                "items": [
                    {"title": "Obsessão", "summary": "Terror intenso", "pros": ["91% crítica", "Clima sombrio"]},
                    {"label": "Devoradores de Estrelas", "body": "Aventura sci-fi", "points": ["95% crítica", "Prime Video"]},
                ],
            },
            {
                "type": "facts",
                "title": "Resumo rápido",
                "items": [{"key": "Total avaliado", "value": 10}, {"name": "Média crítica", "value": "90%"}],
            },
            {
                "type": "badges",
                "title": "Filtros",
                "badges": ["Terror", "Sci-Fi", {"label": "Streaming BR", "tone": "success"}],
            },
            {
                "type": "steps_list",
                "title": "Maratona de fim de semana",
                "items": [{"label": "Sexta à noite", "description": "Obsessão com fones de ouvido."}],
            },
            {
                "type": "checklist",
                "title": "Minha lista",
                "items": [
                    {"label": "Devoradores de Estrelas", "checked": True},
                    {"text": "Obsessão", "done": False},
                ],
            },
            {
                "type": "table",
                "title": "Catálogo completo",
                "headers": ["Filme", "Gênero", "Onde assistir"],
                "rows": [
                    {"Filme": "Devoradores de Estrelas", "Gênero": "Sci-Fi", "Onde assistir": "Prime Video"},
                    {"Filme": "Obsessão", "Gênero": "Terror"},
                ],
            },
        ],
    }

    res = ctx.call("atlas_render", {"canvas": raw_canvas})
    assert res["success"] is True, res
    stored = Store().get(res["id"])["canvas"]
    assert stored["title"] == "10 filmes de 2026 que valem seu tempo"
    assert stored["description"].startswith("Curadoria multi-bloco")
    by_type = {b["type"]: b for b in stored["blocks"]}

    assert by_type["callout"]["body"].startswith("Se você curte terror")
    assert by_type["collection"]["id"] == "Destaques-Criticos"
    assert stored["state"]["Destaques-Criticos"]["width"] == "half"
    assert by_type["collection"]["items"][0]["id"] == "Devoradores-de-Estrelas"
    assert by_type["collection"]["items"][0]["score"] == 95.0
    assert by_type["collection"]["items"][0]["source"]["url"].startswith("https://example.com/")
    assert by_type["donut"]["items"][0]["value"] == 4
    assert by_type["comparison"]["options"][0]["name"] == "Obsessão"
    assert by_type["facts"]["entries"][0]["label"] == "Total avaliado"
    assert [b["label"] for b in by_type["badges"]["items"]] == ["Terror", "Sci-Fi", "Streaming BR"]
    assert by_type["steps_list"]["steps"][0]["title"] == "Sexta à noite"
    chk_id = by_type["checklist"]["id"]
    assert by_type["checklist"]["items"] == ["Devoradores de Estrelas", "Obsessão"]
    assert stored["state"][chk_id]["checked"] == [0]
    assert by_type["table"]["rows"] == [
        ["Devoradores de Estrelas", "Sci-Fi", "Prime Video"],
        ["Obsessão", "Terror", ""],
    ]


def test_fenced_protocol_extract_also_normalizes_llm_aliases():
    reply = (
        'Aqui está o resumo:\n```atlas\n'
        '{"title":"Filmes","blocks":[{"type":"callout","title":"Dica","text":"Comece por Obsessão."}]}\n'
        '```\n'
    )
    text, canvas, warning = protocol.extract(reply)
    assert warning is None
    assert canvas is not None
    assert canvas.blocks[0].type == "callout"
    assert canvas.blocks[0].body == "Comece por Obsessão."


def test_normalizer_never_strips_unknown_or_executable_fields():
    ctx = make_host()
    hostile = ctx.call("atlas_render", {
        "canvas": {
            "title": "Hostile",
            "blocks": [
                {"type": "text", "id": "t1", "title": "A", "text": "ok", "onclick": "fetch('/secrets')"},
            ],
        },
    })
    assert hostile["success"] is False
    assert "does not exist" in hostile["error"]

    # Direct schema validation stays strict as well.
    with pytest.raises(ValueError):
        Canvas.model_validate({
            "id": "c1",
            "title": "Hostile",
            "blocks": [{"type": "text", "id": "t1", "title": "A", "text": "ok", "script": "alert(1)"}],
        })

    # Path traversal in block id is not silently rewritten into a harmless slug.
    traversal = canvas_ops.normalize_canvas_input({
        "id": "c1",
        "title": "Traversal",
        "blocks": [{"type": "text", "id": "../outside-id", "title": "A", "text": "x"}],
    })
    assert traversal["blocks"][0]["id"] == "../outside-id"
    with pytest.raises(canvas_ops.CanvasError):
        canvas_ops.validate(traversal)
