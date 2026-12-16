"""Validation and editing of canvases on behalf of the agent.

Kept apart from the tool handlers so the same rules serve the API and the tests. The schema
models are imported here, on first use, never when the plugin registers.
"""
import copy
import math
import re
import unicodedata
import uuid

from .. import CANVAS_SCHEMA_VERSION


class CanvasError(ValueError):
    """A problem the model can fix; the message is written for it."""


def new_id():
    return "canvas-" + uuid.uuid4().hex


def _path(loc):
    """``('blocks', 2, 'table', 'rows', 0)`` → ``blocks[2].table.rows[0]``."""
    out = ""
    for part in loc:
        out += f"[{part}]" if isinstance(part, int) else ("." if out else "") + str(part)
    return out or "canvas"


def _valid_fields_hint(loc):
    if len(loc) >= 3 and loc[0] == "blocks" and isinstance(loc[2], str):
        try:
            from .. import catalog
            props = catalog.detail(loc[2])["schema"].get("properties") or {}
            names = [k for k in props if k != "type"]
            if names:
                return f" Valid fields for '{loc[2]}': {', '.join(names)}."
        except Exception:
            return ""
    return ""


def _block_shape_hint(kind):
    try:
        from .. import catalog
        return f"Shape '{kind}': {catalog.compact_shape(kind)}"
    except Exception:
        return ""


def explain(error, limit=8):
    """Turn a pydantic ``ValidationError`` into short, actionable lines with inline block shapes."""
    lines = []
    failing_types = []
    problems = error.errors()
    for problem in problems[:limit]:
        loc = problem.get("loc", ())
        where = _path(loc)
        kind = problem.get("type", "")
        if len(loc) >= 3 and loc[0] == "blocks" and isinstance(loc[2], str) and loc[2] not in failing_types:
            failing_types.append(loc[2])
        if kind == "union_tag_invalid":
            tag = (problem.get("ctx") or {}).get("tag", "?")
            lines.append(f"{where}: unknown block type '{tag}'. Call atlas_components to list the types.")
        elif kind == "union_tag_not_found":
            lines.append(f"{where}: every block needs a 'type'.")
        elif kind == "extra_forbidden":
            hint = _valid_fields_hint(loc)
            lines.append(f"{where}: this field does not exist for the block type." + (hint or " Check atlas_components(type)."))
        elif kind == "missing":
            lines.append(f"{where}: required field is missing.")
        else:
            message = str(problem.get("msg", "invalid value")).removeprefix("Value error, ")
            lines.append(f"{where}: {message}")
    if len(problems) > limit:
        lines.append(f"... and {len(problems) - limit} more.")
    for block_type in failing_types[:3]:
        shape_hint = _block_shape_hint(block_type)
        if shape_hint:
            lines.append(shape_hint)
    return lines


