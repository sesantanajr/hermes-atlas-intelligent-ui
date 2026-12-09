"""Tests for v1.2.5: automatic Wikimedia poster resolver, entity image_url, and zero-turn fast-path schemas."""
import io
import json
import urllib.parse

import hermes_atlas
from hermes_atlas.agent import canvas_ops, thumbnails, tool_schemas


class _FakeResp:
    def __init__(self, payload: dict):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_version_125_and_zero_turn_fast_path_in_render_schema():
    parts = tuple(int(p) for p in hermes_atlas.__version__.split("."))
    assert parts[:2] == (1, 2) and parts >= (1, 2, 5)
    desc = tool_schemas.RENDER["description"]
    assert "posters auto-resolve" in desc
    assert "skip skill_view/atlas_components" in desc
    assert "collection:{items:" in desc
    tools_bytes = len(json.dumps(tool_schemas.ALL, ensure_ascii=False, separators=(",", ":")).encode())
    assert tools_bytes < 4500


def test_enrich_canvas_thumbnails_resolves_wikimedia_posters_and_blocks_untrusted_hosts():
    def fake_opener(req, timeout=1.5):
        url = req.full_url
        qs = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        titles = "|".join(qs.get("titles", []))
        search = " ".join(qs.get("gsrsearch", []))
        if "A Odisseia" in titles:
            return _FakeResp({
                "query": {
                    "pages": {
                        "10": {
                            "pageid": 10,
                            "title": "A Odisseia (filme)",
                            "thumbnail": {
                                "source": "https://upload.wikimedia.org/wikipedia/pt/6/6d/A_Odisseia.webp?utm_source=api"
                            },
                        }
                    }
                }
            })
        if "Devoradores de Estrelas" in titles:
            # Simulates PT Wikipedia redirect to Project Hail Mary
            return _FakeResp({
                "query": {
                    "pages": {
                        "20": {
                            "pageid": 20,
                            "title": "Project Hail Mary",
                            "thumbnail": {
                                "source": "https://upload.wikimedia.org/wikipedia/pt/8/82/Devoradores-de-estrelas2.jpg"
                            },
                        }
                    }
                }
            })
        if "Christopher Nolan" in titles or "Christopher Nolan" in search:
            return _FakeResp({
                "query": {
                    "pages": {
                        "30": {
                            "pageid": 30,
                            "index": 1,
                            "title": "Christopher Nolan",
                            "thumbnail": {
                                "source": "https://thumb.wikimedia.org/wikipedia/commons/9/95/Christopher_Nolan.jpg"
                            },
                        }
                    }
                }
            })
        if "Malicious" in titles or "Malicious" in search:
            return _FakeResp({
                "query": {
                    "pages": {
                        "40": {
                            "pageid": 40,
                            "title": "Malicious",
                            "thumbnail": {"source": "https://evil.example/tracker.jpg"},
                        }
                    }
                }
            })
        return _FakeResp({"query": {"pages": {}}})

    raw = {
        "title": "Melhores filmes de 2026",
        "blocks": [
            {
                "type": "collection",
                "id": "filmes",
                "title": "Seleção",
                "items": [
                    {"id": "f1", "title": "1. A Odisseia", "metadata": {"Gênero": "Fantasia"}},
                    {"id": "f2", "title": "Devoradores de Estrelas (2026)"},
                    {"id": "f3", "title": "Malicious"},
                ],
            },
            {
                "type": "entity",
                "id": "dir",
                "title": "Diretor",
                "name": "Christopher Nolan",
                "category": "Cinema",
                "summary": "Cineasta.",
            },
        ],
    }
    enriched = thumbnails.enrich_canvas_thumbnails(raw, force=True, opener=fake_opener)
    validated = canvas_ops.validate({"id": "c-125", **enriched})
    items = validated.blocks[0].items
    assert str(items[0].image_url) == "https://upload.wikimedia.org/wikipedia/pt/6/6d/A_Odisseia.webp"
    assert str(items[1].image_url) == "https://upload.wikimedia.org/wikipedia/pt/8/82/Devoradores-de-estrelas2.jpg"
    assert items[2].image_url is None
    assert str(validated.blocks[1].image_url) == "https://thumb.wikimedia.org/wikipedia/commons/9/95/Christopher_Nolan.jpg"
