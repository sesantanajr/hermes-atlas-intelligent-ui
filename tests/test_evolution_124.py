"""Tests for the 1.2.4 evolution: 16 thumbnail themes, 1-step 77-block shapes, zero-retry normalizer, and Hermes v1.0.0 fleet checks."""
import json
from pathlib import Path

import pytest

import hermes_atlas
from hermes_atlas import catalog, doctor, runtime
from hermes_atlas.agent import canvas_ops
from hermes_atlas.schema.canvas import Canvas
from hermes_host import HostContext, registered

ROOT = Path(__file__).resolve().parents[1]


def make_host(**kwargs):
    ctx, _ = registered(HostContext, **kwargs)
    return ctx


def test_version_124_and_hermes_v100_skill_index_frontloading():
    parts = tuple(int(p) for p in hermes_atlas.__version__.split("."))
    assert parts[:2] == (1, 2) and parts >= (1, 2, 4)
    skill_path = ROOT / "skills" / "canvas" / "SKILL.md"
    raw = skill_path.read_bytes()
    text = raw.decode("utf-8")
    assert len(raw) <= 6500 and len(text) < 6500

    desc_line = next(line for line in text.splitlines() if line.startswith("description:"))
    desc = desc_line.split(":", 1)[1].strip().strip('"')
    assert len(desc) > 60
    first_60 = desc[:60].lower()
    # Hermes v1.0.0 defaults skills.index_desc_limit to 60 chars; key triggers must sit inside chars 0..60.
    for trigger in ("77-block", "ui", "canvases", "charts", "cards", "maps"):
        assert trigger in first_60


def test_all_16_collection_illustration_themes_validate():
    themes = (
        "coast", "orbit", "rain", "dining", "cinema", "horror", "scifi", "music",
        "book", "tech", "cloud", "security", "finance", "shopping", "travel", "health",
    )
    items = [{"id": f"i-{t}", "title": t.title(), "illustration": t} for t in themes]
    canvas = Canvas.model_validate({
        "id": "themes-16",
        "title": "16 Temas",
        "blocks": [{"type": "collection", "id": "col", "title": "Temas", "items": items}],
    })
    assert [it.illustration for it in canvas.blocks[0].items] == list(themes)


def test_atlas_components_exposes_shapes_in_one_step_and_matches_pt_en_synonyms():
    ctx = make_host()
    overview = ctx.call("atlas_components")
    assert overview["count"] == 77
    for group in overview["categories"]:
        for kind, summary in group["types"].items():
            assert "Shape: {" in summary, f"{kind} missing inline shape"

    movie_hits = ctx.call("atlas_components", {"q": "filmes"})["matches"]
    assert any(m["type"] == "collection" and m["shape"].startswith("{") for m in movie_hits)

    gantt_hits = ctx.call("atlas_components", {"q": "cronograma"})["matches"]
    assert any(m["type"] == "gantt" and "tasks" in m["shape"] for m in gantt_hits)