_VALID_ID = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
_VALID_ILLUSTRATIONS = {
    "", "coast", "orbit", "rain", "dining", "cinema", "horror", "scifi", "music",
    "book", "tech", "cloud", "security", "finance", "shopping", "travel", "health",
}
_ILLUSTRATION_ALIASES = {
    "movie": "cinema", "movies": "cinema", "film": "cinema", "filme": "cinema", "filmes": "cinema", "drama": "cinema",
    "terror": "horror", "thriller": "horror", "suspense": "horror", "dark": "horror", "mystery": "horror",
    "sci-fi": "scifi", "space": "scifi", "futuro": "scifi", "cosmos": "orbit",
    "song": "music", "audio": "music", "podcast": "music", "musica": "music",
    "livro": "book", "books": "book", "reading": "book", "paper": "book",
    "code": "tech", "software": "tech", "ai": "tech", "ia": "tech", "dev": "tech",
    "azure": "cloud", "aws": "cloud", "gcp": "cloud", "m365": "cloud", "server": "cloud", "infra": "cloud",
    "cyber": "security", "intune": "security", "defender": "security", "seguranca": "security",
    "finops": "finance", "budget": "finance", "money": "finance", "orcamento": "finance",
    "product": "shopping", "store": "shopping", "loja": "shopping", "produto": "shopping",
    "trip": "travel", "viagem": "travel", "hotel": "travel", "city": "travel",
    "medical": "health", "fitness": "health", "saude": "health",
    "food": "dining", "restaurant": "dining", "restaurante": "dining", "cafe": "dining",
    "beach": "coast", "sea": "coast", "nature": "coast", "praia": "coast",
    "weather": "rain", "storm": "rain", "clima": "rain",
}
_LIST_FIELD_ALIASES = {
    "facts": ("entries", ("items",)),
    "glossary": ("entries", ("items",)),
    "bibliography": ("entries", ("items", "sources")),
    "steps_list": ("steps", ("items",)),
    "columns": ("columns", ("items",)),
    "carousel": ("slides", ("items",)),
    "article": ("sections", ("items",)),
    "chart": ("points", ("items", "data")),
    "sparkline": ("points", ("items", "data")),
    "scatter": ("points", ("items", "data")),
    "bubble": ("points", ("items", "data")),
    "histogram": ("samples", ("values", "data", "items")),
    "series": ("datasets", ("series",)),
    "heatmap": ("values", ("matrix", "data")),
    "radar": ("axes", ("items", "points", "data")),
    "donut": ("items", ("points", "data")),
    "pie": ("items", ("points", "data")),
    "treemap": ("items", ("points", "data")),
    "funnel": ("items", ("points", "data")),
    "ranking": ("items", ("points", "data")),
    "waterfall": ("items", ("points", "data")),
    "badges": ("items", ("badges",)),
    "comparison": ("options", ("items",)),
    "places": ("places", ("items",)),
    "map": ("pins", ("items", "locations")),
    "route": ("items", ("stops",)),
    "calendar": ("events", ("items",)),
    "gantt": ("tasks", ("items",)),
    "tree": ("nodes", ("items",)),
    "kanban": ("tasks", ("items", "cards")),
    "flashcards": ("items", ("cards",)),
    "quiz": ("options", ("items", "choices")),
    "poll": ("options", ("items", "choices")),
    "single_choice": ("options", ("items", "choices")),
    "multi_choice": ("options", ("items", "choices")),
    "segmented": ("options", ("items", "choices")),
    "gallery": ("photos", ("images", "items")),
    "product": ("variants", ("items", "options")),
    "entity": ("attributes", ("items", "facts")),
}
_SUBITEM_ID_LISTS = {
    "series": "datasets",
    "collection": "items",
    "tabs": "items",
    "accordion": "items",
    "timeline": "items",
    "cards": "items",
    "columns": "columns",
    "carousel": "slides",
    "steps_list": "steps",
    "article": "sections",
    "flashcards": "items",
    "quiz": "options",
    "map": "pins",
    "places": "places",
    "route": "items",
    "calendar": "events",
    "gantt": "tasks",
    "kanban": "tasks",
    "product": "variants",
    "budget_planner": "items",
    "single_choice": "options",
    "multi_choice": "options",
    "segmented": "options",
    "poll": "options",
}


def _slug_id(raw, fallback, seen):
    """Turn missing or space/accent-bearing human labels into valid unique Identifiers without hiding path traversal."""
    if isinstance(raw, str) and _VALID_ID.match(raw):
        base = raw
    elif raw is None or raw == "":
        base = fallback
    elif isinstance(raw, str) and "/" not in raw and ".." not in raw:
        folded = unicodedata.normalize("NFKD", raw).encode("ascii", "ignore").decode()
        base = re.sub(r"[^A-Za-z0-9_-]+", "-", folded).strip("-_")[:56] or fallback
    else:
        return raw
    candidate = base
    n = 2
    while candidate in seen:
        suffix = f"-{n}"
        candidate = f"{base[:64 - len(suffix)]}{suffix}"
        n += 1
    seen.add(candidate)
    return candidate


def _alias(mapping, target, *sources):
    if target not in mapping:
        for src in sources:
            if src in mapping:
                mapping[target] = mapping.pop(src)
                return


def _normalize_illustration(raw):
    if not isinstance(raw, str):
        return raw
    cleaned = unicodedata.normalize("NFKD", raw.strip().casefold()).encode("ascii", "ignore").decode()
    if cleaned in _VALID_ILLUSTRATIONS:
        return cleaned
    return _ILLUSTRATION_ALIASES.get(cleaned, raw)


def _number(value):
    """Normalize finite measurements without interpreting commas, units, booleans or missing data."""
    if not isinstance(value, str):
        return value
    text = value.strip().removesuffix("%").strip()
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text):
        return value
    parsed = float(text)
    return parsed if math.isfinite(parsed) else value


def _table_rows(block):
    """Preserve column order. Reject unmatched keys rather than silently dropping a cell."""
    _alias(block, "columns", "headers")
    cols, rows = block.get("columns"), block.get("rows")
    if not isinstance(rows, list) or not rows:
        return
    if cols is None and all(isinstance(row, dict) for row in rows) and "columns" not in block:
        cols = list(dict.fromkeys(key for row in rows for key in row))
        block["columns"] = cols
    if not isinstance(cols, list) or not all(isinstance(c, str) for c in cols):
        return
    keys = set(cols)
    for pos, row in enumerate(rows):
        if isinstance(row, dict):
            if not keys.issuperset(row):
                raise CanvasError(f"Table row {pos + 1} has keys outside columns. Include each key in columns.")
            rows[pos] = [row.get(col, "") for col in cols]


