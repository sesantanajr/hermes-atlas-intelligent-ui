"""Comprehensive regression suite for Hermes Atlas Intelligent UI v1.4.0."""
from __future__ import annotations

import base64
import json
import re
import urllib.error
from pathlib import Path

import pytest

import hermes_atlas
from hermes_atlas import catalog
from hermes_atlas.agent import canvas_ops, intent, settings as settings_mod, thumbnails
from hermes_atlas.compact import compact_canvas_for_llm
from hermes_atlas.render.markdown import render_canvas
from hermes_atlas.schema.canvas import Canvas
from hermes_atlas.storage.store import CANVAS_LIMIT_BYTES, CANVAS_STORAGE_LIMIT_BYTES, Store
from hermes_host import HostContext, registered

ROOT = Path(__file__).resolve().parents[1]

_PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
)


class _BytesResp:
    def __init__(self, raw: bytes):
        self._raw = raw

    def read(self, n: int = -1) -> bytes:
        return self._raw if n < 0 else self._raw[:n]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def make_host(surface: str = "", **kwargs) -> HostContext:
    ctx, _ = registered(HostContext, surface=surface, **kwargs)
    return ctx


def test_v140_enables_100_percent_of_features_by_default():
    assert hermes_atlas.__version__ == "2.0.0"
    cfg = settings_mod.Settings(None)
    assert cfg.context_hints is True
    assert cfg.resources_tool is True
    assert cfg.proactive_visual_routing is True
    assert cfg.auto_thumbnails is True
    assert cfg.inline_thumbnails is True
    assert cfg.reply_style == "auto"


def test_references_shapes_md_covers_all_77_block_types():
    shapes_text = (ROOT / "skills" / "canvas" / "references" / "shapes.md").read_text(encoding="utf-8")
    documented = {
        m.group(1)
        for line in shapes_text.splitlines()
        if (m := re.match(r"^([a-z][a-z0-9_]*):\s*\{", line.strip()))
    }
    expected = set(catalog.types())
    assert len(expected) == 80
    assert documented == expected, f"Missing or extra block shapes: {expected ^ documented}"


def test_proactive_visual_intent_and_live_search_routing_on_fresh_and_active_profiles():
    # Exact query from user's screenshot ("melhores já lançados em 2026") must trigger curation + live search!
    hit = intent.classify_visual_intent("melhores já lançados em 2026")
    assert hit is not None
    assert hit["kind"] == "curation"
    assert hit["needs_live_search"] is True
    assert "table" in hit["note"] and "collection" in hit["note"]
    assert "LIVE SEARCH FIRST" in hit["note"]

    # Works with host [FORMATO ...] suffix too, unless "interface ESSENCIAL" or voice turn is present.
    with_host_fmt = "Melhores filmes lançados em 2026\n\n[FORMATO DE RESPOSTA ATLAS — interface MAIS VISUAL]"
    assert intent.proactive_visual_note(with_host_fmt) != ""
    essencial = "Melhores filmes lançados em 2026\n\n[FORMATO DE RESPOSTA ATLAS — interface ESSENCIAL: texto direto]"
    assert intent.proactive_visual_note(essencial) == ""
    assert intent.proactive_visual_note("[MODO DE VOZ] melhores filmes de 2026") == ""
    assert intent.proactive_visual_note("melhores filmes de 2026", surface="whatsapp") == ""
    assert intent.proactive_visual_note("melhores filmes de 2026", surface="telegram") == ""
    assert intent.proactive_visual_note("oi, tudo bem?") == ""
    assert intent.proactive_visual_note("corrija o erro de sintaxe nesta linha") == ""

    # Even on a fresh profile where atlas.db does NOT exist yet, pre_llm_call injects the visual hint!
    ctx = make_host(surface="web")
    hints = ctx.fire("pre_llm_call", session_id=ctx.session_id, user_message="melhores já lançados em 2026")
    assert len(hints) == 1
    assert "atlas_render" in hints[0]["context"]
    assert "LIVE SEARCH FIRST" in hints[0]["context"]

    # Comparison, planning, dashboard, and interactive intents also classify cleanly.
    assert intent.classify_visual_intent("Compare Claude Opus vs GPT-5 vs Gemini 2.5")["kind"] == "comparison"
    assert intent.classify_visual_intent("Monte um roteiro de viagem para Lisboa")["kind"] == "planning"
    assert intent.classify_visual_intent("Dashboard executivo de KPIs e indicadores")["kind"] == "dashboard"
    assert intent.classify_visual_intent("Simulador de juros compostos para R$ 50 mil")["kind"] == "interactive"


