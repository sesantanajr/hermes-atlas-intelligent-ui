---
name: canvas
description: "Answer with an interactive Atlas canvas (charts, tables, forms, checklists, Gantt charts, calendars, priority matrices, trees, maps, boards, calculators) when a reply is easier to explore than to read. Covers when to use one, how to build, show and update it."
version: 1.2.1
author: sesantanajr
license: MIT
metadata:
  hermes:
    tags: [UI, Canvas, Charts, Forms, Visualization]
---

# Atlas canvases

An Atlas canvas is a small interactive page made of validated blocks. You describe it as JSON
with the `atlas_ui_render` tool; Hermes Atlas draws it for the user and keeps it in their library.
The user can tick, sort, filter, fill in and adjust it, and you can read what they did.

## When a canvas helps

Use one when the user will *do* something with the answer, or when the shape of the data matters:

- comparing options, products, plans or prices
- numbers over time or by category, dashboards, rankings
- plans, itineraries, checklists, kanban boards, step-by-step guides
- schedules and projects (`gantt`), dates and deadlines (`calendar`), priorities and risks
  (`matrix`), org charts and breakdowns (`tree`)
- study material: flashcards, quizzes, timelines, glossaries
- anything to fill in or adjust: forms, budgets, calculators, polls
- places and routes on a map

Do not use one for a short factual answer, a single paragraph, or code the user will copy.
A canvas complements your reply; it does not replace a direct answer to a direct question.

## Workflow

1. **Choose blocks.** `atlas_ui_components()` lists the 77 block types by category with a one-line
   purpose each. Skip this when you already know the types you need.
2. **Read their schemas.** `atlas_ui_components(types=["series", "table"])` returns the exact JSON
   schema and a working example for up to six types. Do this once per type in a conversation;
   field names differ between blocks and unknown fields are rejected.
3. **Build it.** `atlas_ui_render(canvas={title, description, blocks, sources})`. Every block needs
   `type`, `id` and `title`. Use short stable ids such as `budget` or `day-2`.
4. **Show it.** The result has `show` and `present`. Follow `present`:
   - `show: "file"`: end your reply with the `media` line by itself, for example
     `MEDIA:/home/me/.hermes/plugin-data/atlas-intelligent-ui/exports/trip-1f0c3a-v1.html`. Hermes
     Desktop draws the live canvas there; other apps receive the page as a file. Copy the line
     exactly. Add a sentence or two of guidance and stop; do not restate the canvas in prose.
   - `show: "directive"`: write the `directive` line by itself in your reply, for example
     `::atlas{id="canvas-1f0c" rev="1"}`. The user's app replaces it with the live canvas
     (Hermes Desktop with the Atlas extension, the Atlas chat, and chat apps such as the Atlas
     portal). Never wrap it in code formatting or put text on the same line.
   - `show: "text"`: this chat cannot draw canvases (terminal, WhatsApp, Telegram). Do not write
     the `::atlas` line. Give the essential content in plain text and mention it is saved in the
     Atlas library. If the user wants the interactive page, call `atlas_ui_export` (format `html`)
     and send its `media` line: it arrives as a page that opens in the phone's browser.
   - `show: "either"`: the surface is unknown; `present` says what to write in each case.
5. **If validation fails**, the error names the block and field. Fix that and call again;
   do not fall back to a plain-text table unless the user asks.

## Updating a canvas

Never rebuild a canvas to change part of it.

1. `atlas_ui_get(id)` returns the latest revision and the user's current state.
2. `atlas_ui_update(id, expected_revision, operations)` with one or more of:
   `add_block`, `replace_block`, `remove_block`, `move_block`, `set` (title or description),
   `set_sources`, `set_state`.

A stale `expected_revision` is refused. That means the user changed the canvas: read it again.

## What the user did

- `atlas_ui_get` returns `state` per block: ticked items, form answers, chosen options, edited
  text, moved cards, personal block notes (`note`), rows appended to tables (`added_rows`) and
  task progress adjusted on Gantt schedules (`progress`). `unsaved_user_changes` means they are
  still working on it.
- The user can rearrange and annotate a canvas: block order (the `blocks` list), `width` (`half`
  or `full`), `collapsed` and `note` in a block's state, table cells edited in `cells`
  (`"<row>:<column>"` over the original rows) plus `added_rows`, and `progress` (`{taskId: 0..100}`)
  on `gantt` blocks. Respect those annotations, rows, progress values and layout when you update
  the canvas.
- In chat apps without a server-side draft (the Atlas portal), the user sends their changes as a
  message that starts with "Atualizei o canvas" / "I updated the canvas" and lists them. Treat
  that list as the current state, and update the canvas with `atlas_ui_update` if they ask.
- A line starting with `[Atlas]` in a user message tells you they changed a canvas you made.
  Read it with `atlas_ui_get` before you talk about it.
- When the user submits a form or picks cards, their choice arrives as a normal message.

## Rules that keep a canvas valid