def normalize_canvas_input(data):
    """Normalize unambiguous LLM field-name aliases and lift block-level chrome hints into ``state``.

    Arbitrary or executable keys (``onclick``, ``script``, ``html``, unknown fields) are untouched so
    Pydantic's ``Strict`` (``extra='forbid'``) continues rejecting them.
    """
    if not isinstance(data, dict):
        return data
    out = copy.deepcopy(data)
    _alias(out, "title", "heading")
    _alias(out, "description", "subtitle")
    blocks = out.get("blocks")
    if not isinstance(blocks, list):
        return out
    state_raw = out.get("state")
    if "state" in out and not isinstance(state_raw, dict):
        raise CanvasError("Canvas state must be an object keyed by block id.")
    state = state_raw if isinstance(state_raw, dict) else {}
    seen_block_ids = set()

    for idx, block in enumerate(blocks, 1):
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        if not isinstance(kind, str):
            raise CanvasError(f"Block {idx} needs a string type. Use atlas_components(format='index') for names.")
        old_id = block.get("id")
        bid = _slug_id(old_id, f"b{idx}", seen_block_ids)
        if not isinstance(bid, str):
            raise CanvasError(f"Block {idx} needs a string id.")
        block["id"] = bid
        if isinstance(old_id, str) and old_id != bid and old_id in state and bid not in state:
            state[bid] = state.pop(old_id)
        if bid in state and not isinstance(state[bid], dict):
            raise CanvasError(f"State of block {idx} must be an object.")

        _alias(block, "title", "heading", "label")
        if kind == "entity" and "title" not in block and isinstance(block.get("name"), str):
            block["title"] = block["name"]

        # Lift block-level layout/note chrome hints into canvas.state[bid].
        if block.get("width") in ("auto", "half", "full"):
            w = block.pop("width")
            if w in ("half", "full") and isinstance(bid, str):
                state.setdefault(bid, {})["width"] = w
        if isinstance(block.get("collapsed"), bool):
            col = block.pop("collapsed")
            if col and isinstance(bid, str):
                state.setdefault(bid, {})["collapsed"] = True
        if isinstance(block.get("note"), str):
            note = block.pop("note").strip()
            if note and isinstance(bid, str):
                state.setdefault(bid, {})["note"] = note

        if kind in ("callout", "markdown", "document"):
            _alias(block, "body", "text", "content")
        elif kind == "text":
            _alias(block, "text", "body", "content")
        elif kind == "code":
            _alias(block, "code", "body", "text", "content")
        elif kind == "quote":
            _alias(block, "quote", "text", "body")
            _alias(block, "attribution", "author")
        elif kind == "gauge":
            _alias(block, "value", "current")
            for num_k in ("value", "min", "max"):
                if num_k in block:
                    block[num_k] = _number(block[num_k])
        elif kind == "progress":
            _alias(block, "completed", "value", "current")
            _alias(block, "total", "max")
            for num_k in ("completed", "total"):
                if num_k in block:
                    block[num_k] = _number(block[num_k])

        if kind in _LIST_FIELD_ALIASES:
            target_field, aliases = _LIST_FIELD_ALIASES[kind]
            _alias(block, target_field, *aliases)

        if kind in ("donut", "pie", "treemap", "funnel", "ranking", "waterfall", "chart", "sparkline", "scatter", "bubble"):
            points = block.get(_LIST_FIELD_ALIASES[kind][0])
            if isinstance(points, list):
                for pt in points:
                    if isinstance(pt, dict):
                        _alias(pt, "label", "name", "title")
                        for field in ("x", "y", "size") if kind in ("scatter", "bubble") else ("value",):
                            if field in pt:
                                pt[field] = _number(pt[field])
            if "start" in block:
                block["start"] = _number(block["start"])
        elif kind == "histogram" and isinstance(block.get("samples"), list):
            block["samples"] = [_number(v) for v in block["samples"]]
        elif kind == "heatmap" and isinstance(block.get("values"), list):
            block["values"] = [[_number(v) for v in row] if isinstance(row, list) else row for row in block["values"]]
        elif kind == "series" and isinstance(block.get("datasets"), list):
            for ds in block["datasets"]:
                if isinstance(ds, dict):
                    _alias(ds, "label", "name", "title")
                    _alias(ds, "values", "data")
                    if isinstance(ds.get("values"), list):
                        ds["values"] = [_number(v) for v in ds["values"]]

        if kind == "badges" and isinstance(block.get("items"), list):
            block["items"] = [{"label": item} if isinstance(item, str) else item for item in block["items"]]
        elif kind == "facts" and isinstance(block.get("entries"), list):
            for entry in block["entries"]:
                if isinstance(entry, dict):
                    _alias(entry, "label", "key", "name")
        elif kind == "glossary" and isinstance(block.get("entries"), list):
            for entry in block["entries"]:
                if isinstance(entry, dict):
                    _alias(entry, "term", "label", "word")
                    _alias(entry, "definition", "value", "description", "meaning")
        elif kind == "checklist" and isinstance(block.get("items"), list):
            allowed = {"id", "label", "text", "title", "checked", "done"}
            if block["items"] and all(
                isinstance(it, dict) and set(it.keys()) <= allowed and any(k in it for k in ("label", "text", "title"))
                for it in block["items"]
            ):
                labels, checked = [], []
                for item_idx, it in enumerate(block["items"]):
                    labels.append(str(it.get("label") or it.get("text") or it.get("title") or ""))
                    if it.get("checked") is True or it.get("done") is True:
                        checked.append(item_idx)
                block["items"] = labels
                if checked and isinstance(bid, str):
                    existing = state.setdefault(bid, {}).get("checked") or []
                    state[bid]["checked"] = list(dict.fromkeys([*existing, *checked]))
        elif kind == "table":
            _table_rows(block)
        elif kind == "collection" and isinstance(block.get("items"), list):
            for item in block["items"]:
                if not isinstance(item, dict):
                    continue
                _alias(item, "title", "name", "label")
                _alias(item, "description", "body", "summary", "synopsis", "sinopse")
                _alias(item, "highlight", "destaque", "recommendation", "recomendacao", "why", "por_que_assistir")
                _alias(item, "badge", "tag", "pill", "streaming", "platform", "plataforma", "where_to_watch", "onde_assistir")
                meta = item.get("metadata") if isinstance(item.get("metadata"), dict) else None
                for meta_src, meta_label in (
                    ("original_title", "Título original"),
                    ("titulo_original", "Título original"),
                    ("original", "Título original"),
                    ("genre", "Gênero"),
                    ("genero", "Gênero"),
                    ("category", "Categoria"),
                    ("categoria", "Categoria"),
                    ("director", "Direção"),
                    ("diretor", "Direção"),
                    ("direcao", "Direção"),
                    ("cast", "Elenco"),
                    ("elenco", "Elenco"),
                    ("year", "Ano"),
                    ("ano", "Ano"),
                ):
                    if meta_src in item:
                        val = item.pop(meta_src)
                        if isinstance(val, (str, int, float)) and str(val).strip():
                            if meta is None:
                                meta = {}
                                item["metadata"] = meta
                            meta.setdefault(meta_label, str(val).strip()[:160])
                if "url" in item and "source" not in item:
                    raw_u = item.pop("url")
                    if isinstance(raw_u, str) and raw_u.startswith(("https://", "http://")):
                        item["source"] = {"title": "Fonte", "url": raw_u}
                for media_key in ("poster", "thumbnail", "thumb", "image", "cover"):
                    if media_key in item:
                        val = item.pop(media_key)
                        if isinstance(val, str) and val.startswith(("https://", "data:image/")) and "image_url" not in item:
                            item["image_url"] = val
                        elif isinstance(val, str) and "illustration" not in item:
                            item["illustration"] = val
                if "illustration" in item:
                    item["illustration"] = _normalize_illustration(item["illustration"])
                raw_score = item.get("score")
                if isinstance(raw_score, str):
                    cleaned = raw_score.strip().removesuffix("%").strip()
                    try:
                        item["score"] = float(cleaned)
                    except ValueError:
                        pass
                raw_src = item.get("source")
                if isinstance(raw_src, str) and raw_src.startswith(("https://", "http://")):
                    item["source"] = {"title": "Fonte", "url": raw_src}
        elif kind == "image" and "photo" not in block:
            src = block.pop("src", None) or block.pop("url", None) or block.pop("image_url", None)
            if isinstance(src, str):
                photo = {"src": src, "alt": str(block.pop("alt", None) or block.get("title") or "Imagem")}
                if isinstance(block.get("caption"), str):
                    photo["caption"] = block.pop("caption")
                block["photo"] = photo
        elif kind == "gallery" and isinstance(block.get("photos"), list):
            for photo in block["photos"]:
                if isinstance(photo, dict):
                    _alias(photo, "src", "url", "image_url")
                    if "alt" not in photo:
                        photo["alt"] = str(photo.get("caption") or block.get("title") or "Imagem")
        elif kind in ("scatter", "bubble"):
            block.setdefault("x_label", "X")
            block.setdefault("y_label", "Y")
        elif kind == "radar" and isinstance(block.get("axes"), list):
            for axis in block["axes"]:
                if isinstance(axis, dict):
                    _alias(axis, "label", "name", "title")
                    for field in ("value", "max"):
                        if field in axis:
                            axis[field] = _number(axis[field])
                    val = axis.get("value")
                    if "max" not in axis and isinstance(val, (int, float)) and 0 <= val <= 100:
                        axis["max"] = 100
        elif kind == "entity":
            if "name" not in block and isinstance(block.get("title"), str):
                block["name"] = block["title"]
            if "category" not in block:
                block["category"] = "Perfil"
            _alias(block, "summary", "description", "body", "text")
            for media_key in ("poster", "thumbnail", "thumb", "image"):
                if media_key in block:
                    val = block.pop(media_key)
                    if isinstance(val, str) and val.startswith(("https://", "data:image/")) and "image_url" not in block:
                        block["image_url"] = val
            if isinstance(block.get("attributes"), list):
                for attr in block["attributes"]:
                    if isinstance(attr, dict):
                        _alias(attr, "label", "key", "name")
        elif kind == "product":
            _alias(block, "description", "summary", "body")
            _alias(block, "source_url", "url")
            block.setdefault("currency", "BRL")
            fallback_cents = block.pop("price_cents", 0) if isinstance(block.get("price_cents"), int) else 0
            if isinstance(block.get("variants"), list):
                for var in block["variants"]:
                    if isinstance(var, dict):
                        _alias(var, "label", "name", "title")
                        var.setdefault("price_cents", fallback_cents)
        elif kind == "flashcards" and isinstance(block.get("items"), list):
            for card in block["items"]:
                if isinstance(card, dict):
                    _alias(card, "question", "front", "term", "title")
                    _alias(card, "answer", "back", "definition", "body")
        elif kind == "quiz":
            _alias(block, "answer_id", "answer", "correct")
            if isinstance(block.get("options"), list):
                block["options"] = [{"label": opt} if isinstance(opt, str) else opt for opt in block["options"]]
                for opt in block["options"]:
                    if isinstance(opt, dict):
                        _alias(opt, "label", "text", "title")
        elif kind in ("poll", "single_choice", "multi_choice", "segmented"):
            if "question" in block and isinstance(block["question"], str):
                q_text = block.pop("question").strip()
                if q_text and not block.get("title"):
                    block["title"] = q_text
            if isinstance(block.get("options"), list):
                block["options"] = [{"label": opt} if isinstance(opt, str) else opt for opt in block["options"]]
                for opt in block["options"]:
                    if isinstance(opt, dict):
                        _alias(opt, "label", "text", "title")
        elif kind == "kanban":
            if isinstance(block.get("columns"), list):
                seen_cols = set()
                norm_cols = []
                for c_idx, col in enumerate(block["columns"], 1):
                    if isinstance(col, str):
                        norm_cols.append({"id": _slug_id(col, f"c{c_idx}", seen_cols), "label": col})
                    elif isinstance(col, dict):
                        _alias(col, "label", "title", "name")
                        col["id"] = _slug_id(col.get("id") or col.get("label"), f"c{c_idx}", seen_cols)
                        norm_cols.append(col)
                    else:
                        norm_cols.append(col)
                block["columns"] = norm_cols
            if isinstance(block.get("tasks"), list):
                for task in block["tasks"]:
                    if isinstance(task, dict):
                        _alias(task, "label", "title", "name")
                        _alias(task, "column", "status", "col")
        elif kind == "comparison" and isinstance(block.get("options"), list):
            for opt in block["options"]:
                if isinstance(opt, dict):
                    _alias(opt, "name", "title", "label")
                    _alias(opt, "description", "body", "summary")
                    _alias(opt, "features", "points", "pros")
        elif kind in ("tabs", "accordion", "timeline", "cards") and isinstance(block.get("items"), list):
            for item in block["items"]:
                if isinstance(item, dict):
                    _alias(item, "title", "label", "heading")
                    _alias(item, "body", "description", "text", "content")
                    if kind == "timeline":
                        _alias(item, "when", "date", "time")
        elif kind == "steps_list" and isinstance(block.get("steps"), list):
            for step in block["steps"]:
                if isinstance(step, dict):
                    _alias(step, "title", "label", "heading")
                    _alias(step, "body", "description", "detail", "text")
        elif kind in ("columns", "carousel", "article"):
            list_key = _SUBITEM_ID_LISTS[kind]
            if isinstance(block.get(list_key), list):
                for sub in block[list_key]:
                    if isinstance(sub, dict):
                        _alias(sub, "title", "label", "heading")
                        _alias(sub, "body", "description", "text", "content")
        elif kind in ("map", "places"):
            list_key = "pins" if kind == "map" else "places"
            if isinstance(block.get(list_key), list):
                for pin in block[list_key]:
                    if isinstance(pin, dict):
                        _alias(pin, "label", "title", "name")
                        _alias(pin, "lat", "latitude")
                        _alias(pin, "lon", "lng", "longitude")
        elif kind == "route" and isinstance(block.get("items"), list):
            for stop in block["items"]:
                if isinstance(stop, dict):
                    _alias(stop, "title", "label", "name")
                    _alias(stop, "body", "detail", "description")
                    _alias(stop, "lat", "latitude")
                    _alias(stop, "lon", "lng", "longitude")
        elif kind == "calendar" and isinstance(block.get("events"), list):
            for ev in block["events"]:
                if isinstance(ev, dict):
                    _alias(ev, "label", "title", "name")
                    _alias(ev, "date", "start", "start_date")
                    _alias(ev, "end", "end_date")
        elif kind == "gantt" and isinstance(block.get("tasks"), list):
            for task in block["tasks"]:
                if isinstance(task, dict):
                    _alias(task, "label", "title", "name")
                    _alias(task, "start", "start_date")
                    _alias(task, "end", "end_date")
        elif kind == "tree" and isinstance(block.get("nodes"), list):
            for node in block["nodes"]:
                if isinstance(node, dict):
                    _alias(node, "label", "title", "name")

        sub_key = _SUBITEM_ID_LISTS.get(kind)
        if sub_key and isinstance(block.get(sub_key), list):
            seen_sub = set()
            for s_idx, sub in enumerate(block[sub_key], 1):
                if isinstance(sub, dict):
                    seed = sub.get("id")
                    if seed is None or seed == "":
                        seed = sub.get("title") or sub.get("label") or sub.get("question") or f"i{s_idx}"
                    sub["id"] = _slug_id(seed, f"i{s_idx}", seen_sub)

        # If quiz.answer_id named the option label instead of its slugged id, align it cleanly.
        if kind == "quiz" and isinstance(block.get("answer_id"), str) and isinstance(block.get("options"), list):
            ans = block["answer_id"]
            opt_ids = {opt.get("id") for opt in block["options"] if isinstance(opt, dict)}
            if ans not in opt_ids:
                for opt in block["options"]:
                    if isinstance(opt, dict) and opt.get("label") == ans and isinstance(opt.get("id"), str):
                        block["answer_id"] = opt["id"]
                        break

    if state or "state" in out:
        out["state"] = state
    return out


