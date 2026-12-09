---
name: canvas
description: "77-block interactive UI canvases (charts, cards, maps, boards, Gantt, forms, quizzes) when visual exploration beats prose."
version: 1.2.5
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_render` when visual curation, comparison, rankings, planning, filtering, calculating, or forms beat prose. Skip for short replies or code.

## Workflow

1. **1-3 searches max**, then `atlas_render` once (**never scrape 10+ pages**; official posters auto-resolve).
2. **Render the 48 blocks below directly** — do **not** call `atlas_components` for them.
3. **Call `atlas_components(types=[...])` or `q=...`** for the other 29 types (returns inline `shape` in 1 step).
4. **Follow `present`:** `file` → `MEDIA:...` alone; `directive` → `::atlas{id="..." rev="1"}` alone; `text` → summary (`atlas_export` if asked). Add 1-2 short sentences; **no heading repeating canvas title** or content.

## Variety (NEVER a lone `table` or generic `metric+table+checklist`)

Compose **3-6 complementary block types**; pair via `state: {"b1": {"width": "half"}, "b2": {"width": "half"}}`:

- **Curations:** `callout`/`metric` + `collection` (`score`, `metadata` e.g. `Gênero`/`Onde assistir`, `source`, `image_url`) + `comparison`/`entity`/`product` + `ranking`/`radar`/`donut` + `tabs`/`cards` (`prompt`).
- **Analytics:** `metric`/`gauge` + `series`/`waterfall`/`treemap`/`funnel`/`scatter`/`histogram` + `budget_planner`/`calculator` + `table`.
- **Projects:** `metric`/`progress` + `gantt`/`kanban`/`calendar`/`timeline` + `matrix`/`tree` + `checklist_group`/`steps_list`.
- **Study/places:** `callout` + `comparison`/`tabs`/`accordion` + `flashcards`/`quiz`/`poll`/`glossary` or `map`/`places`/`route`.

## Updating & rules

- Edit via `atlas_update(id, expected_revision, operations)` (`patch_block` `patch`/`append`, `add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`). Check `[Atlas]` summaries first; `atlas_get(id, view="outline")` or `blocks=[...]` only when needed. Preserve user edits.
- JSON only, user's language, dates `YYYY-MM-DD`, ids `[A-Za-z0-9_-]`, cite `sources: [{title, url}]`, label sample data.
- **Thumbnails:** `collection`/`entity` auto-resolve real posters when `image_url` is omitted; or pass `image_url: "https://..."` / `illustration`: `coast|orbit|rain|dining|cinema|horror|scifi|music|book|tech|cloud|security|finance|shopping|travel|health`. Offline: `camera`, `atlas:camera|atlas:cinema`, `atlas:focus`, `atlas:tone`.

## 48 inline shapes (each needs `type`, `id`, `title`)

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
collection: {items: [{id, title, description?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, image_url?, illustration?}]}
entity: {name, category, summary, attributes?: [{label, value}], url?}
product: {description, currency: "BRL"|"EUR"|"USD"|"GBP", variants: [{id, label, price_cents: int, available?: bool}], source_url?}
glossary: {entries: [{term, definition}]}
bibliography: {entries: [{title, author?, locator?, url}]}
comparison: {options: [{name, description, features: [str]}]}
cards: {items: [{id, title, body, prompt?}]}
tabs: {items: [{id, title, body, points?: [str]}]}
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
accordion: {items: [{id, title, body}]}
columns: {columns: [{id, title, body}]}
steps_list: {steps: [{id, title, body}]}
table: {columns: [str], rows: [[str]]}
checklist: {items: [str]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
chart: {points: [{label, value}], unit?}
ranking|donut|pie|treemap|funnel: {items: [{label, value}], unit?}
waterfall: {items: [{label, value}], start?: num, unit?}
radar: {axes: [{label, value, max}]}
scatter: {x_label, y_label, points: [{label, x, y}]}
bubble: {x_label, y_label, points: [{label, x, y, size}]}
histogram: {samples: [num], bins?: 1..24, unit?}
dashboard: {breakdown_label, unit?, periods: [{id, label, metrics: [{label, value: num|null, unit?}], breakdown: [{label, value}]}]}
gantt: {tasks: [{id, label, start: "YYYY-MM-DD", end?, progress?: 0..100, group?, owner?, milestone?: bool, depends_on?: [id]}], today?}
calendar: {events: [{id, label, date: "YYYY-MM-DD", end?, time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
matrix: {x_axis, y_axis, quadrants: [{id, label, hint?}], items: [{id, label, quadrant, detail?}]}
tree: {nodes: [{id, label, parent?: id|null, detail?, tone?}]}
kanban: {columns: [{id, label}], tasks: [{id, label, column}]}
budget_planner: {currency: "BRL"|"EUR"|"USD"|"GBP", limit_cents: int, items: [{id, label, price_cents: int, quantity?: int}]}
calculator: {operation: "sum"|"product"|"split"|"compound", inputs: [{label, value, min, max, step}], unit?}
form: {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
quiz: {question, options: [{id, label, detail?}], answer_id, explanation}
poll: {options: [{id, label, detail?}]}
flashcards: {items: [{id, question, answer}]}
image: {photo: {src, alt, caption?}}
gallery: {photos: [{src, alt, caption?}]}
map: {pins: [{id, label, lat, lon, detail?}]}
places: {places: [{id, label, lat, lon, address, category, detail?}]}
```

**Other 29:** `heading`, `equation`, `article`, `carousel`, `short_answer`, `long_answer`, `number_input`, `date_picker`, `date_range`, `single_choice`, `multi_choice`, `toggle`, `slider`, `rating`, `segmented`, `timer`, `heatmap`, `sparkline`, `video`, `audio`, `diagram`, `route`, `document`, `code`, `decision_tree`.

## Example

```json
{"canvas": {"title": "Films 2026 (sample)", "blocks": [
  {"type": "collection", "id": "p", "title": "Top", "items": [{"id": "f1", "title": "Hail Mary", "score": 95, "illustration": "scifi"}]},
  {"type": "donut", "id": "m", "title": "Mix", "items": [{"label": "Sci-Fi", "value": 4}, {"label": "Drama", "value": 6}]}
]}}
```
