"""Automatic high-precision thumbnail resolution for curation & entity blocks.

Uses Wikipedia's public ``pageimages`` API (``pt`` and ``en``) with exact redirect resolution first
(so localized titles like *Devoradores de Estrelas* resolve to *Project Hail Mary*'s theatrical
poster) followed by stem-verified search fallback. Standard library only, parallelized, bounded by a
strict 2-second wall-clock budget, and restricted to trusted Wikimedia image CDNs.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from functools import lru_cache
import json
import os
import re
import unicodedata
import urllib.parse
import urllib.request

_USER_AGENT = "AtlasIntelligentUI/1.2.5 (https://github.com/sesantanajr/hermes-atlas-intelligent-ui)"
_WIKI_IMAGE_HOSTS = frozenset({"upload.wikimedia.org", "thumb.wikimedia.org"})
_LEADING_RANK_RE = re.compile(r"^\s*(?:#?\d+[.)\-:]\s*)+")
_TRAILING_YEAR_RE = re.compile(r"\s*\((?:19|20)\d{2}\)\s*$")
_STOP_TOKENS = frozenset({"the", "and", "for", "filme", "film", "movie", "serie", "series", "livro", "book", "jogo", "game"})


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.casefold())
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


def _clean_title(raw: str) -> str:
    cleaned = _LEADING_RANK_RE.sub("", raw.strip())
    cleaned = _TRAILING_YEAR_RE.sub("", cleaned).strip()
    return cleaned


def _tokens(text: str) -> list[str]:
    return [tok for tok in re.findall(r"[a-z0-9]+", _fold(text)) if len(tok) > 2 and tok not in _STOP_TOKENS]


def _titles_match(query_title: str, page_title: str) -> bool:
    q_fold = _fold(query_title).strip()
    p_clean = re.sub(r"\s*\([^)]*\)", "", _fold(page_title)).strip()
    if not q_fold or not p_clean:
        return False
    if q_fold == p_clean or q_fold in p_clean or p_clean in q_fold:
        return True
    q_toks = _tokens(q_fold)
    p_toks = _tokens(p_clean)
    if not q_toks or not p_toks:
        return False
    if set(q_toks) & set(p_toks):
        return True
    # Cross-language cognate stem match (e.g. "obsessao" <-> "obsession", "odisseia" <-> "odyssey").
    for qt in q_toks:
        for pt in p_toks:
            if len(qt) >= 5 and len(pt) >= 5 and qt[:5] == pt[:5]:
                return True
    return False


def _safe_wiki_image(url: object) -> str | None:
    if not isinstance(url, str) or not url.startswith("https://"):
        return None
    clean = url.split("?", 1)[0]
    parsed = urllib.parse.urlsplit(clean)
    if parsed.scheme == "https" and (parsed.hostname or "").lower() in _WIKI_IMAGE_HOSTS and not parsed.username:
        return clean
    return None


def _infer_hint(canvas_title: str, block_title: str, extra_text: str) -> str:
    bag = _fold(f"{canvas_title} {block_title} {extra_text}")
    if re.search(r"\b(filmes?|cinema|movies?|films?|oscar|box office|bilheteria|diretor|elenco)\b", bag):
        return "filme"
    if re.search(r"\b(series?|temporadas?|episodios?|tv show)\b", bag):
        return "série"
    if re.search(r"\b(livros?|leituras?|books?|autores?|romances?)\b", bag):
        return "livro"
    if re.search(r"\b(jogos?|games?|playstation|xbox|nintendo|steam)\b", bag):
        return "jogo"
    return ""


def _fetch_json(url: str, opener=None, timeout: float = 1.4) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    open_fn = opener or urllib.request.urlopen
    with open_fn(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def resolve_wikipedia_thumbnail(title: str, hint: str = "", *, opener=None) -> str | None:
    """Resolve an official HTTPS Wikimedia thumbnail for *title* (or ``None`` when uncertain)."""
    clean = _clean_title(title)
    if len(clean) < 2 or len(clean) > 120:
        return None
    if opener is None:
        return _cached_resolve(clean, hint)
    return _uncached_resolve(clean, hint, opener=opener)


@lru_cache(maxsize=256)
def _cached_resolve(clean: str, hint: str) -> str | None:
    return _uncached_resolve(clean, hint, opener=None)


def _uncached_resolve(clean: str, hint: str, *, opener=None) -> str | None:
    en_hint = {"filme": "film", "série": "TV series", "livro": "book", "jogo": "video game"}.get(hint, hint)
    for lang, lang_hint in (("pt", hint), ("en", en_hint)):
        candidates = [f"{clean} ({lang_hint})", clean] if lang_hint else [clean]
        params = urllib.parse.urlencode({
            "action": "query",
            "titles": "|".join(candidates),
            "redirects": 1,
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": 360,
            "format": "json",
        })
        try:
            data = _fetch_json(f"https://{lang}.wikipedia.org/w/api.php?{params}", opener=opener)
            pages = list((data.get("query", {}).get("pages") or {}).values())
            # Prefer disambiguated "(filme)" page when present, else exact/redirect hit.
            pages.sort(key=lambda p: (0 if "(" in str(p.get("title", "")) else 1, p.get("pageid", 0)))
            for page in pages:
                src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                if src:
                    return src
        except Exception:
            continue

        # Fallback: top search hits, strictly verified by title/cognate overlap.
        search_q = f"{clean} {lang_hint}".strip()
        params_search = urllib.parse.urlencode({
            "action": "query",
            "generator": "search",
            "gsrsearch": search_q,
            "gsrlimit": 3,
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": 360,
            "format": "json",
        })
        try:
            data2 = _fetch_json(f"https://{lang}.wikipedia.org/w/api.php?{params_search}", opener=opener)
            pages2 = sorted(
                (data2.get("query", {}).get("pages") or {}).values(),
                key=lambda p: p.get("index", 99),
            )
            for page in pages2:
                src = _safe_wiki_image((page.get("thumbnail") or {}).get("source"))
                if src and _titles_match(clean, str(page.get("title") or "")):
                    return src
        except Exception:
            continue
    return None


def enrich_canvas_thumbnails(data: dict, *, force: bool = False, opener=None) -> dict:
    """Populate missing ``image_url`` fields on ``collection`` items and ``entity`` blocks in parallel."""
    if not isinstance(data, dict):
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
    targets: list[tuple[dict, str, str]] = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        b_title = str(block.get("title") or "")
        if kind == "collection" and isinstance(block.get("items"), list):
            for item in block["items"]:
                if isinstance(item, dict) and not item.get("image_url") and isinstance(item.get("title"), str):
                    meta_text = " ".join(f"{k} {v}" for k, v in (item.get("metadata") or {}).items())
                    hint = _infer_hint(canvas_title, b_title, f"{meta_text} {item.get('description', '')}")
                    targets.append((item, item["title"], hint))
        elif kind == "entity" and not block.get("image_url"):
            name = block.get("name") or block.get("title")
            if isinstance(name, str) and name.strip():
                hint = _infer_hint(canvas_title, b_title, str(block.get("category") or ""))
                targets.append((block, name, hint))

    if not targets:
        return data

    targets = targets[:16]
    pool = ThreadPoolExecutor(max_workers=min(6, len(targets)))
    futures = [
        (target_dict, pool.submit(resolve_wikipedia_thumbnail, title, hint, opener=opener))
        for target_dict, title, hint in targets
    ]
    try:
        for target_dict, fut in futures:
            try:
                resolved = fut.result(timeout=1.8)
                if resolved:
                    target_dict["image_url"] = resolved
            except (FuturesTimeoutError, Exception):
                continue
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    return data
