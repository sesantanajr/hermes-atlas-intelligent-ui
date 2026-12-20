---
name: canvas
description: "80-block interactive UI canvases (charts, cards, maps, boards, Gantt, forms, quizzes) when visual exploration beats prose."
version: 2.0.0
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_render` when visual curation, rankings, comparisons, planning, dashboards, or interactive controls beat prose. Skip for short Q&A or raw code.

## Fast Workflow

Use atlas_components(format="plan", q="short task") for up to three field signatures, or supply types for up to six. Use format="index" to browse names. Ask for examples only for unfamiliar blocks.
Read unsaved edits with atlas_get(id, view="changes") before loading specific blocks. A saved revision with refresh_required=true is already committed. Refresh the workspace instead of retrying the save.
Reuse verified facts already in the conversation. If current data is missing and the user permits research, fetch it once.

1. Use the person's language for all titles, labels, descriptions and captions. Never invent data, scores or sources. Respect offline requests. Use the host's available search tools only when needed.
2. For known shapes do **not** call `atlas_components`. For the 80 shapes see references/shapes.md or atlas_components. Use pivot for repeated row/column observations, dumbbell for paired measurements, scorecard for weighted trade-offs. Show all assumptions.
3. **Follow `present`:** `file` → `MEDIA:...` alone; `directive` → `::atlas{id="..." rev="1"}` alone; `text` → short 1–2 sentence editorial lead (**never repeat the canvas title or list items in prose**).

## Composition & Updates

- **Curations & rankings (films, series, books, games, products, places):** compose a complete **2–4 block editorial canvas**: (a) full overview `table` (`#`, title, genre/category, platform/where to find), (b) editorial `collection` showcase of top recommendations (`description`, `highlight` callout, `badge`, `metadata` with original title/director, `score`, `source`), plus optional `callout` note and `sources` citations.
- **Dashboards, comparisons & plans:** compose **3–6 complementary blocks** (`state: {"b1": {"width": "half"}}`), **never a lone `table`**.
- **Updates:** `atlas_update(id, expected_revision, operations)` preferring `patch_block` (`add_block`, `replace_block`, `remove_block`, `set`, `set_sources`, `set_state`). Preserve user edits.
- **Illustrations:** `coast|orbit|rain|dining|cinema|horror|scifi|music|book|tech|cloud|security|finance|shopping|travel|health`.

## Core 20 Inline Shapes (each needs `type`, `id`, `title`)

```text
callout: {body, tone?: "neutral"|"info"|"success"|"warning"}
metric: {value, detail?}
facts: {entries: [{label, value}]}
gauge: {value: num, min?: num, max?: num, unit?}
progress: {completed: num, total: num, unit?}
collection: {items: [{id, title, description?, highlight?, badge?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, image_url?, illustration?}]}
comparison: {options: [{name, description, features: [str]}]}
cards: {items: [{id, title, body, prompt?}]}
tabs: {items: [{id, title, body, points?: [str]}]}
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
steps_list: {steps: [{id, title, body}]}
table: {columns: [str], rows: [[str]]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
ranking|donut|pie|treemap|funnel: {items: [{label, value}], unit?}
waterfall: {items: [{label, value}], start?: num, unit?}
radar: {axes: [{label, value, max}]}
kanban: {columns: [{id, label}], tasks: [{id, label, column}]}
calendar: {events: [{id, label, date: "YYYY-MM-DD", end?, time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
form: {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
```

## Example

Use the data supplied by the person. This example uses illustrative units.

```json
{"canvas":{"title":"Studio hours","blocks":[
  {"id":"hours","type":"pivot","title":"Hours by team","unit":"h","entries":[{"row":"A","column":"Mon","value":5},{"row":"B","column":"Mon","value":3}]},
  {"id":"change","type":"dumbbell","title":"Time per delivery","unit":"h","before_label":"May","after_label":"June","items":[{"label":"A","before":5,"after":3},{"label":"B","before":4,"after":6}]}
]}}
```
