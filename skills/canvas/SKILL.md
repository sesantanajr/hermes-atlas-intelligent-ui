---
name: canvas
description: "77-block interactive UI canvases (charts, cards, maps, boards, Gantt, forms, quizzes) when visual exploration beats prose."
version: 1.4.0
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_render` when visual curation, rankings, comparisons, planning, dashboards, or interactive controls beat prose. Skip for short Q&A or raw code.

## Language

Write every piece of canvas copy in the language the person is speaking: title, subtitle, column headings, labels, descriptions, highlights and badges. The example below shows shape, not wording. Do not copy Portuguese text into a canvas for someone who wrote in English.

## Fast Workflow

1. **1–2 live searches max** (`web_pesquisar` or `pesquisa_profunda(..., modo="rapido")`) for 2025/2026+ releases, rankings, prices, or streaming availability — **never answer recent facts from memory and never scrape 10+ pages**. Official posters & covers auto-resolve inline server-side when `image_url` is omitted.
2. **Core 20 shapes below render directly — do **not** call `atlas_components`** for them. For any of the full 77 block shapes (`gantt`, `matrix`, `tree`, `budget_planner`, `calculator`, `quiz`, `map`, `places`, `dashboard`, `decision_tree`, `heatmap`, etc.) open `skill_view(name="atlas-intelligent-ui:canvas", file_path="references/shapes.md")` or call `atlas_components(types=[...])`.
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

```json
{"canvas": {"title": "Best films of 2026", "blocks": [
  {"type": "table", "id": "rank", "title": "2026 ranking", "columns": ["#", "Film", "Genre", "Where to watch"], "rows": [["1", "The Odyssey", "Epic", "Cinemas / VOD"], ["2", "Star Devourers", "Science fiction", "Prime Video"]]},
  {"type": "collection", "id": "top", "title": "My top picks", "items": [{"id": "f1", "title": "The Odyssey", "badge": "Cinemas", "description": "Christopher Nolan's epic about Odysseus's return.", "highlight": "Highlight: grand direction in IMAX 70mm.", "metadata": {"Genre": "Epic / Adventure", "Original title": "The Odyssey"}, "score": 94}]}
], "sources": [{"title": "BFI Sight and Sound", "url": "https://www.bfi.org.uk"}]}}
```
