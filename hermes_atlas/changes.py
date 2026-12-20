"""Concise, human-readable deltas between two versions of an Atlas canvas.

Pure standard library: safe to import from ``storage``, ``agent`` and ``server`` without pulling
in pydantic or the HTTP stack at plugin registration time.

Used by:
- ``agent/hooks.py`` (``pre_llm_call``): tells the model *what* the user changed in 2-6 lines so
  it can answer without an extra ``atlas_get`` round-trip and full canvas dump;
- ``server/api.py`` (``create_run``): sends only a compact canvas reference + unsaved edits
  instead of re-injecting the full canvas JSON into conversation history on every turn;
- ``agent/tools.py`` (``atlas_get``): enriches ``outline`` and ``full`` reads with the exact
  changed block ids and change summary.
"""
from __future__ import annotations

import json

from .compact import compact_interaction

_VIEW_KEYS = frozenset({
    "query", "sort_column", "sort_reverse", "series_view",
    "active_item", "collection_sort", "hidden_series",
})
_VIEW_VALUE_TYPES = frozenset({
    "gantt", "calendar", "tree", "gallery", "map", "places", "glossary",
    "code", "carousel", "accordion", "timer",
    "chart", "series", "donut", "pie", "scatter", "bubble", "radar",
    "heatmap", "histogram", "waterfall", "funnel", "gauge", "progress",
    "sparkline", "ranking", "treemap", "dashboard",
})


def _clip(text, limit=120):
    plain = " ".join(str(text or "").split())
    return plain if len(plain) <= limit else plain[: limit - 1].rstrip() + "…"


def _json_ids(raw):
    if not isinstance(raw, str) or not raw:
        return []
    try:
        parsed = json.loads(raw)
    except ValueError:
        return []
    return [item for item in parsed if isinstance(item, str)] if isinstance(parsed, list) else []


def _meaningful_state(kind, state):
    cleaned = compact_interaction(state)
    for key in _VIEW_KEYS:
        cleaned.pop(key, None)
    if kind in _VIEW_VALUE_TYPES:
        cleaned.pop("values", None)
    return cleaned


def _block_label(block):
    title = _clip(block.get("title") or block.get("id") or "block", 60)
    bid = block.get("id") or ""
    return f'"{title}" ({bid})' if bid and bid != title else f'"{title}"'


