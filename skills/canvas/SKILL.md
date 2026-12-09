---
name: canvas
description: "Build rich multi-block Atlas canvases (77 block types: collections, comparisons, rankings, charts, tabs, boards, Gantt, calendars, matrices, maps, calculators) when exploration beats prose."
version: 1.2.1
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_render` when visual curation, comparison, rankings, planning, filtering, ticking, calculating, or forms beat prose. Skip for short replies or code.

## Fast workflow

1. **1-3 searches max**, then call `atlas_render` once (never scrape 10+ pages one by one).
2. **Render directly for blocks below** — do **not** call `atlas_components` for them.
3. **Call `atlas_components(types=[...])` (up to 6)** for the 39 specialized types below.
4. **Follow `present`:** `file` → `MEDIA:...` alone; `directive` → `::atlas{id="..." rev="1"}` alone; `text` → summary only (`atlas_export` if asked). Add 1-2 short sentences; **no heading repeating canvas title** or canvas content.

## Composition variety (NEVER a lone `table` or generic `metric+table+checklist`)

Compose **3-6 complementary block types**; pair compact blocks via `state: {"b1": {"width": "half"}, "b2": {"width": "half"}}` (`metric` is auto-half):

- **Curations/picks** (movies, tools, products): `callout`/`metric` + `collection` (`score`, `metadata`, `source`, `illustration`) or `comparison` + `ranking`/`radar`/`donut` + `tabs` + `cards` (`prompt`).
- **Analytics/FinOps**: `metric`/`gauge` + `series`/`waterfall`/`treemap`/`funnel` + `budget_planner`/`calculator` + `table`.
- **Projects/ops**: `metric`/`progress` + `gantt`/`kanban`/`calendar`/`timeline` + `matrix`/`tree` + `checklist_group`/`steps_list`.
- **Study/places**: `callout` + `comparison`/`tabs`/`accordion` + `flashcards`/`quiz`/`glossary` or `map`/`places`/`route`.

## Updating & rules

- Edit via `atlas_update(id, expected_revision, operations)` (`patch_block` `patch`/`append`, `add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`). Answer from `[Atlas]` summaries when sufficient; call `atlas_get(id, view="outline")` or `blocks=[...]` only when JSON is needed. Preserve user edits.
- JSON only (no HTML/CSS/JS), user's language, dates `YYYY-MM-DD`, ids `[A-Za-z0-9_-]`. Cite `sources: [{title, url}]`; label sample data. Offline media: `illustration: "coast"|"orbit"|"rain"|"dining"` (`collection`), `"camera"` (`diagram`), `src: "atlas:camera"|"atlas:cinema"` (`image`/`gallery`), `"atlas:focus"` (`video`), `"atlas:tone"` (`audio`).

## 38 inline shapes (each needs `type`, `id`, `title`)

```text
text: {text}
callout: {body, tone?: "neutral"|"info"|"success"|"warning"}
badges: {items: [{label, tone?: "neutral"|"info"|"success"|"warning"}]}
facts: {entries: [{label, value}]}
quote: {quote, attribution, url?}
markdown: {body}
metric: {value, detail?}
gauge: {value: num, min?: num, max?: num, unit?}
progress: {completed: num, total: num, unit?}
collection: {items: [{id, title, description?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, illustration?}]}
comparison: {options: [{name, description, features: [str]}]} # 2..4
cards: {items: [{id, title, body, prompt?}]}
tabs: {items: [{id, title, body, points?: [str]}]} # 2..10
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
accordion: {items: [{id, title, body}]}
columns: {columns: [{id, title, body}]} # 2..3
steps_list: {steps: [{id, title, body}]}
table: {columns: [str], rows: [[str]]}
checklist: {items: [str]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
chart: {points: [{label, value}], unit?}
ranking|donut|pie|treemap|funnel: {items: [{label, value}], unit?} # funnel non-increasing
waterfall: {items: [{label, value}], start?: num, unit?}
radar: {axes: [{label, value, max}]} # 3..12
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
places: {places: [{id, label, lat, lon, address, category, detail?}]}
```

**Other 39 types (`atlas_components(types=[...])`):** `heading`, `equation`, `article`, `carousel`, `short_answer`, `long_answer`, `number_input`, `date_picker`, `date_range`, `single_choice`, `multi_choice`, `toggle`, `slider`, `rating`, `segmented`, `poll`, `timer`, `scatter`, `bubble`, `heatmap`, `histogram`, `sparkline`, `image`, `gallery`, `video`, `audio`, `diagram`, `route`, `product`, `entity`, `bibliography`, `glossary`, `document`, `code`, `decision_tree`.

## Example

```json
{"canvas": {"title": "Lisbon weekend (sample)", "state": {"picks": {"width": "half"}, "mix": {"width": "half"}}, "blocks": [
  {"type": "metric", "id": "total", "title": "Spend", "value": "€ 410", "detail": "2 nights"},
  {"type": "collection", "id": "picks", "title": "Areas", "items": [{"id": "pr", "title": "Príncipe Real", "score": 94, "metadata": {"Vibe": "Calm"}, "illustration": "coast"}]},
  {"type": "donut", "id": "mix", "title": "Mix", "unit": "€", "items": [{"label": "Stay", "value": 240}, {"label": "Food", "value": 170}]},
  {"type": "cards", "id": "next", "title": "Next", "items": [{"id": "c1", "title": "Route", "body": "2-day walk.", "prompt": "Add 2-day route"}]}
]}}
```
