"""How a reply in the Atlas chat carries a canvas.

Two forms are understood, and the model may use either:

* **directive** (preferred): the model calls the ``atlas_render`` tool, which saves the canvas, and
  writes ``::atlas{id="..." rev="..."}`` in its reply. The same line is what Hermes Desktop turns
  into an inline canvas, so one habit serves every surface.
* **fenced JSON**: one fenced ``atlas`` block holding the canvas itself. It needs no tool, so it
  still works when the ``atlas`` toolset is switched off, and it streams (blocks appear as they
  arrive). A JSON decoder, not a fence regex, owns the JSON boundary.
"""
import json
import re

from .. import directive
from ..catalog import suggestions
from ..chat.delivery import display_text
from ..schema.canvas import Canvas

INSTRUCTIONS = '''You are answering in Hermes Atlas, a chat that draws interactive canvases. Reply in the user's language; cite facts, label sample data. When UI helps, prefer atlas_render and write its `directive` line alone (no heading repeating canvas title), or emit one fenced `atlas` JSON {title,blocks:[...],sources?:[{title,url}]}. Compose 3-6 diverse, topic-matched blocks — NEVER a lone table or generic metric+table+checklist; pair via state:{id:{width:"half"}}. Each block has type,id,title; no HTML. Prefer atlas_update (patch_block) to edit; atlas_get(id,blocks=[...]) only when JSON is needed. Shapes:
text{text}; metric{value,detail?}; callout{body,tone?}; facts{entries:[{label,value}]}; badges{items:[{label,tone?}]}; collection{items:[{id,title,description?,highlight?,badge?,metadata?:{k:v},score?:0..100,source?:{title,url}}]}; comparison{options:[{name,description,features:[str]}]}; ranking|donut|treemap|funnel{items:[{label,value}],unit?}; chart{points:[{label,value}],unit?}; radar{axes:[{label,value,max}]}; series{kind?:line|bar|area,labels:[str],datasets:[{id,label,values:[num|null]}],unit?}; table{columns:[str],rows:[[str]]}; checklist{items:[str]}; cards{items:[{id,title,body,prompt?}]}; tabs{items:[{id,title,body}]}; timeline{items:[{id,title,body,when?}]}; gantt{tasks:[{id,label,start,end?,progress?:0..100,group?,owner?}]}; matrix{x_axis,y_axis,quadrants:[{id,label}],items:[{id,label,quadrant}]}; kanban{columns:[{id,label}],tasks:[{id,label,column}]}; calculator{operation:sum|product|split|compound,inputs:[{label,value,min,max,step}],unit?}. 77 types via atlas_components.'''


def instructions_for(prompt, *, include_examples=False):
    """System instructions sent on ``POST /v1/runs``.

    Stays byte-identical across turns of a session by default: Hermes appends ``instructions`` to
    the system message (``ephemeral_system_prompt``), so varying it per user message invalidates
    provider prompt caching for the entire conversation history.
    """
    if not include_examples:
        return INSTRUCTIONS
    examples = []
    for item in suggestions(prompt):
        sample = json.dumps(item['example'], ensure_ascii=False, separators=(',', ':'))
        if sum(map(len, examples)) + len(sample) <= 3600:
            examples.append(sample)
    if not examples:
        return INSTRUCTIONS
    return INSTRUCTIONS + '\nRelevant supported examples. Adapt their data and IDs:\n' + '\n'.join(examples)


def extract(content):
    """``(text, canvas, warning)`` from a finished reply that may hold a fenced ``atlas`` block."""
    if not isinstance(content, str) or not content.strip():
        raise ValueError("O Hermes terminou sem texto nem canvas.")
    content = display_text(content)
    match = re.search(r"(?m)^```atlas[ \t]*\r?\n", content)
    if not match:
        return content.strip('\r\n').rstrip(), None, None
    try:
        start = match.end()
        while start < len(content) and content[start].isspace():
            start += 1
        value, size = json.JSONDecoder().raw_decode(content[start:])
        tail = content[start + size:]
        closing = re.match(r"[ \t]*\r?\n```[ \t]*(?:\r?\n|$)", tail)
        if not closing:
            raise ValueError("Unclosed canvas fence")
        if not isinstance(value, dict):
            raise ValueError("Canvas must be a JSON object")
        from ..agent.canvas_ops import normalize_canvas_input
        normalized = normalize_canvas_input({"id": "canvas-fenced", **value} if "id" not in value else value)
        canvas = Canvas.model_validate(normalized)
        text = display_text(content[:match.start()] + tail[closing.end():]).strip('\r\n').rstrip()
        return text, canvas, None
    except (ValueError, TypeError, RecursionError):
        return content.strip('\r\n').rstrip(), None, "O canvas recebido é inválido. O conteúdo original foi preservado."


def resolve_directive(text, lookup):
    """``(text, record)``: the saved canvas a reply points at with ``::atlas{...}``, if any.

    *lookup(id, revision)* returns a stored record or ``None``. The last directive that resolves
    wins (a reply that revised its canvas names the final one last) and every resolved directive
    is removed from the text; one that names an unknown canvas is left for the reader to see.
    """
    found, record = [], None
    for reference in directive.find(text):
        saved = lookup(reference["id"], reference["revision"])
        if saved:
            found.append(reference)
            record = saved
    return (directive.strip(text, found), record) if found else (text, None)


def hide_directives(text):
    """Live text without directives: while a reply streams the canvas is shown by its own card."""
    return directive.strip(text, directive.find(text)) if "::atlas{" in text else text