def validate(data):
    """Return a validated ``Canvas`` or raise :class:`CanvasError` listing what to fix."""
    from pydantic import ValidationError

    from ..schema.canvas import Canvas
    if not isinstance(data, dict):
        raise CanvasError("`canvas` must be an object with `title` and `blocks`.")
    normalized = normalize_canvas_input(data)
    try:
        return Canvas.model_validate({"schema_version": CANVAS_SCHEMA_VERSION, **normalized})
    except ValidationError as error:
        raise CanvasError("Invalid canvas. " + " | ".join(explain(error))) from error


def _require_id(block_id, operation):
    if not isinstance(block_id, str) or not block_id:
        raise CanvasError(f"operations[{operation}]: `id` must be a non-empty block id.")
    return block_id


def _index_of(blocks, block_id, operation):
    _require_id(block_id, operation)
    for index, block in enumerate(blocks):
        if isinstance(block, dict) and block.get("id") == block_id:
            return index
    raise CanvasError(f"operations[{operation}]: no block with id '{block_id}'.")


def _insert(blocks, block, before, operation):
    if before:
        blocks.insert(_index_of(blocks, before, operation), block)
    else:
        blocks.append(block)


def _nondefault_chrome(st):
    if not isinstance(st, dict):
        return {}
    out = {}
    if st.get("width") in ("half", "full"):
        out["width"] = st["width"]
    if st.get("collapsed") is True:
        out["collapsed"] = True
    if st.get("note"):
        out["note"] = st["note"]
    return out