def test_collection_highlight_badge_normalizer_compaction_and_markdown():
    messy = {
        "title": "Melhores de 2026",
        "blocks": [
            {
                "type": "collection",
                "title": "Os que mais recomendo",
                "items": [
                    {
                        "title": "A Odisseia",
                        "summary": "Épico dirigido por Christopher Nolan.",
                        "destaque": "Destaque: filmado inteiramente em IMAX 70mm.",
                        "streaming": "Cinemas / VOD",
                        "titulo_original": "The Odyssey",
                        "director": "Christopher Nolan",
                        "genre": "Épico / Aventura",
                        "score": "94%",
                        "url": "https://www.bfi.org.uk/odyssey",
                    }
                ],
            },
            {
                "type": "donut",
                "title": "Distribuição por plataforma",
                "items": [{"label": "Prime Video", "value": "45%"}, {"label": "Cinemas", "value": "55"}],
            },
            {
                "type": "timeline",
                "title": "Temporada",
                "items": [{"title": "Estreia IMAX", "body": "Julho", "date": "2026-07-17"}],
            },
        ],
    }
    validated = canvas_ops.validate({"id": "c-140", **messy})
    film = validated.blocks[0].items[0]
    assert film.highlight == "Destaque: filmado inteiramente em IMAX 70mm."
    assert film.badge == "Cinemas / VOD"
    assert film.metadata["Título original"] == "The Odyssey"
    assert film.metadata["Direção"] == "Christopher Nolan"
    assert film.metadata["Gênero"] == "Épico / Aventura"
    assert film.score == 94.0
    assert str(film.source.url) == "https://www.bfi.org.uk/odyssey"
    assert validated.blocks[1].items[0].value == 45.0
    assert validated.blocks[2].items[0].when == "2026-07-17"

    # Markdown export includes badge and highlight
    md = render_canvas(validated.model_dump(mode="json"))
    assert "[Cinemas / VOD]" in md
    assert "Destaque: filmado inteiramente em IMAX 70mm." in md

    # Empty highlight/badge strip out cleanly in compact_canvas_for_llm
    plain = Canvas.model_validate({
        "id": "c-plain",
        "title": "Simples",
        "blocks": [{"type": "collection", "id": "b", "title": "T", "items": [{"id": "i1", "title": "X"}]}],
    })
    dumped = compact_canvas_for_llm(plain.model_dump(mode="json"))
    assert "highlight" not in dumped["blocks"][0]["items"][0]
    assert "badge" not in dumped["blocks"][0]["items"][0]


def test_4stage_poster_engine_inlines_trusted_urls_heals_dead_links_and_uses_itunes_fallback():
    def fake_opener(req, timeout=1.8):
        url = req.full_url
        if "dead-poster.jpg" in url:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if "image.tmdb.org/t/p/w500/live.png" in url:
            return _BytesResp(_PNG_1X1)
        if "mzstatic.com/image/thumb/" in url:
            return _BytesResp(_PNG_1X1)
        if "itunes.apple.com/search" in url:
            return _BytesResp(json.dumps({
                "resultCount": 1,
                "results": [{
                    "trackName": "The Odyssey",
                    "releaseDate": "2026-07-17T07:00:00Z",
                    "artworkUrl100": "https://is1-ssl.mzstatic.com/image/thumb/Video/odyssey/100x100bb.jpg",
                }],
            }).encode("utf-8"))
        if "wikipedia.org/w/api.php" in url:
            return _BytesResp(json.dumps({"query": {"pages": {}}}).encode("utf-8"))
        raise urllib.error.URLError("offline in unit test")

    raw = {
        "title": "Filmes 2026",
        "blocks": [{
            "type": "collection",
            "id": "top",
            "title": "Destaques",
            "items": [
                {
                    "id": "tmdb-supplied",
                    "title": "Devoradores de Estrelas",
                    "image_url": "https://image.tmdb.org/t/p/w500/live.png",
                },
                {
                    "id": "dead-healed",
                    "title": "The Odyssey",
                    "description": "2026 film directed by Christopher Nolan",
                    "metadata": {"Gênero": "Filme épico"},
                    "image_url": "https://image.tmdb.org/t/p/w500/dead-poster.jpg",
                },
            ],
        }],
    }
    enriched = thumbnails.enrich_canvas_thumbnails(raw, force=True, opener=fake_opener)
    items = enriched["blocks"][0]["items"]
    assert items[0]["image_url"].startswith("data:image/")
    assert items[1]["image_url"].startswith("data:image/")
    # Even when canvas title is 'Melhores lançados em 2026' (no 'filmes' word), 'dirigido por' / 'Prime Video' infers 'filme'
    assert thumbnails._infer_hint("Melhores lançados em 2026", "Os cinco que mais recomendo", "Dirigido por Bart Layton Prime Video") == "filme"


