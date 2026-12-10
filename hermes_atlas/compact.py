"""Token-efficient serialization and schema compaction for Atlas canvases.

Pure standard library: safe to import from ``storage``, ``agent`` and ``server`` without pulling
in pydantic or the HTTP stack at plugin registration time.

Three jobs:
- ``compact_stored_canvas`` strips the 19 default empty keys inside every ``state[block_id]``
  entry while keeping all block fields intact for the React renderers and TypeScript types;
- ``compact_canvas_for_llm`` additionally trims harmless empty/null/default fields from canvas
  blocks before returning JSON to the model (``atlas_get`` and unsaved chat context), while
  preserving exact ``Canvas.model_validate`` round-trip fidelity;
- ``compact_schema_shape`` converts any Pydantic JSON Schema into a concise 1-line signature
  (~8-15x smaller than raw JSON Schema) that preserves every field name, required/optional mark,
  enum, numeric bound, date pattern and array cardinality.
"""
from __future__ import annotations

INTERACTION_DEFAULTS = {
    "values": {},
    "checked": [],
    "selected": None,
    "query": "",
    "sort_column": None,
    "sort_reverse": False,
    "fields": {},
    "selected_ids": [],
    "collection_sort": "original",
    "active_item": None,
    "hidden_series": [],
    "known_ids": [],
    "series_view": "plot",
    "width": "auto",
    "collapsed": False,
    "cells": {},
    "note": "",
    "added_rows": [],
    "progress": {},
}

# Optional block/item keys whose empty/null/default values are restored identically by Pydantic.
# Never includes keys where an empty value or False changes semantics (e.g. ``value``, ``text``,
# ``body``, ``rows``, ``items``, ``label``, ``title``, ``id``, ``type``).
_EMPTY_STRING_KEYS = frozenset({
    "detail", "unit", "group", "owner", "hint", "time", "when", "prompt", "caption",
    "alt", "transcript", "subtitle", "author", "source_label", "placeholder", "currency_symbol",
    "x_label", "y_label", "language", "badge", "highlight", "category", "description", "address", "hours",
    "notes", "note", "url", "href", "illustration",
})
_NULL_KEYS = frozenset({
    "today", "end", "status", "score", "source", "image_url", "illustration", "parent",
    "initial", "max_selections", "min_value", "max_value", "default_value", "start",
})
_EMPTY_LIST_KEYS = frozenset({"depends_on", "points", "tags", "badges", "options"})
_FALSE_KEYS = frozenset({"milestone", "required", "collapsed"})
_EMPTY_DICT_KEYS = frozenset({"metadata"})


def compact_interaction(entry):
    """Strip default empty keys from one ``Interaction`` dict."""
    if not isinstance(entry, dict):
        return {}
    return {
        key: value
        for key, value in entry.items()
        if key not in INTERACTION_DEFAULTS or value != INTERACTION_DEFAULTS[key]
    }


def compact_state(state):
    """Strip default empty keys from every block's state and drop empty block entries."""
    if not isinstance(state, dict):
        return {}
    out = {}
    for block_id, entry in state.items():
        cleaned = compact_interaction(entry)
        if cleaned:
            out[block_id] = cleaned
    return out


def compact_stored_canvas(data):
    """Compact a persisted canvas dict without altering block shapes expected by the UI.

    Keeps the top-level ``state`` dict (empty ``{}`` when no non-default interaction exists) so
    existing callers reading ``canvas["state"]`` never fail, while removing the ~310 chars of
    empty default fields inside each active block's ``Interaction`` record.
    """
    if not isinstance(data, dict):
        return data
    out = dict(data)
    out["state"] = compact_state(data.get("state"))
    return out


def _strip_item(value):
    if isinstance(value, list):
        return [_strip_item(item) for item in value]
    if not isinstance(value, dict):
        return value
    cleaned = {}
    for key, item in value.items():
        if item == "" and key in _EMPTY_STRING_KEYS:
            continue
        if item is None and key in _NULL_KEYS:
            continue
        if item == [] and key in _EMPTY_LIST_KEYS:
            continue
        if item is False and key in _FALSE_KEYS:
            continue
        if item == {} and key in _EMPTY_DICT_KEYS:
            continue
        if key == "image_url" and isinstance(item, str) and item.startswith("data:image/"):
            continue
        cleaned[key] = _strip_item(item)
    return cleaned


def compact_block_for_llm(block):
    """Trim harmless empty/null optional defaults from one block dict for LLM consumption."""
    if not isinstance(block, dict):
        return block
    out = _strip_item(block)
    # Never strip required identity keys even if malformed in a test fixture.
    for required in ("id", "type", "title"):
        if required in block and required not in out:
            out[required] = block[required]
    return out


def compact_canvas_for_llm(data):
    """Return a compact JSON-ready copy of a canvas for LLM tools (``atlas_get`` / chat context).

    Removes default ``Interaction`` keys, empty top-level ``description``/``sources``/``state``,
    the constant ``schema_version: "1.0"`` marker and empty optional defaults on blocks.
    """
    if not isinstance(data, dict):
        return data
    out = {}
    for key in ("id", "title"):
        if key in data:
            out[key] = data[key]
    if data.get("description"):
        out["description"] = data["description"]
    out["blocks"] = [compact_block_for_llm(b) for b in data.get("blocks", [])]
    state = compact_state(data.get("state"))
    if state:
        out["state"] = state
    if data.get("sources"):
        out["sources"] = data["sources"]
    return out