def _ids_in(block, key):
    items = block.get(key)
    if not isinstance(items, list):
        return set()
    return {item["id"] for item in items if isinstance(item, dict) and isinstance(item.get("id"), str)}


def _sanitize_block_state(block, raw_state):
    """Prune interaction state entries invalidated when a block of the same type is replaced."""
    if not isinstance(raw_state, dict) or not raw_state:
        return None
    st = copy.deepcopy(raw_state)
    kind = block.get("type")
    if kind == "checklist":
        limit = len(block.get("items")) if isinstance(block.get("items"), list) else 0
        if isinstance(st.get("checked"), list):
            seen = set()
            st["checked"] = [i for i in st["checked"]
                             if type(i) is int and 0 <= i < limit and not (i in seen or seen.add(i))]
    elif kind == "comparison":
        limit = len(block.get("options")) if isinstance(block.get("options"), list) else 0
        if st.get("selected") is not None and (type(st.get("selected")) is not int or not 0 <= st["selected"] < limit):
            st.pop("selected", None)
    elif kind == "table":
        cols = len(block.get("columns")) if isinstance(block.get("columns"), list) else 0
        rows = len(block.get("rows")) if isinstance(block.get("rows"), list) else 0
        if st.get("sort_column") is not None and (type(st.get("sort_column")) is not int or st["sort_column"] >= cols):
            st["sort_column"] = None
        if isinstance(st.get("cells"), dict):
            cleaned_cells = {}
            for key, val in st["cells"].items():
                try:
                    r, c = (int(p) for p in str(key).split(":"))
                    if 0 <= r < rows and 0 <= c < cols:
                        cleaned_cells[key] = val
                except ValueError:
                    continue
            st["cells"] = cleaned_cells
        if isinstance(st.get("added_rows"), list):
            if cols > 0:
                st["added_rows"] = [
                    (list(r[:cols]) + [""] * max(0, cols - len(r)))
                    for r in st["added_rows"] if isinstance(r, list)
                ]
            else:
                st.pop("added_rows", None)
    elif kind == "series":
        valid = _ids_in(block, "datasets")
        if isinstance(st.get("hidden_series"), list):
            kept = [sid for sid in st["hidden_series"] if sid in valid]
            # At least one series must remain visible.
            st["hidden_series"] = kept if len(kept) < len(valid) else []
    elif kind == "collection":
        valid = _ids_in(block, "items")
        if isinstance(st.get("selected_ids"), list):
            st["selected_ids"] = [sid for sid in dict.fromkeys(st["selected_ids"]) if sid in valid]
    elif kind == "flashcards":
        valid = _ids_in(block, "items")
        if isinstance(st.get("known_ids"), list):
            st["known_ids"] = [sid for sid in dict.fromkeys(st["known_ids"]) if sid in valid]
        if st.get("active_item") is not None and st["active_item"] not in valid:
            st.pop("active_item", None)
    elif kind in ("tabs", "timeline", "route", "diagram"):
        valid = _ids_in(block, "items")
        if st.get("active_item") is not None and st["active_item"] not in valid:
            st.pop("active_item", None)
    elif kind == "gantt":
        valid = _ids_in(block, "tasks")
        if isinstance(st.get("progress"), dict):
            st["progress"] = {k: v for k, v in st["progress"].items() if k in valid}
    elif kind == "form":
        fields = {f["id"]: f for f in (block.get("fields") or [])
                  if isinstance(f, dict) and isinstance(f.get("id"), str)}
        if isinstance(st.get("fields"), dict):
            cleaned_fields = {}
            for fid, val in st["fields"].items():
                spec = fields.get(fid)
                if not spec:
                    continue
                if spec.get("kind") in ("select", "radio") and val and val not in (spec.get("options") or []):
                    continue
                cleaned_fields[fid] = val
            st["fields"] = cleaned_fields

    # Verify block+state together; if `values` still holds a removed option/variant/node id, drop `values` while keeping chrome state.
    try:
        from pydantic import ValidationError
        from ..schema.canvas import Canvas
        bid = block.get("id", "b")
        Canvas.model_validate({"id": "check", "title": "check", "blocks": [block], "state": {bid: st}})
    except ValidationError:
        if "values" in st:
            without_values = {k: v for k, v in st.items() if k != "values"}
            try:
                Canvas.model_validate({"id": "check", "title": "check", "blocks": [block], "state": {bid: without_values}})
                return without_values or None
            except ValidationError:
                pass
        chrome = _nondefault_chrome(st)
        return chrome or None
    return st or None


