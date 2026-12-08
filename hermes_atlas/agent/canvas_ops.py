"""Validation and editing of canvases on behalf of the agent.

Kept apart from the tool handlers so the same rules serve the API and the tests. The schema
models are imported here, on first use, never when the plugin registers.
"""
import copy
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
            lines.append(f"{where}: unknown block type '{tag}'. Call atlas_ui_components to list the types.")
        elif kind == "union_tag_not_found":
            lines.append(f"{where}: every block needs a 'type'.")
        elif kind == "extra_forbidden":
            hint = _valid_fields_hint(loc)
            lines.append(f"{where}: this field does not exist for the block type." + (hint or " Check atlas_ui_components(type)."))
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


def validate(data):
    """Return a validated ``Canvas`` or raise :class:`CanvasError` listing what to fix."""
    from pydantic import ValidationError

    from ..schema.canvas import Canvas
    if not isinstance(data, dict):
        raise CanvasError("`canvas` must be an object with `title` and `blocks`.")
    try:
        return Canvas.model_validate({"schema_version": CANVAS_SCHEMA_VERSION, **data})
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
    """Apply ``atlas_ui_update`` operations to stored canvas JSON and return the edited copy (unvalidated)."""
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