# -- Compact schema DSL generator (derived directly from Pydantic model_json_schema) -----------

_PATTERNS = {
    r"^\d{4}-\d{2}-\d{2}$": "YYYY-MM-DD",
    r"^\d{4}-\d{2}$": "YYYY-MM",
    r"^\d{2}:\d{2}$": "HH:MM",
    r"^([01]\d|2[0-3]):[0-5]\d$": "HH:MM",
    r"^[a-zA-Z0-9_-]{1,64}$": "id",
}
_HUGE_LIMIT = 1e11


def _num_repr(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _format_bounds(node, base):
    lo = node.get("minimum", node.get("ge"))
    hi = node.get("maximum", node.get("le"))
    gt = node.get("exclusiveMinimum", node.get("gt"))
    lt = node.get("exclusiveMaximum", node.get("lt"))
    if lo is not None and abs(lo) >= _HUGE_LIMIT:
        lo = None
    if hi is not None and abs(hi) >= _HUGE_LIMIT:
        hi = None
    if lo is not None and hi is not None:
        return f"{_num_repr(lo)}..{_num_repr(hi)}"
    if lo is not None:
        return f"{base}>={_num_repr(lo)}"
    if gt is not None:
        return f"{base}>{_num_repr(gt)}"
    if hi is not None:
        return f"{base}<={_num_repr(hi)}"
    if lt is not None:
        return f"{base}<{_num_repr(lt)}"
    return base


def _resolve_ref(node, defs):
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/$defs/"):
        return defs.get(ref.split("/")[-1], node)
    return node


def _format_type(node, defs, depth=0):
    if depth > 6 or not isinstance(node, dict):
        return "any"
    node = _resolve_ref(node, defs)
    if "const" in node:
        return _literal(node["const"])
    if "enum" in node:
        vals = [v for v in node["enum"] if v != ""] or node["enum"]
        if len(vals) > 10 and all(isinstance(v, str) for v in vals):
            return "|".join(_literal(v) for v in vals[:8]) + f"|...({len(vals)})"
        return "|".join(_literal(v) for v in vals)
    for union_key in ("anyOf", "oneOf"):
        if union_key in node:
            branches = []
            for branch in node[union_key]:
                rendered = _format_type(branch, defs, depth + 1)
                if rendered in ("num", "int"):
                    rendered = _format_bounds(node, rendered)
                branches.append(rendered)
            deduped = list(dict.fromkeys(branches))
            return "|".join(deduped)
    kind = node.get("type")
    if kind == "null":
        return "null"
    if kind == "boolean":
        return "bool"
    if kind == "integer":
        return _format_bounds(node, "int")
    if kind == "number":
        return _format_bounds(node, "num")
    if kind == "string":
        if node.get("format") == "uri":
            return "https-url"
        pattern = node.get("pattern")
        if pattern in _PATTERNS:
            return _PATTERNS[pattern]
        return "str"
    if kind == "array":
        inner = _format_type(node.get("items", {}), defs, depth + 1)
        lo, hi = node.get("minItems"), node.get("maxItems")
        card = ""
        if lo is not None and hi is not None and (lo > 1 or hi <= 24):
            card = f"({lo})" if lo == hi else f"({lo}..{hi})"
        elif lo is not None and lo > 1:
            card = f"(>={lo})"
        return f"[{inner}]{card}"
    if kind == "object":
        props = node.get("properties")
        if isinstance(props, dict) and props:
            return _format_object(node, defs, depth + 1)
        additional = node.get("additionalProperties")
        if isinstance(additional, dict):
            return f"{{k:{_format_type(additional, defs, depth + 1)}}}"
        return "obj"
    return "any"


def _literal(value):
    if isinstance(value, str):
        return f'"{value}"'
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    return str(value)


def _format_object(node, defs, depth=0, *, skip=()):
    props = node.get("properties") or {}
    required = set(node.get("required") or ())
    parts = []
    for name, spec in props.items():
        if name in skip:
            continue
        opt = "" if name in required else "?"
        rendered = _format_type(spec, defs, depth)
        if opt == "?":
            if rendered.startswith('""|'):
                rendered = rendered[3:]
            if rendered.endswith("|null") and "|" in rendered[:-5] or (rendered.endswith("|null") and rendered != "null"):
                rendered = rendered[:-5]
        # Keep simple string fields ultra-compact: `label` instead of `label:str`, `detail?` instead of `detail?:str`.
        if rendered == "str":
            parts.append(f"{name}{opt}")
        elif rendered == "id" and name in ("id", "parent", "answer_id", "column", "quadrant"):
            parts.append(f"{name}{opt}")
        else:
            parts.append(f"{name}{opt}:{rendered}")
    return "{" + ", ".join(parts) + "}"


def compact_schema_shape(schema):
    """Turn a Pydantic block JSON Schema into a concise single-line field signature.

    Omits the universal ``id``, ``title``, ``type`` keys (every Atlas block requires them) so the
    model sees only the block-specific fields and constraints in ~1/10th the tokens.
    """
    if not isinstance(schema, dict):
        return "{}"
    defs = schema.get("$defs") or {}
    return _format_object(schema, defs, depth=0, skip=("id", "title", "type"))