def _describe_block(old_block, block, was_raw, now_raw):
    lines = []
    kind = block.get("type", "")
    was = compact_interaction(was_raw)
    now = compact_interaction(now_raw)
    name = _block_label(block)

    if now.get("collapsed") != was.get("collapsed") and now.get("collapsed"):
        lines.append(f"Collapsed {name}")
    if now.get("width") != was.get("width") and now.get("width") in ("half", "full"):
        lines.append(f'Resized {name} to {now["width"]} width')
    if (now.get("note") or "") != (was.get("note") or ""):
        note = now.get("note") or ""
        lines.append(f'Note on {name}: "{_clip(note, 100)}"' if note else f"Removed note on {name}")

    handled = False
    if kind == "checklist" and (now.get("checked") or []) != (was.get("checked") or []):
        items = block.get("items") or []
        done = [items[i] for i in (now.get("checked") or []) if isinstance(i, int) and 0 <= i < len(items)]
        lines.append(
            f"Checklist {name}: checked {', '.join(_clip(x, 40) for x in done[:8])}"
            if done else f"Checklist {name}: unchecked all items"
        )
        handled = True
    elif kind == "table" and (
        (now.get("cells") or {}) != (was.get("cells") or {})
        or (now.get("added_rows") or []) != (was.get("added_rows") or [])
    ):
        cols = block.get("columns") or []
        parts = []
        for key, val in (now.get("cells") or {}).items():
            try:
                r, c = (int(p) for p in str(key).split(":"))
                col_name = cols[c] if 0 <= c < len(cols) else f"col {c + 1}"
                parts.append(f'row {r + 1} {col_name}="{_clip(val, 50)}"')
            except ValueError:
                continue
        for row in (now.get("added_rows") or [])[:5]:
            if isinstance(row, list):
                cells = ", ".join(
                    f'{cols[i] if i < len(cols) else i + 1}="{_clip(v, 35)}"'
                    for i, v in enumerate(row)
                )
                parts.append(f"added row ({cells})")
        lines.append(f"Table {name}: {'; '.join(parts[:6])}" if parts else f"Table {name}: reset edits")
        handled = True
    elif kind == "gantt" and (now.get("progress") or {}) != (was.get("progress") or {}):
        labels = {t.get("id"): t.get("label", t.get("id")) for t in (block.get("tasks") or []) if isinstance(t, dict)}
        updates = [f"{_clip(labels.get(tid, tid), 40)}={pct}%" for tid, pct in (now.get("progress") or {}).items()]
        lines.append(f"Gantt {name} progress: {', '.join(updates[:8])}" if updates else f"Gantt {name}: reset progress")
        handled = True
    elif kind == "form" and (now.get("fields") or {}) != (was.get("fields") or {}):
        labels = {f.get("id"): f.get("label", f.get("id")) for f in (block.get("fields") or []) if isinstance(f, dict)}
        answers = [
            f"{_clip(labels.get(fid, fid), 35)}={_clip(val, 60)}"
            for fid, val in (now.get("fields") or {}).items() if str(val).strip()
        ]
        lines.append(f"Form {name}: {'; '.join(answers[:8])}" if answers else f"Form {name}: cleared")
        handled = True
    elif kind in ("kanban", "matrix") and (now.get("values") or {}) != (was.get("values") or {}):
        if kind == "kanban":
            items = {t.get("id"): t.get("label", t.get("id")) for t in (block.get("tasks") or []) if isinstance(t, dict)}
            targets = {c.get("id"): c.get("label", c.get("id")) for c in (block.get("columns") or []) if isinstance(c, dict)}
        else:
            items = {i.get("id"): i.get("label", i.get("id")) for i in (block.get("items") or []) if isinstance(i, dict)}
            targets = {q.get("id"): q.get("label", q.get("id")) for q in (block.get("quadrants") or []) if isinstance(q, dict)}
        moves = [f"{_clip(items.get(k, k), 35)} -> {_clip(targets.get(v, v), 30)}" for k, v in (now.get("values") or {}).items()]
        lines.append(f"{kind.title()} {name}: {'; '.join(moves[:8])}" if moves else f"{kind.title()} {name}: reset")
        handled = True
    elif kind == "comparison" and now.get("selected") != was.get("selected"):
        opts = block.get("options") or []
        idx = now.get("selected")
        chosen = opts[idx].get("name", f"#{idx}") if isinstance(idx, int) and 0 <= idx < len(opts) else "none"
        lines.append(f'Comparison {name}: selected "{_clip(chosen, 50)}"')
        handled = True
    elif kind == "collection" and (now.get("selected_ids") or []) != (was.get("selected_ids") or []):
        titles = {i.get("id"): i.get("title", i.get("id")) for i in (block.get("items") or []) if isinstance(i, dict)}
        picked = [_clip(titles.get(sid, sid), 40) for sid in (now.get("selected_ids") or [])]
        lines.append(f"Collection {name}: selected {', '.join(picked)}" if picked else f"Collection {name}: cleared selection")
        handled = True
    elif kind == "flashcards" and (now.get("known_ids") or []) != (was.get("known_ids") or []):
        known = now.get("known_ids") or []
        total = len(block.get("items") or [])
        lines.append(f"Flashcards {name}: {len(known)}/{total} marked known")
        handled = True
    elif kind == "calculator" and old_block and old_block.get("inputs") != block.get("inputs"):
        vals = [f'{_clip(i.get("label", ""), 30)}={i.get("value")}' for i in (block.get("inputs") or []) if isinstance(i, dict)]
        lines.append(f"Calculator {name}: {', '.join(vals[:6])}")
        handled = True
    elif (now.get("values") or {}) != (was.get("values") or {}) and kind not in _VIEW_VALUE_TYPES:
        nv = now.get("values") or {}
        if kind == "checklist_group":
            chosen = set(_json_ids(nv.get("selected")))
            tasks = [
                _clip(t.get("label", t.get("id")), 40)
                for g in (block.get("groups") or []) if isinstance(g, dict)
                for t in (g.get("tasks") or []) if isinstance(t, dict) and t.get("id") in chosen
            ]
            lines.append(f"Checklist {name}: checked {', '.join(tasks[:8])}" if tasks else f"Checklist {name}: unchecked all")
            handled = True
        elif kind == "steps_list":
            done = [_clip(s.get("title", s.get("id")), 40) for s in (block.get("steps") or []) if isinstance(s, dict) and nv.get(s.get("id")) == "1"]
            lines.append(f"Steps {name}: completed {', '.join(done[:8])}" if done else f"Steps {name}: cleared")
            handled = True
        elif kind == "multi_choice":
            chosen = set(_json_ids(nv.get("selected")))
            labels = [_clip(o.get("label", o.get("id")), 40) for o in (block.get("options") or []) if isinstance(o, dict) and o.get("id") in chosen]
            lines.append(f"Multi-choice {name}: selected {', '.join(labels[:8])}" if labels else f"Multi-choice {name}: cleared")
            handled = True
        elif kind in ("single_choice", "segmented", "poll"):
            cid = nv.get("vote") or nv.get("value") or nv.get("choice")
            opt = next((o.get("label", cid) for o in (block.get("options") or []) if isinstance(o, dict) and o.get("id") == cid), cid)
            if opt:
                lines.append(f'Choice {name}: "{_clip(opt, 50)}"')
                handled = True
        elif kind == "product" and nv.get("variant"):
            vid = nv["variant"]
            label = next((v.get("label", vid) for v in (block.get("variants") or []) if isinstance(v, dict) and v.get("id") == vid), vid)
            lines.append(f'Product {name}: variant "{_clip(label, 50)}"')
            handled = True
        elif kind == "decision_tree" and nv.get("path"):
            by_id = {n.get("id"): n.get("label", n.get("id")) for n in (block.get("nodes") or []) if isinstance(n, dict)}
            trail = " -> ".join(_clip(by_id.get(p, p), 30) for p in nv["path"].split(","))
            lines.append(f"Decision tree {name}: {trail}")
            handled = True
        elif kind == "scorecard":
            weights = [f'{_clip(c.get("label"), 30)}={nv.get(f"w{i}", c.get("weight", 5))}'
                       for i, c in enumerate(block.get("criteria") or [])]
            lines.append(f'Weights on {name}: {", ".join(weights)}')
            handled = True
        elif kind == "pivot":
            lines.append(f'Pivot {name}: {nv.get("aggregate", "sum")}, {nv.get("axes", "normal")} axes')
            handled = True
        elif kind == "budget_planner":
            parts = [
                f'{_clip(i.get("label", i.get("id")), 35)} x {nv[i["id"]]}'
                for i in (block.get("items") or []) if isinstance(i, dict) and i.get("id") in nv
            ]
            if parts:
                lines.append(f"Budget {name}: {', '.join(parts[:8])}")
                handled = True
        elif kind == "document" and "draft" in nv:
            lines.append(f'Document {name}: edited ({len(str(nv["draft"]))} chars)')
            handled = True
        elif kind == "quiz":
            aid = nv.get("answer") or nv.get("choice")
            opt = next((o.get("label", aid) for o in (block.get("options") or []) if isinstance(o, dict) and o.get("id") == aid), aid)
            if opt:
                lines.append(f'Quiz {name}: answered "{_clip(opt, 50)}"')
                handled = True
        elif kind in ("short_answer", "long_answer", "number_input", "slider", "date_picker"):
            val = str(nv.get("value") or "").strip()
            if val:
                unit = f" {block['unit']}" if isinstance(block.get("unit"), str) and block["unit"] else ""
                lines.append(f'Input {name}: "{_clip(val, 80)}{unit}"')
                handled = True
        elif kind == "date_range" and (nv.get("start") or nv.get("end")):
            lines.append(f'Date range {name}: {nv.get("start") or "—"} to {nv.get("end") or "—"}')
            handled = True
        elif kind == "rating" and nv.get("value"):
            lines.append(f'Rating {name}: {nv["value"]}/{block.get("stars") or 5}')
            handled = True
        elif kind == "toggle" and nv.get("value"):
            lines.append(f'Toggle {name}: {"on" if nv["value"] == "true" else "off"}')
            handled = True

    if not handled:
        was_rest = {k: v for k, v in _meaningful_state(kind, was_raw).items() if k not in ("width", "collapsed", "note")}
        now_rest = {k: v for k, v in _meaningful_state(kind, now_raw).items() if k not in ("width", "collapsed", "note")}
        if now_rest != was_rest:
            lines.append(f"Updated interaction state in {name}")
        elif old_block is not None and old_block != block and kind != "calculator":
            lines.append(f"Edited block content in {name}")
    return lines


