import time
import threading
from types import SimpleNamespace

import pytest

from hermes_atlas import catalog
from hermes_atlas.agent import hooks, intent, thumbnails
from hermes_host import HostContext, registered


def test_light_index_and_legacy_shapes_are_both_available():
    ctx, _ = registered(HostContext, surface="web")
    overview = ctx.call("atlas_components", {"format": "index"})
    assert overview["count"] == 80
    assert {t for group in overview["types"].values() for t in group} == set(catalog.types())
    assert len(str(overview)) < len(str(ctx.call("atlas_components"))) / 8
    assert ctx.call("atlas_components", {"format": "index", "category": "data"})["count"] < 80
    assert ctx.call("atlas_components", {"format": "index", "types": ["gantt", "gantt", "unknown"]})["count"] == 1


def test_all_catalogue_types_reachable_by_explicit_request():
    kinds = catalog.types()
    assert len(set(kinds)) == 80
    for kind in kinds:
        result = intent.classify_visual_intent(f"Create a canvas with the {kind} block", surface="desktop")
        assert result and kind in result["note"] and "atlas_render" in result["note"]
        assert len(result["note"]) < 340


@pytest.mark.parametrize("text,kind", [
    ("Faça um gráfico das vendas por trimestre", "data"),
    ("Crie um mapa interativo com os parques", "spatial"),
    ("Mostre um fluxograma da triagem", "workflow"),
    ("Pesquise as tendências e inclua fontes", "research"),
    ("Compare dois notebooks, preços de hoje", "comparison"),
    ("Plano de estudos para 4 semanas", "study"),
    ("Monte um orçamento mensal", "finance"),
    ("Build a timeline of milestones", "planning"),
    ("Visualize um dashboard de KPIs", "dashboard"),
    ("Quero uma enquete de satisfação", "interactive"),
    ("Melhores filmes para 2026", "curation"),
])
def test_targeted_request_has_a_short_recipe(text, kind):
    result = intent.classify_visual_intent(text)
    assert result["kind"] == kind
    assert len(result["note"]) < 360


@pytest.mark.parametrize("text", [
    "Melhores filmes de 2026, só texto", "Dashboard, sem canvas", "O que é um histograma?",
    "Otimize o dashboard do projeto", "Como configurar o kanban?", "Compare a e b, markdown only",
    "Atualizei o canvas existente", "Qual a capital da França?\n\n[FORMATO ATLAS v4]\ncanvas com dashboard",
])
def test_respect_output_and_technical_questions(text):
    assert not intent.proactive_visual_note(text)


def test_context_and_attachment_handling():
    message = "Monte um gráfico de preços sem pesquisar\n" + ("dados " * 2500)
    result = intent.classify_visual_intent(message)
    assert result["kind"] == "data" and not result["needs_live_search"]
    assert intent.classify_visual_intent("Compare os preços de hoje")["needs_live_search"]
    settings = SimpleNamespace(context_hints=False, proactive_visual_routing=True, reply_style="text")
    hook = hooks.make_pre_llm_call(settings)
    assert hook(user_message=message) is None
    settings.reply_style = "auto"
    assert hook(user_message=message, platform="desktop")["context"]
    for surface in ("cli", "tui", "telegram", "whatsapp", "cron", "slack"):
        assert hook(user_message=message, platform=surface) is None


def test_library_error_does_not_disable_visual_hints(monkeypatch):
    def offline(**kwargs):
        raise OSError("offline")
    monkeypatch.setattr(hooks, "database_path", offline)
    hook = hooks.make_pre_llm_call(SimpleNamespace(context_hints=True, proactive_visual_routing=True))
    assert "atlas_render" in hook(session_id="s", platform="desktop", user_message="Monte um cronograma")["context"]


def test_clean_sessions_invalidated_by_wal_and_profile(monkeypatch, tmp_path):
    from hermes_atlas.storage import store
    a, b = tmp_path / "a.db", tmp_path / "b.db"
    a.touch()
    b.touch()
    current = [a]
    calls = []
    monkeypatch.setattr(hooks, "database_path", lambda **kw: current[0])
    monkeypatch.setattr(store, "Store", lambda: SimpleNamespace(user_changes=lambda ids: calls.append(ids) or []))
    hook = hooks.make_pre_llm_call(SimpleNamespace(context_hints=True, proactive_visual_routing=False))
    for _ in range(4):
        hook(session_id="first")
    assert len(calls) == 1
    (tmp_path / "a.db-wal").write_bytes(b"changed")
    hook(session_id="first")
    hook(session_id="second")
    current[0] = b
    hook(session_id="first")
    assert len(calls) == 4


def test_slow_posters_share_deadline_and_late_results_cannot_write(monkeypatch):
    done = threading.Event()
    release = threading.Event()
    def wait(url):
        release.wait(2)
        done.set()
        return "data:image/png;base64,late"
    monkeypatch.setattr(thumbnails, "_cached_inline_download", wait)
    monkeypatch.setattr(thumbnails, "_POSTER_SECONDS", .08)
    items = [dict(id=str(i), title=f"Film {i}", image_url=f"https://image.tmdb.org/t/p/w300/{i}.jpg") for i in range(12)]
    data = dict(title="Filmes", blocks=[dict(type="collection", items=items)])
    start = time.monotonic()
    try:
        thumbnails.enrich_canvas_thumbnails(data, force=True)
        assert time.monotonic() - start < .7
        before = repr(data)
    finally:
        release.set()
    assert done.wait(1)
    assert repr(data) == before and "base64,late" not in before
