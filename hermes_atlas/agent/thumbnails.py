"""Automatic high-precision thumbnail resolution & sandbox-CSP-proof inline poster engine (v2.0.0).

Four-stage pipeline designed for zero Wikimedia HTTP 429 throttling, cross-language (PT-BR <-> EN)
accuracy on 2025/2026+ releases, dead-link self-healing, and 100% compatibility with strict sandboxed
iframe CSPs (``img-src data: blob:``):

1. **Batched MediaWiki ``pageimages|description`` lookup** (``pt.wikipedia.org`` then
   ``en.wikipedia.org``) with ``pilicense=any`` (required for fair-use theatrical film posters on
   English Wikipedia) and ``redirects=1``, resolving an entire canvas in 1-2 batched requests.
2. **Context-aware proper-noun & year search bridge** for localized titles without a ``ptwiki``
   page yet (e.g. *Caminhos do Crime* -> *Crime 101 (2026 film)*, *A Noiva!* -> *The Bride!*),
   plus optional local SearXNG loopback title-discovery bridge (`127.0.0.1:8888`) when available.
3. **Apple iTunes / Apple TV Official Artwork & OpenLibrary Covers fallback** (zero API key,
   ``country=BR`` + ``country=US``) for localized releases, movies, series, books, albums and apps
   whose Wikipedia pages lack a thumbnail.
4. **Server-side raster ``data:image/(webp|jpeg|png);base64,...`` inlining & trusted-URL healing**
   (including LLM-supplied trusted HTTPS ``image_url``s and optional Pillow WebP Retina compression)
   so posters always render whole with zero clicks inside strict CSP sandboxed iframes.
"""
from __future__ import annotations

import base64
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar, copy_context
from time import monotonic
from functools import lru_cache
import io
import json
import os
import re
import unicodedata
import urllib.parse
import urllib.request

# A slow image must not multiply a chat's wait by the number of posters.
# All I/O in a production render shares a single budget, including self-healing.
_POSTER_SECONDS = 3.5
_UNTIL = ContextVar("atlas_poster_deadline", default=None)
_WORKERS = ThreadPoolExecutor(max_workers=4, thread_name_prefix="atlas-art")


def _remaining(limit):
    deadline = _UNTIL.get()
    if deadline is None:
        return limit
    left = deadline - monotonic()
    if left <= 0:
        raise TimeoutError("poster budget exhausted")
    return min(limit, left)


def _submit(fn, *args, **kwargs):
    return _WORKERS.submit(copy_context().run, fn, *args, **kwargs)


_USER_AGENT = (
    "HermesAtlasIntelligentUI/2.0.0 "
    "(https://github.com/sesantanajr/hermes-atlas-intelligent-ui; contact@portalatlas.app) "
    "Python-urllib/3.12"
)
_WIKI_IMAGE_HOSTS = frozenset({"upload.wikimedia.org", "thumb.wikimedia.org"})
_TRUSTED_MEDIA_HOSTS = frozenset({
    "upload.wikimedia.org",
    "thumb.wikimedia.org",
    "image.tmdb.org",
    "m.media-amazon.com",
    "ia.media-imdb.com",
    "i.scdn.co",
    "covers.openlibrary.org",
    "books.google.com",
    "images.unsplash.com",
    "avatars.githubusercontent.com",
})
_LEADING_RANK_RE = re.compile(r"^\s*(?:#?\d+[.º°)\-:]\s*)+")
_PAREN_CAPTURE_RE = re.compile(r"\(([^()]{2,80})\)")
_YEAR_RE = re.compile(r"\b(202[4-9]|19\d{2}|20[01]\d)\b")
_PROPER_SEQ_RE = re.compile(r"\b([A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ]{2,}(?:\s+[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ]{2,})+)\b")
_STOP_TOKENS = frozenset({
    "the", "and", "for", "with", "from", "uma", "uns", "umas", "para", "com", "por", "que",
    "filme", "film", "movie", "serie", "series", "livro", "book", "jogo", "game",
})
_ORIGINAL_META_KEYS = frozenset({"original", "titulo original", "original title", "title", "en"})
_STOP_PROPER = frozenset({
    "Prime Video", "Apple Tv", "Netflix", "Disney Plus", "Hbo Max", "Rotten Tomatoes",
    "Sight And Sound", "Los Angeles", "Nova York", "New York", "Estados Unidos", "Brasil",
    "Globo De Ouro", "Golden Globes",
})