def meaningful_canvas(canvas):
    """Return a normalized canvas dict with view-only interaction keys stripped for diff detection."""
    if not isinstance(canvas, dict):
        return canvas
    blocks = [b for b in (canvas.get("blocks") or []) if isinstance(b, dict)]
    kind_by_id = {b["id"]: b.get("type", "") for b in blocks if b.get("id")}
    raw_state = canvas.get("state") if isinstance(canvas.get("state"), dict) else {}
    cleaned_state = {}
    for bid, entry in raw_state.items():
        if bid not in kind_by_id:
            continue
        cleaned = _meaningful_state(kind_by_id[bid], entry)
        if cleaned:
            cleaned_state[bid] = cleaned
    result = {k: v for k, v in canvas.items() if k != "state"}
    if cleaned_state:
        result["state"] = cleaned_state
    return result


def changed_block_ids(original, current):
    """Block ids whose content or non-view state differs between *original* and *current*."""
    if not isinstance(original, dict) or not isinstance(current, dict):
        return []
    old_blocks = {b.get("id"): b for b in (original.get("blocks") or []) if isinstance(b, dict) and b.get("id")}
    old_state = original.get("state") if isinstance(original.get("state"), dict) else {}
    new_state = current.get("state") if isinstance(current.get("state"), dict) else {}
    changed = []
    for block in current.get("blocks") or []:
        if not isinstance(block, dict) or not block.get("id"):
            continue
        bid = block["id"]
        kind = block.get("type", "")
        prev = old_blocks.get(bid)
        if prev is None or prev != block or _meaningful_state(kind, old_state.get(bid)) != _meaningful_state(kind, new_state.get(bid)):
            changed.append(bid)
    return changed


