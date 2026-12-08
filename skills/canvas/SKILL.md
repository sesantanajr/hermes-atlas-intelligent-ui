---
name: canvas
description: "Build interactive Atlas canvases (charts, tables, forms, checklists, Gantt, calendars, matrices, trees, maps, boards, calculators) when exploration beats prose."
version: 1.3.0
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_ui_render` for validated JSON blocks when exploration, comparison, planning, filtering, ticking, calculating, or forms beat prose. Skip for short factual replies or code snippets.

## Workflow (minimize tool calls)

1. **Render directly for common blocks.** Use the shapes below and call `atlas_ui_render` immediately — do **not** call `atlas_ui_components` for blocks listed here.
2. **Look up specialized blocks only when needed.** Call `atlas_ui_components(types=[...])` (up to 6) for the other 38 specialized types, or `atlas_ui_components(q=...)` / `atlas_ui_components()` to browse all 77.
3. **Follow `present` in the tool result:**
   - `show: "file"`: end with the `media` line alone (`MEDIA:/...html`).
   - `show: "directive"`: write the `directive` line alone (`::atlas{id="..." rev="1"}`), no code formatting or extra text on that line.
   - `show: "text"`: omit `::atlas` and `MEDIA:`; summarize concisely. Call `atlas_ui_export(format="html")` only if asked.
   - Add 1-2 short sentences; never repeat canvas content in prose.
4. **On validation errors**, fix directly using the shape included in the error — no extra `atlas_ui_components` call.

## Updating & reading user changes

- Never rebuild to edit part of a canvas. Call `atlas_ui_update(id, expected_revision, operations)` with `patch_block` (`id`, `patch` and/or `append` — preferred for small edits or appending rows/items/tasks), `add_block`, `replace_block`, `remove_block`, `move_block`, `set` (`title`/`description`), `set_sources`, or `set_state`.
- When `[Atlas]` summarizes user changes, answer directly from that summary if sufficient. Call `atlas_ui_get(id, view="outline")` or `atlas_ui_get(id, blocks=[...])` only when you need block JSON to edit.
- Preserve user edits (`checked`, `cells`, `added_rows`, `progress`, `note`, `width`, `collapsed`, form answers, moved cards). On stale `expected_revision`, read latest and retry.
- In framing chat apps (Atlas portal), user edits may arrive as messages starting with "Atualizei o canvas" / "I updated the canvas".

## Rules

- Declarative JSON only (no HTML/script/CSS). Write in the user's language.
- Numbers are JSON numbers (`metric.value`, `facts`, `table.rows`, `collection.metadata` also accept numbers). Dates: `YYYY-MM-DD`.
- Media needs credential-free HTTPS URLs (never invent URLs) or offline placeholders: `illustration: "coast"|"orbit"|"rain"|"dining"` (`collection`), `illustration: "camera"` (`diagram`), `src: "atlas:camera"|"atlas:cinema"` (`image`/`gallery`), `src: "atlas:focus"` (`video`), `src: "atlas:tone"` (`audio`).
- Label sample data in title/description; cite real facts in `sources: [{title, url}]`.
- Prefer 4-8 focused blocks (max 32, 256 KB). Ids: `[A-Za-z0-9_-]`, unique per canvas.

## Common block shapes (call `atlas_ui_render` directly)

Every block requires `type`, `id`, `title`:

```text
text: {text}
metric: {value, detail?}
callout: {body, tone?: "neutral"|"info"|"success"|"warning"}
facts: {entries: [{label, value}]}
markdown: {body}
tabs: {items: [{id, title, body, points?: [str]}]} # 2..10
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
accordion: {items: [{id, title, body}]}
steps_list: {steps: [{id, title, body}]}
cards: {items: [{id, title, body, prompt?}]}
table: {columns: [str], rows: [[str]]}
comparison: {options: [{name, description, features: [str]}]} # 2..4
collection: {items: [{id, title, description?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, illustration?}]}
checklist: {items: [str]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
chart: {points: [{label, value}], unit?}
donut|pie|treemap|funnel|ranking: {items: [{label, value}], unit?} # funnel non-increasing
waterfall: {items: [{label, value}], start?: num, unit?}
radar: {axes: [{label, value, max}]} # 3..12
gauge: {min?: num, max?: num, value: num, unit?}
progress: {completed: num, total: num, unit?}
dashboard: {breakdown_label, unit?, periods: [{id, label, metrics: [{label, value: num|null, unit?}], breakdown: [{label, value}]}]} # >=2
gantt: {tasks: [{id, label, start: "YYYY-MM-DD", end?, progress?: 0..100, group?, owner?, milestone?: bool, depends_on?: [id]}], today?}
calendar: {events: [{id, label, date: "YYYY-MM-DD", end?, time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
matrix: {x_axis, y_axis, quadrants: [{id, label, hint?}] (4), items: [{id, label, quadrant, detail?}]}
tree: {nodes: [{id, label, parent?: id|null, detail?, tone?}]} # 1 root (parent: null)
kanban: {columns: [{id, label}] (2..8), tasks: [{id, label, column}]}
budget_planner: {currency: "BRL"|"EUR"|"USD"|"GBP", limit_cents: int, items: [{id, label, price_cents: int, quantity?: int}]}
calculator: {operation: "sum"|"product"|"split"|"compound", inputs: [{label, value, min, max, step}], unit?}
form: {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
quiz: {question, options: [{id, label, detail?}], answer_id, explanation}
flashcards: {items: [{id, question, answer}]}
map: {pins: [{id, label, lat, lon, detail?}]}
route: {items: [{id, title, body, lat, lon}]} # >=2 stops
```

## Example

```json
{"canvas": {
  "title": "Weekend in Lisbon (example budget)",
  "description": "Adjust quantities; the balance updates live.",
  "blocks": [
    {"type": "metric", "id": "total", "title": "Planned spend", "value": "€ 410", "detail": "2 people, 2 nights"},
    {"type": "budget_planner", "id": "budget", "title": "Budget", "currency": "EUR", "limit_cents": 50000,
     "items": [
       {"id": "hotel", "label": "Hotel night", "price_cents": 12000, "quantity": 2},
       {"id": "food", "label": "Dinner for two", "price_cents": 6000, "quantity": 2},
       {"id": "tram", "label": "Day pass", "price_cents": 700, "quantity": 4}
     ]},
    {"type": "checklist", "id": "todo", "title": "Before you go", "items": ["Book the hotel", "Buy tram passes"]}
  ]
}}
```