_FILM_POSITIVE_RE = re.compile(
    r"\b(filme|film|longa-metragem|motion picture|document[aá]rio|documentary|anima[cç][aã]o|animated|cinema|thriller|horror|sci-fi)\b"
)
_FILM_NEGATIVE_RE = re.compile(
    r"\b(romance de|livro de|novel by|book by|novella|hist[oó]ria em quadrinhos|comic book|"
    r"s[eé]rie de super-hero|personagem|fictional character|actress|actor|filmmaker|screenwriter|"
    r"ator|atriz|cineasta|escritor|born \d{4}|nascid[oa] em|banda|album by|[aá]lbum de|"
    r"munic[ií]pio|painting|pintura|nationalistic concept|conceito|disambiguation|desambigua[cç][aã]o)\b"
)

_MAX_INLINE_BYTES = 68_000
_MAX_RAW_DOWNLOAD_BYTES = 320_000
_MAX_DATA_URI_CHARS = 94_000
_MAX_CANVAS_INLINE_BYTES = 480_000


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.casefold())
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


def _clean_title(raw: str) -> str:
    cleaned = _LEADING_RANK_RE.sub("", raw.strip())
    cleaned = re.sub(r"\s*\((?:19|20)\d{2}\)\s*$", "", cleaned).strip()
    return cleaned


def _extract_alt_titles(raw_title: str, metadata: dict | None, extra_text: str = "") -> list[str]:
    alts: list[str] = []
    for match in _PAREN_CAPTURE_RE.findall(raw_title):
        cand = match.strip()
        if not re.fullmatch(r"(?:19|20)\d{2}", cand) and len(cand) >= 2:
            alts.append(cand)
    if isinstance(metadata, dict):
        for k, v in metadata.items():
            if _fold(str(k)).strip() in _ORIGINAL_META_KEYS and isinstance(v, str) and v.strip():
                alts.append(_clean_title(v))
    if extra_text:
        for m in re.findall(r"(?:original|ingl[eê]s)\s*:\s*([A-Z0-9][A-Za-z0-9 !?:,'\-]{2,60})", extra_text):
            alts.append(_clean_title(m))
    base = re.sub(r"\s*\([^()]*\)\s*", " ", _clean_title(raw_title)).strip()
    if base and base != _clean_title(raw_title):
        alts.insert(0, base)
    return list(dict.fromkeys(a for a in alts if 2 <= len(a) <= 100))


def _tokens(text: str) -> list[str]:
    return [tok for tok in re.findall(r"[a-z0-9]+", _fold(text)) if len(tok) > 2 and tok not in _STOP_TOKENS]


def _titles_match(query_title: str, page_title: str) -> bool:
    q_fold = _fold(query_title).strip()
    p_clean = re.sub(r"\s*\([^)]*\)", "", _fold(page_title)).strip()
    if not q_fold or not p_clean:
        return False
    if q_fold == p_clean:
        return True
    if (q_fold in p_clean or p_clean in q_fold) and min(len(q_fold), len(p_clean)) >= max(len(q_fold), len(p_clean)) * 0.78:
        return True
    q_toks = _tokens(q_fold)
    p_toks = _tokens(p_clean)
    if not q_toks or not p_toks:
        return False
    needed = 1 if (len(q_toks) == 1 and len(p_toks) == 1) else min(2, min(len(q_toks), len(p_toks)))
    if min(len(q_toks), len(p_toks)) == 1 and max(len(q_toks), len(p_toks)) > 1:
        return False
    matched_p: set[int] = set()
    hits = 0
    for qt in q_toks:
        for idx, pt in enumerate(p_toks):
            if idx in matched_p:
                continue
            if qt == pt or (len(qt) >= 5 and len(pt) >= 5 and qt[:5] == pt[:5]):
                matched_p.add(idx)
                hits += 1
                break
    return hits >= needed


def _is_trusted_media_host(hostname: str) -> bool:
    h = (hostname or "").lower()
    return h in _TRUSTED_MEDIA_HOSTS or h.endswith(".mzstatic.com")


def _safe_wiki_image(url: object) -> str | None:
    if not isinstance(url, str) or not url.startswith("https://"):
        return None
    clean = url.split("?", 1)[0]
    parsed = urllib.parse.urlsplit(clean)
    if parsed.scheme == "https" and (parsed.hostname or "").lower() in _WIKI_IMAGE_HOSTS and not parsed.username:
        return clean
    return None


def _safe_trusted_media_image(url: object) -> str | None:
    if not isinstance(url, str) or not url.startswith("https://"):
        return None
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.username or parsed.password:
        return None
    host = (parsed.hostname or "").lower()
    if not _is_trusted_media_host(host):
        return None
    if host in _WIKI_IMAGE_HOSTS:
        return url.split("?", 1)[0]
    return url


