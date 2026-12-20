# All 80 Inline Canvas Block Shapes

Each block object requires `type`, `id`, and `title`, plus the fields below:

```text
text: {text}
heading: {level?: 2|3|4|5, subtitle?}
callout: {body, tone?: "neutral"|"info"|"success"|"warning"}
quote: {quote, attribution, url?}
markdown: {body}
document: {body}
code: {code, language?}
equation: {expression: [{kind: "text", text}|{kind: "fraction", numerator, denominator}|{kind: "power", base, exponent}|{kind: "root", radicand}], description}
badges: {items: [{label, tone?: "neutral"|"info"|"success"|"warning"}]}
facts: {entries: [{label, value}]}
article: {sections: [{id, title, body}], byline?, lead?}
tabs: {items: [{id, title, body, points?: [str]}]}
accordion: {items: [{id, title, body}]}
cards: {items: [{id, title, body, prompt?}]}
columns: {columns: [{id, title, body}]}
carousel: {slides: [{id, title, body}]}
steps_list: {steps: [{id, title, body}]}
table: {columns: [str], rows: [[str]]}
form: {fields: [{id, label, kind?: "text"|"number"|"select"|"date"|"textarea"|"checkbox"|"radio", options?: [str], required?: bool}], submit_label?}
short_answer: {placeholder?}
long_answer: {placeholder?}
number_input: {min?: num, max?: num, unit?}
date_picker: {earliest?: "YYYY-MM-DD", latest?: "YYYY-MM-DD"}
date_range: {earliest?: "YYYY-MM-DD", latest?: "YYYY-MM-DD"}
single_choice: {options: [{id, label, detail?}]}
multi_choice: {options: [{id, label, detail?}]}
segmented: {options: [{id, label, detail?}]}
checklist: {items: [str]}
checklist_group: {groups: [{id, label, tasks: [{id, label, detail?}]}]}
flashcards: {items: [{id, question, answer}]}
toggle: {initial?: bool}
slider: {min?: num, max?: num, step?: num, initial?: num, unit?}
rating: {stars?: 2..10}
poll: {options: [{id, label, detail?}]}
quiz: {question, options: [{id, label, detail?}], answer_id, explanation}
timer: {seconds: 1..86400}
metric: {value, detail?}
chart: {points: [{label, value: num}], unit?}
series: {kind?: "line"|"bar"|"area", x_axis?: "category"|"date", labels: [str], datasets: [{id, label, values: [num|null]}], unit?}
donut: {items: [{label, value: num}], unit?}
pie: {items: [{label, value: num}], unit?}
treemap: {items: [{label, value: num}], unit?}
funnel: {items: [{label, value: num}], unit?}
ranking: {items: [{label, value: num}], unit?}
waterfall: {items: [{label, value: num}], start?: num, unit?}
scatter: {x_label, y_label, points: [{label, x: num, y: num}]}
bubble: {x_label, y_label, points: [{label, x: num, y: num, size: num}]}
radar: {axes: [{label, value: num, max: num}]}
heatmap: {rows: [str], columns: [str], values: [[num|null]], unit?}
pivot: {unit?, entries:[{row, column, value:num}]}
dumbbell: {unit?, before_label, after_label, items:[{label, before:num, after:num}]}
scorecard: {criteria:[{label, weight?:0..10}](1..8), options:[{label, scores:[0..10](1..8)}](2..16)}
histogram: {samples: [num|null], bins?: 1..24, unit?}
gauge: {value: num, min?: num, max?: num, unit?}
progress: {completed: num, total: num, unit?}
sparkline: {points: [{label, value: num|null}], unit?}
dashboard: {breakdown_label, unit?, periods: [{id, label, metrics: [{label, value: num|null, unit?}], breakdown: [{label, value: num}]}]}
image: {photo: {src, alt, caption?}}
gallery: {photos: [{src, alt, caption?}]}
video: {src, transcript, captions_url?}
audio: {src, transcript}
diagram: {alt, illustration?: "camera", image_url?, items: [{id, title, body, x: 0..100, y: 0..100}]}
map: {pins: [{id, label, lat: num, lon: num, detail?}]}
places: {places: [{id, label, lat: num, lon: num, address, category, detail?}]}
route: {items: [{id, title, body, lat: num, lon: num}]}
product: {description, currency: "BRL"|"EUR"|"USD"|"GBP", variants: [{id, label, price_cents: int, available?: bool}], source_url?}
collection: {items: [{id, title, description?, highlight?, badge?, metadata?: {k: v}, score?: 0..100, source?: {title, url}, image_url?, illustration?}]}
entity: {name, category, summary, attributes?: [{label, value}], url?, image_url?}
bibliography: {entries: [{title, author?, locator?, url}]}
glossary: {entries: [{term, definition}]}
timeline: {items: [{id, title, body, points?: [str], when?, status?: "done"|"current"|"upcoming"}]}
comparison: {options: [{name, description, features: [str]}]}
calculator: {operation: "sum"|"product"|"split"|"compound", inputs: [{label, value: num, min?: num, max?: num, step?: num}], unit?}
kanban: {columns: [{id, label}], tasks: [{id, label, column}]}
decision_tree: {start: id, nodes: [{id, label, choices?: [{label, target: id}]}]}
budget_planner: {currency: "BRL"|"EUR"|"USD"|"GBP", limit_cents: int, items: [{id, label, price_cents: int, quantity?: int}]}
gantt: {tasks: [{id, label, start: "YYYY-MM-DD", end?: "YYYY-MM-DD", progress?: 0..100, group?, owner?, milestone?: bool, depends_on?: [id]}], today?: "YYYY-MM-DD"}
calendar: {events: [{id, label, date: "YYYY-MM-DD", end?: "YYYY-MM-DD", time?: "HH:MM", tone?, detail?}], month?: "YYYY-MM"}
matrix: {x_axis, y_axis, quadrants: [{id, label, hint?}], items?: [{id, label, quadrant, detail?}]}
tree: {nodes: [{id, label, parent?: id|null, detail?, tone?}]}
```
