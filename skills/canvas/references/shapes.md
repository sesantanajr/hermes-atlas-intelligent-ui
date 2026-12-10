# All 48 Inline Canvas Block Shapes

Each block object requires `type`, `id`, and `title`, plus the fields below:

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