def _infer_hint(canvas_title: str, block_title: str, extra_text: str) -> str:
    bag = _fold(f"{canvas_title} {block_title} {extra_text}")
    if re.search(r"\b(series?|seriados?|temporadas?|episodios?|tv show|minisserie|sitcom)\b", bag) and not re.search(r"\b(filmes?|cinema|longa)\b", bag):
        return "série"
    if re.search(
        r"\b(filmes?|cinema|cinemas|movies?|films?|longa|imax|oscar|globo de ouro|cannes|veneza|sundance|"
        r"box office|bilheteria|diretor|diretora|direcao|dirigid[oa]|elenco|estrelad[oa]|roteirista|"
        r"onde assistir|prime video|apple tv|netflix|mubi|disney|hbo|vod|rotten tomatoes|letterboxd|"
        r"ficcao cientifica|sci-fi|suspense|thriller|terror|horror|comedia|animacao|documentario)\b",
        bag,
    ):
        return "filme"
    if re.search(r"\b(livros?|leituras?|books?|autores?|escritor|romances?|editora|isbn|paginas)\b", bag):
        return "livro"
    if re.search(r"\b(jogos?|games?|playstation|xbox|nintendo|steam|gameplay)\b", bag):
        return "jogo"
    if re.search(r"\b(albuns?|musicas?|spotify|playlist|podcasts?|faixas|gravadora)\b", bag):
        return "música"
    if re.search(r"\b(apps?|aplicativos?|softwares?)\b", bag):
        return "app"
    return ""


def _score_page(page: dict, *, hint: str, strict_media: bool, years: list[str], context_fold: str) -> int:
    src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
    if not src:
        return -999
    p_title = _fold(str(page.get("title") or ""))
    desc = _fold(str(page.get("description") or ""))
    combined = f"{p_title} {desc}"
    score = 10
    if "(" in p_title:
        score += 3
    if strict_media and hint == "filme":
        if _FILM_NEGATIVE_RE.search(desc) and not _FILM_POSITIVE_RE.search(p_title):
            return -500
        if _FILM_POSITIVE_RE.search(combined):
            score += 18
        elif desc:
            score -= 12
    for yr in years[:2]:
        if yr in combined:
            score += 9
    for word in re.findall(r"[a-z]{5,}", desc):
        if word not in _STOP_TOKENS and word in context_fold:
            score += 6
            break
    return score


def _fetch_json(url: str, opener=None, timeout: float = 1.8) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    open_fn = opener or urllib.request.urlopen
    with open_fn(req, timeout=_remaining(timeout)) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _detect_raster_mime(raw: bytes) -> str | None:
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    return None


