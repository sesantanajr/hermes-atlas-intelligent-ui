---
name: canvas
description: "77-block interactive UI canvases (charts, cards, maps, boards, Gantt, forms, quizzes) when visual exploration beats prose."
version: 1.7.0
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
{"canvas": {"title": "Melhores filmes de 2026", "blocks": [
  {"type": "table", "id": "rank", "title": "Ranking 2026", "columns": ["#", "Filme", "Gênero", "Onde assistir"], "rows": [["1º", "A Odisseia", "Épico", "Cinemas / VOD"], ["2º", "Devoradores de Estrelas", "Ficção científica", "Prime Video"]]},
  {"type": "collection", "id": "top", "title": "Os que mais recomendo", "items": [{"id": "f1", "title": "A Odisseia", "badge": "Cinemas", "description": "Épico de Christopher Nolan sobre o retorno de Odisseu.", "highlight": "Destaque: direção grandiosa em IMAX 70mm.", "metadata": {"Gênero": "Épico / Aventura", "Título original": "The Odyssey"}, "score": 94}]}
], "sources": [{"title": "BFI Sight and Sound", "url": "https://www.bfi.org.uk"}]}}
```