def describe_changes(original, current, *, max_lines=12, max_chars=1200):
    """Return bounded, concise plain-English lines summarizing what changed between two canvases."""
    if not isinstance(original, dict) or not isinstance(current, dict):
        return []
    lines = []
    if original.get("title") != current.get("title") and current.get("title"):
        lines.append(f'Renamed canvas to "{_clip(current["title"], 80)}"')
    if (original.get("description") or "") != (current.get("description") or ""):
        lines.append("Updated canvas description")

    old_list = [b for b in (original.get("blocks") or []) if isinstance(b, dict)]
    new_list = [b for b in (current.get("blocks") or []) if isinstance(b, dict)]
    old_by_id = {b["id"]: b for b in old_list if b.get("id")}
    new_by_id = {b["id"]: b for b in new_list if b.get("id")}
    old_ids = [b["id"] for b in old_list if b.get("id")]
    new_ids = [b["id"] for b in new_list if b.get("id")]

    removed = [bid for bid in old_ids if bid not in new_by_id]
    added = [bid for bid in new_ids if bid not in old_by_id]
    if removed:
        lines.append(f"Removed blocks: {', '.join(removed[:6])}")
    if added:
        lines.append(f"Added blocks: {', '.join(added[:6])}")
    if not removed and not added and old_ids != new_ids:
        lines.append(f"Reordered blocks: {' -> '.join(new_ids[:10])}")

    old_state = original.get("state") if isinstance(original.get("state"), dict) else {}
    new_state = current.get("state") if isinstance(current.get("state"), dict) else {}
    for block in new_list:
        bid = block.get("id")
        if not bid or bid not in old_by_id:
            continue
        prev = old_by_id[bid]
        if prev == block and compact_interaction(old_state.get(bid)) == compact_interaction(new_state.get(bid)):
            continue
        lines.extend(_describe_block(prev, block, old_state.get(bid), new_state.get(bid)))

    bounded = []
    total = 0
    for line in lines:
        if len(bounded) >= max_lines or total + len(line) + 3 > max_chars:
            remaining = len(lines) - len(bounded)
            if remaining > 0:
                bounded.append(f"... and {remaining} more change(s)")
            break
        bounded.append(line)
        total += len(line) + 3
    return bounded