def _compress_raster_if_possible(raw: bytes) -> tuple[bytes, str] | None:
    """Optionally transcode oversized raster posters to crisp ~14 KB 240px WebP when Pillow is present."""
    mime = _detect_raster_mime(raw)
    if not mime:
        return None
    if len(raw) <= 24_000 or (len(raw) <= 36_000 and mime == "image/webp"):
        return raw, mime
    try:
        from PIL import Image  # optional runtime acceleration; never required by plugin.yaml
    except Exception:
        return (raw, mime) if len(raw) <= _MAX_INLINE_BYTES else None
    try:
        with Image.open(io.BytesIO(raw)) as img:
            img_rgb = img.convert("RGBA" if img.mode in ("RGBA", "LA") else "RGB")
            w, h = img_rgb.size
            if w > 240 or h > 360:
                img_rgb.thumbnail((240, 360), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img_rgb.save(buf, format="WEBP", quality=80, method=4)
            webp_bytes = buf.getvalue()
            if webp_bytes and len(webp_bytes) <= _MAX_INLINE_BYTES and _detect_raster_mime(webp_bytes) == "image/webp":
                return webp_bytes, "image/webp"
    except Exception:
        pass
    return (raw, mime) if len(raw) <= _MAX_INLINE_BYTES else None


@lru_cache(maxsize=384)
def _cached_inline_download(url: str) -> str | None:
    return _download_as_data_uri(url, opener=None)


def _download_as_data_uri(url: str, *, opener=None) -> str | None:
    safe = _safe_trusted_media_image(url)
    if not safe:
        return None
    open_fn = opener or urllib.request.urlopen
    candidates = [safe]
    smaller = re.sub(r"/\d+px-", "/180px-", safe, count=1)
    if smaller != safe:
        candidates.append(smaller)
    smaller2 = re.sub(r"/\d+px-", "/120px-", safe, count=1)
    if smaller2 not in candidates:
        candidates.append(smaller2)
    for target in candidates:
        req = urllib.request.Request(target, headers={"User-Agent": _USER_AGENT})
        try:
            with open_fn(req, timeout=_remaining(1.8)) as resp:
                raw = resp.read(_MAX_RAW_DOWNLOAD_BYTES + 1)
        except Exception:
            continue
        if not raw or len(raw) > _MAX_RAW_DOWNLOAD_BYTES:
            continue
        packed = _compress_raster_if_possible(raw)
        if not packed:
            continue
        final_bytes, mime = packed
        encoded = base64.b64encode(final_bytes).decode("ascii")
        uri = f"data:{mime};base64,{encoded}"
        if len(uri) <= _MAX_DATA_URI_CHARS:
            return uri
    return None


def _extract_context_queries(title: str, context_text: str, years: list[str], en_hint: str) -> list[str]:
    queries: list[str] = []
    propers: list[str] = []
    for seq in _PROPER_SEQ_RE.findall(context_text):
        cleaned = seq.strip()
        if cleaned.title() not in _STOP_PROPER and _fold(cleaned) != _fold(title):
            propers.append(cleaned)
    propers = list(dict.fromkeys(propers))
    yr = years[0] if years else "2026"
    media_word = en_hint or "film"
    if propers:
        queries.append(f"{' '.join(propers[:2])} {yr} {media_word}".strip())
        if len(propers) >= 1:
            queries.append(f"{propers[0]} {yr} {media_word}".strip())
            queries.append(f"{propers[0]} {media_word}".strip())
    return list(dict.fromkeys(queries))


def _candidates_for(names: list[str], lang: str, hint: str, years: list[str], strict_media: bool) -> list[str]:
    out: list[str] = []
    yr = years[0] if years else "2026"
    for name in names:
        if strict_media and hint == "filme":
            if lang == "pt":
                out.extend([f"{name} (filme de {yr})", f"{name} (filme)", name])
            else:
                out.extend([f"{name} ({yr} film)", f"{name} (film)", name])
        elif hint:
            h = {"filme": "film", "série": "TV series", "livro": "book", "jogo": "video game"}.get(hint, hint) if lang == "en" else hint
            out.extend([f"{name} ({h})", name])
        else:
            out.append(name)
    return list(dict.fromkeys(c for c in out if c))


def _query_batch(lang: str, titles: list[str], *, opener=None) -> tuple[dict[str, str], dict[str, dict]]:
    """Query up to 48 titles in a single MediaWiki API call and return ``(alias_to_canonical, pages_by_title)``."""
    if not titles:
        return {}, {}
    params = urllib.parse.urlencode({
        "action": "query",
        "titles": "|".join(titles[:48]),
        "redirects": 1,
        "prop": "pageimages|description",
        "piprop": "thumbnail",
        "pilicense": "any",
        "pithumbsize": 240,
        "format": "json",
    })
    data = _fetch_json(f"https://{lang}.wikipedia.org/w/api.php?{params}", opener=opener)
    q = data.get("query") or {}
    norm_map = {str(n.get("from", "")): str(n.get("to", "")) for n in (q.get("normalized") or []) if isinstance(n, dict)}
    redir_map = {str(r.get("from", "")): str(r.get("to", "")) for r in (q.get("redirects") or []) if isinstance(r, dict)}
    pages_by_title: dict[str, dict] = {}
    for page in (q.get("pages") or {}).values():
        if isinstance(page, dict) and page.get("title") and "missing" not in page:
            pages_by_title[str(page["title"])] = page

    alias_map: dict[str, str] = {}
    for t in titles[:48]:
        cur = norm_map.get(t, t)
        seen = {cur}
        while cur in redir_map and redir_map[cur] not in seen:
            cur = redir_map[cur]
            seen.add(cur)
        alias_map[t] = cur
    return alias_map, pages_by_title


def _itunes_lookup(clean: str, hint: str, year_hint: str, *, opener=None) -> str | None:
    """Resolve official theatrical poster or media cover from Apple's public iTunes Search API (BR + US)."""
    entity_map = {
        "filme": "movie",
        "série": "tvSeason",
        "livro": "ebook",
        "música": "album",
        "app": "software",
    }
    entity = entity_map.get(hint)
    if not entity:
        return None
    for country in ("BR", "US"):
        params = urllib.parse.urlencode({
            "term": clean,
            "country": country,
            "entity": entity,
            "limit": 5,
        })
        try:
            data = _fetch_json(f"https://itunes.apple.com/search?{params}", opener=opener, timeout=1.5)
        except Exception:
            continue
        for row in data.get("results") or ():
            if not isinstance(row, dict):
                continue
            track_name = str(row.get("trackName") or row.get("collectionName") or "")
            if not track_name or not _titles_match(clean, track_name):
                continue
            rel_date = str(row.get("releaseDate") or "")[:4]
            if year_hint and rel_date and rel_date.isdigit() and year_hint.isdigit():
                if abs(int(rel_date) - int(year_hint)) > 2:
                    continue
            art = str(row.get("artworkUrl100") or "")
            if art.startswith("https://") and ".mzstatic.com/" in art:
                return re.sub(r"/\d+x\d+bb\.", "/300x450bb.", art)
    return None


@lru_cache(maxsize=256)
def _cached_itunes_artwork(clean: str, hint: str, year_hint: str) -> str | None:
    return _itunes_lookup(clean, hint, year_hint, opener=None)


def _resolve_itunes_artwork(clean: str, hint: str, year_hint: str, *, opener=None) -> str | None:
    if opener is None:
        return _cached_itunes_artwork(clean, hint, year_hint)
    return _itunes_lookup(clean, hint, year_hint, opener=opener)


def _openlibrary_lookup(clean: str, *, opener=None) -> str | None:
    params = urllib.parse.urlencode({"title": clean, "limit": 3, "fields": "title,cover_i"})
    try:
        data = _fetch_json(f"https://openlibrary.org/search.json?{params}", opener=opener, timeout=1.5)
    except Exception:
        return None
    for doc in data.get("docs") or ():
        if isinstance(doc, dict) and doc.get("cover_i") and _titles_match(clean, str(doc.get("title") or "")):
            return f"https://covers.openlibrary.org/b/id/{int(doc['cover_i'])}-M.jpg"
    return None


@lru_cache(maxsize=128)
def _cached_openlibrary_cover(clean: str) -> str | None:
    return _openlibrary_lookup(clean, opener=None)


def _resolve_openlibrary_cover(clean: str, *, opener=None) -> str | None:
    if opener is None:
        return _cached_openlibrary_cover(clean)
    return _openlibrary_lookup(clean, opener=opener)


@lru_cache(maxsize=128)
def _discover_canonical_en_wiki_via_searxng(clean: str, hint: str, year_hint: str) -> str | None:
    """Use local loopback SearXNG (127.0.0.1:8888), if running, to bridge localized PT-BR titles to en.wikipedia.org."""
    searx_url = os.environ.get("ATLAS_SEARXNG_URL", "http://127.0.0.1:8888").rstrip("/")
    if not searx_url.startswith(("http://127.0.0.1", "http://localhost")):
        return None
    media_kw = {"filme": "filme film", "série": "série TV series", "livro": "livro book", "jogo": "game"}.get(hint, "")
    q = f'"{clean}" {year_hint} {media_kw} wikipedia'.strip()
    params = urllib.parse.urlencode({"q": q, "format": "json"})
    try:
        data = _fetch_json(f"{searx_url}/search?{params}", opener=None, timeout=1.1)
    except Exception:
        return None
    wiki_titles: list[tuple[str, str]] = []
    for res in (data.get("results") or ())[:6]:
        if not isinstance(res, dict):
            continue
        u = str(res.get("url") or "")
        m = re.match(r"^https://(pt|en)\.wikipedia\.org/wiki/([^?#]+)", u)
        if m:
            lang = m.group(1)
            page_title = urllib.parse.unquote(m.group(2)).replace("_", " ").strip()
            if page_title and ":" not in page_title:
                wiki_titles.append((lang, page_title))
    for lang, page_title in wiki_titles:
        try:
            _, pages = _query_batch(lang, [page_title], opener=None)
            for page in pages.values():
                sc = _score_page(
                    page,
                    hint=hint,
                    strict_media=hint in ("filme", "série"),
                    years=[year_hint] if year_hint else [],
                    context_fold="",
                )
                src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                if sc > 0 and src:
                    return src
        except Exception:
            continue
    return None


def resolve_wikipedia_thumbnail(
    title: str,
    hint: str = "",
    *,
    opener=None,
    context_text: str = "",
    alt_titles: list[str] | None = None,
    strict_media: bool = False,
) -> str | None:
    """Resolve an official HTTPS media thumbnail URL for *title* (or ``None`` when uncertain)."""
    clean = _clean_title(title)
    if len(clean) < 2 or len(clean) > 120:
        return None
    if opener is None and not context_text and not alt_titles:
        return _cached_resolve(clean, hint, strict_media)
    return _uncached_resolve(
        clean,
        hint,
        opener=opener,
        context_text=context_text,
        alt_titles=tuple(alt_titles or ()),
        strict_media=strict_media,
    )


@lru_cache(maxsize=256)
def _cached_resolve(clean: str, hint: str, strict_media: bool = False) -> str | None:
    return _uncached_resolve(clean, hint, opener=None, strict_media=strict_media)


def _uncached_resolve(
    clean: str,
    hint: str,
    *,
    opener=None,
    context_text: str = "",
    alt_titles: tuple[str, ...] = (),
    strict_media: bool = False,
) -> str | None:
    en_hint = {"filme": "film", "série": "TV series", "livro": "book", "jogo": "video game"}.get(hint, hint)
    years = _YEAR_RE.findall(f"{clean} {context_text}")
    context_fold = _fold(context_text)
    names = list(dict.fromkeys([clean, *alt_titles]))

    for lang, lang_hint in (("pt", hint), ("en", en_hint)):
        candidates = _candidates_for(names, lang, hint, years, strict_media)
        try:
            alias_map, pages_by_title = _query_batch(lang, candidates, opener=opener)
            ranked: list[tuple[int, int, str]] = []
            pool_pages: list[tuple[int, dict]] = []
            for idx, cand in enumerate(candidates):
                target = alias_map.get(cand, cand)
                if target in pages_by_title:
                    pool_pages.append((idx, pages_by_title[target]))
            if not pool_pages and opener is not None:
                pool_pages = [(idx, p) for idx, p in enumerate(pages_by_title.values())]
            for idx, page in pool_pages:
                sc = _score_page(page, hint=hint, strict_media=strict_media, years=years, context_fold=context_fold)
                src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                if sc > 0 and src:
                    ranked.append((sc, -idx, src))
            if ranked:
                ranked.sort(reverse=True)
                return ranked[0][2]
        except Exception:
            pass

        search_queries = [f"{name} {lang_hint}".strip() for name in names[:2]]
        if lang == "en" and strict_media and context_text:
            search_queries.extend(_extract_context_queries(clean, context_text, years, en_hint))

        for sq_idx, search_q in enumerate(dict.fromkeys(q for q in search_queries if q)):
            is_context_bridge = sq_idx >= len(names[:2])
            params_search = urllib.parse.urlencode({
                "action": "query",
                "generator": "search",
                "gsrsearch": search_q,
                "gsrlimit": 4,
                "prop": "pageimages|description",
                "piprop": "thumbnail",
                "pilicense": "any",
                "pithumbsize": 240,
                "format": "json",
            })
            try:
                data2 = _fetch_json(f"https://{lang}.wikipedia.org/w/api.php?{params_search}", opener=opener)
                pages2 = sorted(
                    (data2.get("query", {}).get("pages") or {}).values(),
                    key=lambda p: p.get("index", 99),
                )
                best: tuple[int, str] | None = None
                for page in pages2:
                    p_title = str(page.get("title") or "")
                    sc = _score_page(page, hint=hint, strict_media=strict_media, years=years, context_fold=context_fold)
                    src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                    if not src or sc <= 0:
                        continue
                    if not is_context_bridge and not any(_titles_match(n, p_title) for n in names):
                        continue
                    if is_context_bridge and sc < 24:
                        continue
                    if best is None or sc > best[0]:
                        best = (sc, src)
                if best:
                    return best[1]
            except Exception:
                continue

    # Stage 3 & 4 fallbacks (iTunes BR/US artwork, OpenLibrary covers, and live loopback SearXNG Wiki bridge).
    yr = years[0] if years else ""
    if hint in ("filme", "série", "livro", "música", "app"):
        for cand_name in names[:2]:
            art = _resolve_itunes_artwork(cand_name, hint, yr, opener=opener)
            if art:
                return art
    if hint == "livro":
        for cand_name in names[:2]:
            cov = _resolve_openlibrary_cover(cand_name, opener=opener)
            if cov:
                return cov
    if opener is None and hint in ("filme", "série", "livro", "jogo"):
        bridged = _discover_canonical_en_wiki_via_searxng(clean, hint, yr or "2026")
        if bridged:
            return bridged
    return None


def _resolve_batch_production(entries: list[dict]) -> None:
    """Resolve up to 16 entries with batched PT/EN queries first (zero 429s), then parallel multi-source fallbacks."""
    for lang in ("pt", "en"):
        unresolved = [e for e in entries if not e.get("resolved_url")]
        if not unresolved:
            break
        batch_titles: list[str] = []
        per_entry_cands: list[tuple[dict, list[str]]] = []
        for entry in unresolved:
            cands = _candidates_for(entry["names"], lang, entry["hint"], entry["years"], entry["strict_media"])
            per_entry_cands.append((entry, cands))
            for c in cands:
                if c not in batch_titles:
                    batch_titles.append(c)
        for start in range(0, len(batch_titles), 48):
            chunk = batch_titles[start : start + 48]
            try:
                alias_map, pages_by_title = _query_batch(lang, chunk, opener=None)
            except Exception:
                continue
            for entry, cands in per_entry_cands:
                if entry.get("resolved_url"):
                    continue
                best: tuple[int, int, str] | None = None
                for idx, cand in enumerate(cands):
                    if cand not in alias_map:
                        continue
                    page = pages_by_title.get(alias_map[cand])
                    if not page:
                        continue
                    sc = _score_page(
                        page,
                        hint=entry["hint"],
                        strict_media=entry["strict_media"],
                        years=entry["years"],
                        context_fold=entry["context_fold"],
                    )
                    src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                    if sc > 0 and src:
                        cand_rank = (sc, -idx, src)
                        if best is None or cand_rank > best:
                            best = cand_rank
                if best:
                    entry["resolved_url"] = best[2]

    still_missing = [e for e in entries if not e.get("resolved_url")]
    if still_missing:
        futs = [
            (
                e,
                _submit(
                    _uncached_resolve,
                    e["clean"],
                    e["hint"],
                    opener=None,
                    context_text=e["context_text"],
                    alt_titles=tuple(e["alt_titles"]),
                    strict_media=e["strict_media"],
                ),
            )
            for e in still_missing
        ]
        end = min(monotonic() + 1.5, _UNTIL.get() or float("inf"))
        try:
            for e, fut in futs:
                try:
                    url = fut.result(timeout=max(0, end - monotonic()))
                    if url:
                        e["resolved_url"] = url
                except Exception:
                    continue
        finally:
            for _, future in futs:
                future.cancel()


def enrich_canvas_thumbnails(data, *, force=False, enabled=True, opener=None, inline_data_uri=True):
    token = _UNTIL.set(monotonic() + _POSTER_SECONDS)
    try:
        return _enrich(data, force=force, enabled=enabled, opener=opener, inline_data_uri=inline_data_uri)
    finally:
        _UNTIL.reset(token)


def _enrich(
    data: dict,
    *,
    force: bool = False,
    enabled: bool = True,
    opener=None,
    inline_data_uri: bool = True,
) -> dict:
    """Populate and server-inline ``image_url`` fields on ``collection`` items and ``entity`` blocks."""
    if not isinstance(data, dict) or not enabled:
        return data
    if not force:
        if os.environ.get("ATLAS_AUTO_THUMBNAILS", "1").strip() in ("0", "false", "off"):
            return data
        if "PYTEST_CURRENT_TEST" in os.environ:
            return data
    blocks = data.get("blocks")
    if not isinstance(blocks, list):
        return data

    canvas_title = str(data.get("title") or "")
    canvas_desc = str(data.get("description") or "")
    sibling_cues = " ".join(
        str(b.get("title") or "") + " " + " ".join(str(c) for c in (b.get("columns") or ()) if isinstance(c, str))
        for b in blocks
        if isinstance(b, dict)
    )
    canvas_hint_seed = f"{canvas_title} {canvas_desc} {sibling_cues}".strip()
    entries: list[dict] = []

    for block in blocks:
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        b_title = str(block.get("title") or "")
        if kind == "collection" and isinstance(block.get("items"), list):
            for item in block["items"]:
                if not isinstance(item, dict) or not isinstance(item.get("title"), str):
                    continue
                existing_img = item.get("image_url")
                if isinstance(existing_img, str) and existing_img.startswith("data:image/"):
                    continue
                pre_trusted = _safe_trusted_media_image(existing_img) if existing_img else None
                if existing_img and not pre_trusted:
                    # Keep explicit non-trusted HTTPS URLs untouched so UI click-consent applies.
                    continue
                raw_title = item["title"]
                clean = _clean_title(raw_title)
                if len(clean) < 2:
                    continue
                meta = item.get("metadata") if isinstance(item.get("metadata"), dict) else {}
                meta_text = " ".join(f"{k} {v}" for k, v in meta.items())
                desc_text = " ".join(
                    str(item.get(k) or "") for k in ("description", "highlight", "badge")
                ).strip()
                hint = _infer_hint(canvas_hint_seed, b_title, f"{meta_text} {desc_text}")
                alts = _extract_alt_titles(raw_title, meta, desc_text)
                entries.append({
                    "target": item,
                    "clean": clean,
                    "alt_titles": alts,
                    "names": list(dict.fromkeys([clean, *alts])),
                    "hint": hint,
                    "strict_media": hint in ("filme", "série"),
                    "context_text": f"{desc_text} {meta_text} {canvas_title} {canvas_desc}",
                    "context_fold": _fold(f"{desc_text} {meta_text}"),
                    "years": _YEAR_RE.findall(f"{raw_title} {desc_text} {meta_text} {canvas_title}"),
                    "pre_trusted_url": pre_trusted,
                    "resolved_url": pre_trusted,
                })
        elif kind == "entity":
            existing_img = block.get("image_url")
            if isinstance(existing_img, str) and existing_img.startswith("data:image/"):
                continue
            pre_trusted = _safe_trusted_media_image(existing_img) if existing_img else None
            if existing_img and not pre_trusted:
                continue
            name = block.get("name") or block.get("title")
            if isinstance(name, str) and len(_clean_title(name)) >= 2:
                clean = _clean_title(name)
                cat = str(block.get("category") or "")
                summ = str(block.get("summary") or "")
                hint = _infer_hint(canvas_title, b_title, cat)
                entries.append({
                    "target": block,
                    "clean": clean,
                    "alt_titles": [],
                    "names": [clean],
                    "hint": hint,
                    "strict_media": False,
                    "context_text": f"{cat} {summ}",
                    "context_fold": _fold(f"{cat} {summ}"),
                    "years": _YEAR_RE.findall(f"{name} {summ}"),
                    "pre_trusted_url": pre_trusted,
                    "resolved_url": pre_trusted,
                })

    if not entries:
        return data

    entries = entries[:16]
    need_lookup = [e for e in entries if not e.get("resolved_url")]
    if need_lookup:
        if opener is None:
            _resolve_batch_production(need_lookup)
        else:
            for e in need_lookup:
                e["resolved_url"] = resolve_wikipedia_thumbnail(
                    e["clean"],
                    e["hint"],
                    opener=opener,
                    context_text=e["context_text"],
                    alt_titles=e["alt_titles"],
                    strict_media=e["strict_media"],
                )

    resolved_entries = [e for e in entries if e.get("resolved_url")]
    if not resolved_entries:
        return data

    if inline_data_uri and os.environ.get("ATLAS_INLINE_THUMBNAILS", "1").strip() not in ("0", "false", "off"):

        def _fetch_or_heal(entry: dict) -> tuple[str | None, str | None]:
            url = entry["resolved_url"]
            uri = _cached_inline_download(url) if opener is None else _download_as_data_uri(url, opener=opener)
            if uri:
                return uri, url
            # Self-heal dead/hallucinated LLM trusted URLs by resolving the real official poster!
            if entry.get("pre_trusted_url"):
                fresh = _uncached_resolve(
                    entry["clean"],
                    entry["hint"],
                    opener=opener,
                    context_text=entry["context_text"],
                    alt_titles=tuple(entry["alt_titles"]),
                    strict_media=entry["strict_media"],
                )
                if fresh:
                    uri2 = _cached_inline_download(fresh) if opener is None else _download_as_data_uri(fresh, opener=opener)
                    return uri2, fresh
                return None, None
            return None, url

        # Do not let a detached task touch a canvas which may already be saved.
        downloads = {}
        dl_futs = []
        for entry in resolved_entries:
            url = entry["resolved_url"]
            # Trusted links may have different alternative titles for recovery.
            key = (url, entry["clean"] if entry.get("pre_trusted_url") else "")
            if key not in downloads:
                downloads[key] = _submit(_fetch_or_heal, {k: v for k, v in entry.items() if k != "target"})
            dl_futs.append((entry, downloads[key]))
        end = min(monotonic() + 2.4, _UNTIL.get() or float("inf"))
        used_bytes = 0
        try:
            for e, fut in dl_futs:
                data_uri, final_url = None, e.get("resolved_url")
                try:
                    data_uri, final_url = fut.result(timeout=max(0, end - monotonic()))
                except Exception:
                    data_uri = None
                if data_uri and used_bytes + len(data_uri) <= _MAX_CANVAS_INLINE_BYTES:
                    e["target"]["image_url"] = data_uri
                    used_bytes += len(data_uri)
                elif final_url:
                    e["target"]["image_url"] = final_url
                elif e.get("pre_trusted_url"):
                    e["target"].pop("image_url", None)
        finally:
            for future in downloads.values():
                future.cancel()
    else:
        for e in resolved_entries:
            e["target"]["image_url"] = e["resolved_url"]

    return data