def test_dedicated_inline_poster_storage_budget_keeps_256kb_prose_limit_strict():
    # A 45 KB valid inline PNG poster repeated across 8 items = ~360 KB total (> 256 KB prose cap),
    # yet prose is < 5 KB -> MUST save cleanly under CANVAS_STORAGE_LIMIT_BYTES (768 KB)!
    padded_png = _PNG_1X1 + (b"\x00" * 33_000)
    data_uri = "data:image/png;base64," + base64.b64encode(padded_png).decode("ascii")
    assert 44_000 < len(data_uri) < 96_000

    items = [
        {"id": f"m{i}", "title": f"Filme {i}", "description": "Sinopse enxuta.", "image_url": data_uri}
        for i in range(8)
    ]
    rich_canvas = Canvas.model_validate({
        "id": "posters-8",
        "title": "8 Filmes com Pôsteres Inline",
        "blocks": [{"type": "collection", "id": "col", "title": "Top 8", "items": items}],
    })
    raw_bytes = len(rich_canvas.model_dump_json().encode("utf-8"))
    assert CANVAS_LIMIT_BYTES < raw_bytes < CANVAS_STORAGE_LIMIT_BYTES

    saved = Store().save(rich_canvas, 0)
    assert saved["revision"] == 1
    assert len(saved["canvas"]["blocks"][0]["items"]) == 8

    # Meanwhile, > 256 KB of pure text WITHOUT posters is still strictly rejected!
    bloated_rows = [[f"Linha {i}", "x" * 1500] for i in range(190)]
    bloated = Canvas.model_validate({
        "id": "bloated-prose",
        "title": "Excesso de Texto",
        "blocks": [{"type": "table", "id": "t", "title": "T", "columns": ["A", "B"], "rows": bloated_rows}],
    })
    with pytest.raises(ValueError, match="256 KB"):
        Store().save(bloated, 0)


def test_doctor_warns_on_symlinked_profile_plugins_and_metadata_drift(isolated_hermes_home, monkeypatch):
    from hermes_atlas import doctor

    cur = hermes_atlas.__version__
    head_sha = "c" * 40
    stale_sha = "1" * 40
    default_plugin = isolated_hermes_home / "plugins" / doctor.PLUGIN_NAME
    (default_plugin / ".git" / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    (default_plugin / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (default_plugin / ".git" / "refs" / "heads" / "main").write_text(head_sha + "\n", encoding="utf-8")
    (default_plugin / "plugin.yaml").write_text(f'name: atlas-intelligent-ui\nversion: "{cur}"\n', encoding="utf-8")

    # Profile 1: symlinked plugin directory (blocks `hermes -p atlas-ai plugins update`)
    prof_ai = isolated_hermes_home / "profiles" / "atlas-ai" / "plugins"
    prof_ai.mkdir(parents=True, exist_ok=True)
    link = prof_ai / doctor.PLUGIN_NAME
    try:
        link.symlink_to(default_plugin, target_is_directory=True)
    except OSError as exc:
        # Unprivileged Windows runners can exercise the same checks via an NTFS junction.
        if getattr(exc, "winerror", None) != 1314:
            raise
        import _winapi
        _winapi.CreateJunction(str(default_plugin), str(link))

    # Profile 2: real checkout, but stale .install-metadata.json
    prof_code = isolated_hermes_home / "profiles" / "atlas-code" / "plugins" / doctor.PLUGIN_NAME
    (prof_code / ".git" / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    (prof_code / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (prof_code / ".git" / "refs" / "heads" / "main").write_text(head_sha + "\n", encoding="utf-8")
    (prof_code / "plugin.yaml").write_text(f'name: atlas-intelligent-ui\nversion: "{cur}"\n', encoding="utf-8")
    (prof_code.parent / ".install-metadata.json").write_text(
        json.dumps({doctor.PLUGIN_NAME: {"revision": stale_sha}}), encoding="utf-8"
    )

    monkeypatch.setattr(doctor, "ROOT", default_plugin)
    status, name, detail = doctor.check_sibling_profiles()
    assert (status, name) == (doctor.WARN, "profile fleet")
    assert "atlas-ai (symlink blocks" in detail
    assert f"atlas-code (metadata {stale_sha[:7]} != {head_sha[:7]})" in detail

    # Even when running inside the symlinked profile where ROOT resolved to default_plugin, install record warns!
    monkeypatch.setenv("HERMES_HOME", str(isolated_hermes_home / "profiles" / "atlas-ai"))
    rec_status, rec_name, rec_detail = doctor.check_install_record()
    assert (rec_status, rec_name) == (doctor.WARN, "install record")
    assert "is a symlink" in rec_detail

