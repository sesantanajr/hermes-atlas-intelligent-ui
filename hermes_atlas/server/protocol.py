"""How a reply in the Atlas chat carries a canvas.

Two forms are understood, and the model may use either:

* **directive** (preferred): the model calls the ``atlas_ui_render`` tool, which saves the canvas, and
  writes ``::atlas{id="..." rev="..."}`` in its reply. The same line is what Hermes Desktop turns
  into an inline canvas, so one habit serves every surface.
* **fenced JSON**: one fenced ``atlas`` block holding the canvas itself. It needs no tool, so it
  still works when the ``atlas_ui`` toolset is switched off, and it streams (blocks appear as they
  arrive). A JSON decoder, not a fence regex, owns the JSON boundary.
"""
import json
import re

from .. import directive
from ..catalog import suggestions
from ..chat.delivery import display_text
from ..schema.canvas import Canvas

INSTRUCTIONS = '''You are answering in Hermes Atlas, a chat that draws interactive canvases. Reply in the user's language. Cite facts, label sample data. When UI helps, prefer atlas_ui_render and write its `directive` line by itself (or emit one fenced `atlas` JSON {title,blocks:[...],sources?:[{title,url}]} without tools). Each block has type,id,title. Never emit HTML or claim an unperformed action. Prefer atlas_ui_update (patch_block) to edit an active canvas, and atlas_ui_get(id,blocks=[...]) only when block JSON is needed. Common blocks:
text{text}; metric{value,detail?}; chart{points:[{label,value}],unit?}; series{kind:line|bar|area,x_axis:category|date,labels:[str],datasets:[{id,label,values:[num|null]}],unit?}; table{columns:[str],rows:[[str]]}; checklist{items:[str]}; comparison{options:[{name,description,features:[str]}]}; collection{items:[{id,title,description?,score?:0..100,source?:{title,url}}]}.
calculator{operation:sum|product|split|compound,inputs:[{label,value,min,max,step}],unit?}; form{fields:[{id,label,kind:text|number|date|textarea|checkbox|select|radio,options?:[str],required?:bool}]}; gantt{tasks:[{id,label,start,end?,progress?:0..100,group?,owner?,milestone?,depends_on?:[str]}],today?}; calendar{events:[{id,label,date,end?,time?,tone?,detail?}],month?}; matrix{x_axis,y_axis,quadrants:[{id,label,hint?}],items:[{id,label,quadrant,detail?}]}; tree{nodes:[{id,label,parent?:str|null,detail?,tone?}]}; tabs|timeline{items:[{id,title,body,points?:[str]}]}; route{items:[{id,title,body,lat,lon}]}; flashcards{items:[{id,question,answer}]}. atlas_ui_components covers all 77 types.'''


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
        canvas = Canvas.model_validate({"id": "canvas-fenced", **value} if "id" not in value else value)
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