def test_expanded_zero_retry_normalizer_across_all_families():
    messy = {
        "heading": "Curadoria & Operação",
        "blocks": [
            {
                "type": "collection",
                "title": "Filmes",
                "items": [
                    {"name": "Duna 2", "poster": "https://example.org/dune.jpg", "illustration": "sci-fi", "score": "94%"},
                    {"name": "Nosferatu", "thumb": "terror", "summary": "Gótico"},
                ],
            },
            {"type": "image", "title": "Capa", "src": "atlas:cinema", "caption": "Sala"},
            {
                "type": "gallery",
                "title": "Fotos",
                "images": [
                    {"url": "atlas:camera", "caption": "Lente"},
                    {"url": "atlas:cinema", "caption": "Palco"},
                ],
            },
            {
                "type": "radar",
                "title": "Perfil",
                "items": [
                    {"name": "Roteiro", "value": 90},
                    {"name": "Fotografia", "value": 95},
                    {"name": "Ritmo", "value": 84},
                ],
            },
            {"type": "histogram", "title": "Latência", "values": [10, 12, 15, 20, 22]},
            {"type": "progress", "title": "Rollout", "value": 7, "max": 10},
            {"type": "entity", "name": "Denis Villeneuve", "description": "Cineasta canadense", "facts": [{"key": "Obra", "value": "Duna"}]},
            {"type": "product", "title": "Ingresso VIP", "price_cents": 6500, "summary": "Sala IMAX", "options": [{"name": "Noite"}]},
            {"type": "flashcards", "title": "Revisão", "cards": [{"front": "O que é FinOps?", "back": "Gestão financeira cloud"}]},
            {
                "type": "quiz",
                "title": "Teste",
                "question": "Qual protocolo é seguro?",
                "choices": ["HTTP", "HTTPS"],
                "correct": "HTTPS",
                "explanation": "Usa TLS.",
            },
            {"type": "poll", "title": "Voto", "question": "Melhor sessão?", "choices": ["19h", "21h30"]},
            {
                "type": "kanban",
                "title": "Sprint",
                "columns": ["Backlog", "Em andamento"],
                "cards": [{"title": "Migrar M365", "status": "Backlog"}],
            },
        ],
    }
    validated = canvas_ops.validate({"id": "c-124", **messy})
    by_type = {b.type: b for b in validated.blocks}
    assert str(by_type["collection"].items[0].image_url) == "https://example.org/dune.jpg"
    assert by_type["collection"].items[0].illustration == "scifi"
    assert by_type["collection"].items[1].illustration == "horror"
    assert by_type["image"].photo.src == "atlas:cinema"
    assert by_type["gallery"].photos[0].src == "atlas:camera"
    assert by_type["radar"].axes[0].max == 100
    assert len(by_type["histogram"].samples) == 5
    assert (by_type["progress"].completed, by_type["progress"].total) == (7, 10)
    assert by_type["entity"].category == "Perfil"
    assert by_type["quiz"].answer_id == by_type["quiz"].options[1].id
    assert [c.id for c in by_type["kanban"].columns] == ["Backlog", "Em-andamento"]

    # Strict validation still blocks unknown/executable attributes.
    with pytest.raises(canvas_ops.CanvasError):
        canvas_ops.validate({
            "id": "bad",
            "title": "Bad",
            "blocks": [{"type": "text", "id": "t", "title": "T", "text": "ok", "onclick": "evil()"}],
        })


def test_runtime_gateway_url_honors_api_server_port_and_sibling_profiles(tmp_path, monkeypatch):
    monkeypatch.delenv("ATLAS_HERMES_URL", raising=False)
    monkeypatch.setenv("API_SERVER_HOST", "0.0.0.0")
    monkeypatch.setenv("API_SERVER_PORT", "9123")
    default_home = tmp_path / ".hermes"
    sibling_home = default_home / "profiles" / "atlas-ai"
    assert runtime.gateway_url(default_home) == "http://127.0.0.1:9123/v1"
    assert runtime.gateway_url(sibling_home) == "http://127.0.0.1:9123/p/atlas-ai/v1"


def test_doctor_detects_sibling_profile_version_drift(isolated_hermes_home, monkeypatch):
    cur = hermes_atlas.__version__
    default_plugin = isolated_hermes_home / "plugins" / doctor.PLUGIN_NAME
    sibling_ok = isolated_hermes_home / "profiles" / "atlas-ai" / "plugins" / doctor.PLUGIN_NAME
    sibling_stale = isolated_hermes_home / "profiles" / "atlas-search" / "plugins" / doctor.PLUGIN_NAME
    for folder in (default_plugin, sibling_ok, sibling_stale):
        folder.mkdir(parents=True, exist_ok=True)
    (default_plugin / "plugin.yaml").write_text(f'name: atlas-intelligent-ui\nversion: "{cur}"\n', encoding="utf-8")
    (sibling_ok / "plugin.yaml").write_text(f'name: atlas-intelligent-ui\nversion: "{cur}"\n', encoding="utf-8")
    (sibling_stale / "plugin.yaml").write_text('name: atlas-intelligent-ui\nversion: "1.2.1"\n', encoding="utf-8")
    monkeypatch.setattr(doctor, "ROOT", default_plugin)

    status, name, detail = doctor.check_sibling_profiles()
    assert (status, name) == (doctor.WARN, "profile fleet")
    assert "atlas-search (1.2.1)" in detail

    (sibling_stale / "plugin.yaml").write_text(f'name: atlas-intelligent-ui\nversion: "{cur}"\n', encoding="utf-8")
    status, _, detail = doctor.check_sibling_profiles()
    assert status == doctor.OK and f"3 profiles aligned on {cur}" in detail