def apply_operations(canvas, operations):
    """Apply ``atlas_update`` operations to stored canvas JSON and return the edited copy (unvalidated)."""
    if not isinstance(operations, list) or not operations:
        raise CanvasError("`operations` must be a non-empty list.")
    if len(operations) > 40:
        raise CanvasError("At most 40 operations per call.")
    edited = copy.deepcopy(canvas)
    blocks = edited.setdefault("blocks", [])
    state = edited.get("state") if isinstance(edited.get("state"), dict) else {}
    edited["state"] = state
    for number, operation in enumerate(operations):
        if not isinstance(operation, dict):
            raise CanvasError(f"operations[{number}] must be an object.")
        kind = operation.get("op")
        block = operation.get("block")
        target = operation.get("id")
        if kind in ("add_block", "replace_block"):
            if not isinstance(block, dict) or not isinstance(block.get("id"), str) or not block["id"]:
                raise CanvasError(f"operations[{number}]: `block` must be a complete block with an id.")
            exists = any(isinstance(b, dict) and b.get("id") == block["id"] for b in blocks)
            if kind == "add_block":
                if exists:
                    raise CanvasError(f"operations[{number}]: block id '{block['id']}' already exists; use replace_block.")
                _insert(blocks, block, operation.get("before"), number)
            else:
                position = _index_of(blocks, block["id"], number)
                if blocks[position].get("type") != block.get("type"):
                    # Keep only non-default block-agnostic chrome/note metadata across a type change.
                    chrome = _nondefault_chrome(state.get(block["id"]))
                    if chrome:
                        state[block["id"]] = chrome
                    else:
                        state.pop(block["id"], None)
                elif block["id"] in state:
                    cleaned = _sanitize_block_state(block, state[block["id"]])
                    if cleaned:
                        state[block["id"]] = cleaned
                    else:
                        state.pop(block["id"], None)
                blocks[position] = block
        elif kind == "patch_block":
            position = _index_of(blocks, target, number)
            patch = operation.get("patch")
            append = operation.get("append")
            if patch is None and append is None:
                raise CanvasError(f"operations[{number}]: patch_block needs `patch` and/or `append`.")
            if patch is not None and not isinstance(patch, dict):
                raise CanvasError(f"operations[{number}]: `patch` must be an object.")
            if append is not None and not isinstance(append, dict):
                raise CanvasError(f"operations[{number}]: `append` must be an object mapping list fields to lists.")
            updated = copy.deepcopy(blocks[position])
            if patch:
                if "id" in patch and patch["id"] != target:
                    raise CanvasError(f"operations[{number}]: patch_block cannot change block `id`.")
                if "type" in patch and patch["type"] != updated.get("type"):
                    raise CanvasError(f"operations[{number}]: patch_block cannot change block `type`; use replace_block.")
                for field_name, field_value in patch.items():
                    if field_name not in ("id", "type"):
                        updated[field_name] = copy.deepcopy(field_value)
            if append:
                for field_name, extra_items in append.items():
                    if not isinstance(extra_items, list):
                        raise CanvasError(f"operations[{number}]: append['{field_name}'] must be a list.")
                    existing = updated.get(field_name)
                    if existing is None:
                        updated[field_name] = copy.deepcopy(extra_items)
                    elif isinstance(existing, list):
                        updated[field_name] = existing + copy.deepcopy(extra_items)
                    else:
                        raise CanvasError(f"operations[{number}]: block field '{field_name}' is not a list.")
            if target in state:
                cleaned = _sanitize_block_state(updated, state[target])
                if cleaned:
                    state[target] = cleaned
                else:
                    state.pop(target, None)
            blocks[position] = updated
        elif kind == "remove_block":
            blocks.pop(_index_of(blocks, target, number))
            state.pop(target, None)
        elif kind == "move_block":
            origin = _index_of(blocks, target, number)
            before = operation.get("before")
            if before == target:
                continue
            if before:
                _index_of(blocks, before, number)
            moved = blocks.pop(origin)
            _insert(blocks, moved, before, number)
        elif kind == "set":
            field = operation.get("field")
            if field not in ("title", "description") or not isinstance(operation.get("text"), str):
                raise CanvasError(f"operations[{number}]: set needs field 'title' or 'description' and a `text`.")
            edited[field] = operation["text"]
        elif kind == "set_sources":
            if not isinstance(operation.get("sources"), list):
                raise CanvasError(f"operations[{number}]: set_sources needs a `sources` list.")
            edited["sources"] = operation["sources"]
        elif kind == "set_state":
            _index_of(blocks, target, number)
            value = operation.get("state")
            if value in (None, {}):
                state.pop(target, None)
            elif isinstance(value, dict):
                chrome = _nondefault_chrome(state.get(target))
                state[target] = {**chrome, **value}
            else:
                raise CanvasError(f"operations[{number}]: `state` must be an object.")
        else:
            raise CanvasError(
                f"operations[{number}]: unknown op '{kind}'. Use add_block, replace_block, patch_block, "
                "remove_block, move_block, set, set_sources or set_state.")
    if not blocks:
        raise CanvasError("A canvas needs at least one block; remove the canvas in the Atlas library instead.")
    return edited