- Blocks are declarative JSON. There is no HTML, script, formula language or custom styling.
- Numbers are JSON numbers, not strings (though `metric.value`, `facts`, `table.rows` and
  `collection` metadata coerce plain numbers cleanly). Dates are `YYYY-MM-DD`.
- Images, audio and video need HTTPS URLs without credentials; never invent a URL. Built-in offline
  placeholders are available when no URL exists: `illustration: "coast"|"orbit"|"rain"|"dining"` on
  `collection` items, `illustration: "camera"` on `diagram`, `src: "atlas:camera"|"atlas:cinema"` on
  `image`/`gallery`, `src: "atlas:focus"` on `video`, and `src: "atlas:tone"` on `audio`.
- Label made-up data as an example in the title or description. Put real sources in `sources`
  as `{title, url}`.
- Up to 32 blocks and 256 KB per canvas. Prefer four to eight focused blocks.
- Ids use letters, digits, `_` and `-`, and are unique within the canvas.
- Write titles and text in the user's language.

## Frequently used blocks

| Need | Block types |
|---|---|
| Headline numbers | `metric`, `dashboard`, `progress`, `gauge` |
| Trends and comparisons | `series`, `chart`, `ranking`, `waterfall`, `radar` |
| Parts of a whole | `donut`, `pie`, `treemap`, `funnel` |
| Tabular detail | `table`, `collection`, `comparison`, `facts` |
| Plans and tracking | `checklist`, `checklist_group`, `steps_list`, `timeline`, `kanban`, `gantt`, `calendar` |
| Priorities and structure | `matrix` (2x2: urgency x importance, effort x impact, risk), `tree` (org chart, mind map, breakdown) |
| Input from the user | `form`, `single_choice`, `multi_choice`, `slider`, `date_range`, `budget_planner`, `calculator` |
| Learning | `flashcards`, `quiz`, `glossary`, `tabs`, `accordion` |
| Places | `map`, `route`, `places` |
| Narrative | `heading`, `markdown`, `callout`, `article`, `quote` |

## Quick block shapes

Every block requires `type`, `id`, `title`. For the common blocks below you can call `atlas_ui_render`
directly; call `atlas_ui_components(types=[...])` only when you need one of the other 49 specialized
blocks or are unsure about constraints:

```text
metric:         {value, detail?}
callout:        {body, tone?: "neutral"|"info"|"success"|"warning"}
facts:          {entries: [{label, value}]}
markdown:       {body}
tabs|timeline:  {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
accordion:      {items: [{id, title, body}]}
steps_list:     {steps: [{id, title, body}]}
cards:          {items: [{id, title, body, prompt?}]}
table:          {columns: [str], rows: [[str]]}
comparison:     {options: [{name, description, features: [str]}]}  # 2..4 options
collection:     {items: [{id, title, description?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, illustration?}]}
checklist:      {items: [str]}
checklist_group:{groups: [{id, label, tasks: [{id, label, detail?}]}]}
series:         {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
chart:          {points: [{label, value}], unit?}
donut|pie|treemap|funnel: {items: [{label, value}], unit?}  # funnel values must be non-increasing
ranking|waterfall: {items: [{label, value}], start?: num, unit?}
radar:          {axes: [{label, value, max}]}  # 3..12 axes
gauge:          {min?: num, max?: num, value: num, unit?}
progress:       {completed: num, total: num, unit?}
dashboard:      {breakdown_label, unit?, periods: [{id, label, metrics: [{label, value: num|null, unit?}], breakdown: [{label, value}]}]}  # >=2 periods, same metric labels
gantt:          {tasks: [{id, label, start: "YYYY-MM-DD", end?: "YYYY-MM-DD", progress?: 0..100, group?, owner?, milestone?: bool, depends_on?: [id]}], today?}
calendar:       {events: [{id, label, date: "YYYY-MM-DD", end?, time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
matrix:         {x_axis, y_axis, quadrants: [{id, label, hint?}] (4), items: [{id, label, quadrant, detail?}]}
tree:           {nodes: [{id, label, parent?: id|null, detail?, tone?}]}  # exactly 1 root (parent: null)
kanban:         {columns: [{id, label}] (2..8), tasks: [{id, label, column}]}
budget_planner: {currency: "BRL"|"EUR"|"USD"|"GBP", limit_cents: int, items: [{id, label, price_cents: int, quantity?: int}]}
calculator:     {operation: "sum"|"product"|"split"|"compound", inputs: [{label, value, min, max, step}], unit?}
form:           {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
quiz:           {question, options: [{id, label, detail?}], answer_id, explanation}
flashcards:     {items: [{id, question, answer}]}
map:            {pins: [{id, label, lat, lon, detail?}]}
route:          {items: [{id, title, body, lat, lon}]}  # >=2 stops
```

## Example

```json
{
  "canvas": {
    "title": "Weekend in Lisbon (example budget)",
    "description": "Adjust the quantities; the balance updates as you go.",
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
  }
}
```
