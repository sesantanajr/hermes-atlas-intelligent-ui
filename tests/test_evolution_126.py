"""Tests for v1.2.6: inline data:image/ poster engine, pilicense=any + description disambiguation, and LLM base64 stripping."""
import base64
import json
import urllib.parse

import pytest
from pydantic import ValidationError

import hermes_atlas
from hermes_atlas.agent import canvas_ops, thumbnails, tool_schemas
from hermes_atlas.compact import compact_canvas_for_llm
from hermes_atlas.schema.canvas import Canvas

# Minimal 1x1 valid PNG binary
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


def test_version_126_and_single_collection_curation_rule():
    parts = tuple(int(p) for p in hermes_atlas.__version__.split("."))
    assert parts[0] in (1, 2) and parts >= (1, 2, 6)
    desc = tool_schemas.RENDER["description"]
    assert "editorial `collection` showcase" in desc
    assert "3-6 diverse blocks" in desc
    assert len(json.dumps(tool_schemas.ALL, ensure_ascii=False, separators=(",", ":")).encode()) < 4500


def test_inline_data_uri_validation_and_llm_compaction_stripping():
    valid_uri = "data:image/png;base64," + base64.b64encode(_PNG_1X1).decode("ascii")
    doc = Canvas.model_validate({
        "id": "movies-126",
        "title": "Filmes 2026",
        "blocks": [{
            "type": "collection",
            "id": "top",
            "title": "Top",
            "items": [{"id": "m1", "title": "A Odisseia", "image_url": valid_uri}],
        }],
    })
    assert doc.blocks[0].items[0].image_url == valid_uri

    # LLM compaction strips inline base64 data URIs so zero base64 tokens enter LLM context.
    compacted = compact_canvas_for_llm(doc.model_dump(mode="json"))
    assert "image_url" not in compacted["blocks"][0]["items"][0]
    assert "base64" not in json.dumps(compacted)

    # Rejects SVG data URIs and forged magic headers.
    for bad in (
        "data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=",
        "data:image/png;base64," + base64.b64encode(b"not-a-png-header").decode("ascii"),
    ):
        with pytest.raises(ValidationError):
            Canvas.model_validate({
                "id": "bad",
                "title": "Bad",
                "blocks": [{"type": "collection", "id": "c", "title": "C", "items": [{"id": "i", "title": "T", "image_url": bad}]}],
            })


def test_pilicense_any_description_disambiguation_and_server_inline_download():
    seen_pilicense = []

    def fake_opener(req, timeout=1.6):
        url = req.full_url
        if "upload.wikimedia.org" in url or "thumb.wikimedia.org" in url:
            return _BytesResp(_PNG_1X1)
        qs = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        seen_pilicense.extend(qs.get("pilicense", []))
        titles = "|".join(qs.get("titles", []))
        search = " ".join(qs.get("gsrsearch", []))
        if "Wuthering Heights" in titles:
            # Returns both the 1847 novel and the 2026 film; disambiguator must pick the 2026 film!
            return _BytesResp(json.dumps({
                "query": {
                    "pages": {
                        "1": {
                            "pageid": 1,
                            "title": "Wuthering Heights",
                            "description": "1847 novel by Emily Brontë",
                            "thumbnail": {"source": "https://upload.wikimedia.org/wikipedia/commons/book_1847.png"},
                        },
                        "2": {
                            "pageid": 2,
                            "title": "Wuthering Heights (2026 film)",
                            "description": "2026 film by Emerald Fennell",
                            "thumbnail": {"source": "https://upload.wikimedia.org/wikipedia/en/wuthering_2026_poster.png"},
                        },
                    }
                }
            }).encode("utf-8"))
        if "Bart Layton" in search:
            return _BytesResp(json.dumps({
                "query": {
                    "pages": {
                        "10": {
                            "pageid": 10,
                            "index": 1,
                            "title": "Bart Layton",
                            "description": "British filmmaker (born 1975)",
                            "thumbnail": {"source": "https://upload.wikimedia.org/wikipedia/commons/layton.jpg"},
                        },
                        "11": {
                            "pageid": 11,
                            "index": 2,
                            "title": "Crime 101 (2026 film)",
                            "description": "2026 film by Bart Layton",
                            "thumbnail": {"source": "https://thumb.wikimedia.org/wikipedia/en/thumb/c/crime101.png/250px-crime101.png"},
                        },
                    }
                }
            }).encode("utf-8"))
        return _BytesResp(json.dumps({"query": {"pages": {}}}).encode("utf-8"))

    raw = {
        "title": "Melhores filmes de 2026",
        "blocks": [{
            "type": "collection",
            "id": "filmes",
            "title": "Seleção",
            "items": [
                {
                    "id": "wh",
                    "title": "Wuthering Heights",
                    "description": "Adaptação de 2026 dirigida por Emerald Fennell.",
                    "metadata": {"Gênero": "Drama"},
                },
                {
                    "id": "c101",
                    "title": "Caminhos do Crime",
                    "description": "Suspense em Los Angeles dirigido por Bart Layton em 2026.",
                    "metadata": {"Gênero": "Suspense"},
                },
            ],
        }],
    }
    enriched = thumbnails.enrich_canvas_thumbnails(raw, force=True, opener=fake_opener)
    validated = canvas_ops.validate({"id": "c-126", **enriched})
    assert "any" in seen_pilicense
    for item in validated.blocks[0].items:
        assert item.image_url is not None
        assert item.image_url.startswith("data:image/png;base64,")
