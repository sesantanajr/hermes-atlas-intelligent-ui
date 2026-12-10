---
name: canvas
description: "77-block interactive UI canvases (charts, cards, maps, boards, Gantt, forms, quizzes) when visual exploration beats prose."
version: 1.3.0
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

Use `atlas_render` when visual curation, comparison, rankings, planning, dashboards, or interactive forms beat prose. Skip for short answers or plain code.

## Fast Workflow

1. **1–2 searches max (`web_pesquisar` or `pesquisa_profunda(..., modo="rapido")`)**, then `atlas_render` once (**never scrape 10+ pages**; official posters auto-resolve inline when `image_url` is omitted).
2. **Core 16 shapes below render directly** without `atlas_components`. For the remaining 32 shapes (`gantt`, `matrix`, `tree`, `budget_planner`, `calculator`, `quiz`, `map`, `places`, `dashboard`, etc.) open `skill_view(name="atlas-intelligent-ui:canvas", file_path="references/shapes.md")` or call `atlas_components(types=[...])`.
3. **Follow `present`:** `file` → `MEDIA:...` alone; `directive` → `::atlas{id="..." rev="1"}` alone; `text` → short 1–2 sentence takeaway (**never repeat the canvas title or list items in prose**).

## Composition & Updates

- **Lists/curations:** 1 clean `collection` (`metadata`, `score`, `source`).
- **Dashboards/plans:** compose **3–5 complementary blocks** (`state: {"b1": {"width": "half"}}`), never a lone `table`.
- **Updates:** `atlas_update(id, expected_revision, operations)` (`patch_block`, `add_block`, `replace_block`, `remove_block`, `set`, `set_sources`, `set_state`). Preserve user edits.
- **Illustrations:** `coast|orbit|rain|dining|cinema|horror|scifi|music|book|tech|cloud|security|finance|shopping|travel|health`.

## Core 16 Inline Shapes (each needs `type`, `id`, `title`)

```text
callout: {body, tone?: "neutral"|"info"|"success"|"warning"}
metric: {value, detail?}
gauge: {value: num, min?: num, max?: num, unit?}
progress: {completed: num, total: num, unit?}
collection: {items: [{id, title, description?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, image_url?, illustration?}]}
comparison: {options: [{name, description, features: [str]}]}
tabs: {items: [{id, title, body, points?: [str]}]}
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
steps_list: {steps: [{id, title, body}]}
table: {columns: [str], rows: [[str]]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
ranking|donut|pie|treemap|funnel: {items: [{label, value}], unit?}
kanban: {columns: [{id, label}], tasks: [{id, label, column}]}
calendar: {events: [{id, label, date: "YYYY-MM-DD", end?, time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
form: {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
```

## Example

```json
{"canvas": {"title": "Films 2026", "blocks": [
  {"type": "collection", "id": "p", "title": "Top", "items": [{"id": "f1", "title": "Hail Mary", "score": 95, "illustration": "scifi"}]}
]}}
```
