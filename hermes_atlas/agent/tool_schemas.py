"""What the model reads to decide when and how to call Atlas.

Every description is sent with each request, so they are kept tight: common block shapes live
in the bundled ``atlas-intelligent-ui:canvas`` skill and specialized block shapes live in
``atlas_components``. Standard library only.
"""

TOOLSET = "atlas"

_ID = {"type": "string", "maxLength": 64}
_BLOCK = {
    "type": "object",
    "description": "Block: type, id, title + type fields.",
    "properties": {"type": {"type": "string"}, "id": _ID, "title": {"type": "string", "maxLength": 160}},
    "required": ["type", "id", "title"],
    "additionalProperties": True,
}
_SOURCES = {
    "type": "array", "maxItems": 20,
    "items": {"type": "object", "properties": {"title": {"type": "string"}, "url": {"type": "string"}},
              "required": ["title", "url"]},
}

COMPONENTS = {
    "name": "atlas_components",
    "description": (
        "Inspect specialized blocks among 77 types (`types=[...]` up to 6, or `q`/`category`); skip for blocks already shown in atlas_render."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "type": {"type": "string", "maxLength": 64},
            "types": {"type": "array", "maxItems": 6, "items": {"type": "string", "maxLength": 64}},
            "q": {"type": "string", "maxLength": 160, "description": "Search EN/PT."},
            "category": {"type": "string", "maxLength": 80,
                         "description": "text|layout|forms|controls|data|media|info|apps|planning."},
            "format": {"type": "string", "enum": ["compact", "json_schema"]},
        },
    },
}

RENDER = {
    "name": "atlas_render",
    "description": (
        "Create canvas (curations/rankings: `table` + editorial `collection` showcase; "
        "dashboards/plans: 3-6 diverse blocks, NEVER a lone table). "
        "FAST: 1-3 searches max (posters auto-resolve), skip skill_view/atlas_components for: "
        "collection:{items:[{id,title,description,highlight?,badge?,metadata,source?}]}, metric:{value,detail?}, "
        "callout:{body}, comparison:{options:[{name,description,features}]}, donut|ranking:{items:[{label,value}]}, "
        "tabs:{items:[{id,title,body}]}, cards:{items:[{id,title,body,prompt?}]}, table:{columns,rows}. Cite `sources`; follow `present`."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "canvas": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "maxLength": 160},
                    "description": {"type": "string", "maxLength": 12000},
                    "blocks": {"type": "array", "minItems": 1, "maxItems": 32, "items": _BLOCK},
                    "state": {"type": "object"},
                    "sources": _SOURCES,
                },
                "required": ["title", "blocks"],
            },
        },
        "required": ["canvas"],
    },
}

UPDATE = {
    "name": "atlas_update",
    "description": "Edit a saved canvas (new rev). Prefer patch_block; also add/replace/remove/move_block, set, set_sources, set_state.",
    "parameters": {
        "type": "object",
        "properties": {
            "id": _ID,
            "expected_revision": {"type": "integer", "minimum": 1},
            "operations": {
                "type": "array", "minItems": 1, "maxItems": 40,
                "items": {
                    "type": "object",
                    "properties": {
                        "op": {"type": "string",
                               "enum": ["add_block", "replace_block", "patch_block", "remove_block",
                                        "move_block", "set", "set_sources", "set_state"]},
                        "block": _BLOCK,
                        "id": _ID,
                        "patch": {"type": "object", "description": "Field updates."},
                        "append": {"type": "object", "description": "List appends."},
                        "before": _ID,
                        "field": {"type": "string", "enum": ["title", "description"]},
                        "text": {"type": "string", "maxLength": 12000},
                        "sources": _SOURCES,
                        "state": {"type": "object"},
                    },
                    "required": ["op"],
                },
            },
        },
        "required": ["id", "expected_revision", "operations"],
    },
}

GET = {
    "name": "atlas_get",
    "description": "Read a saved canvas with user state. Prefer view='outline' or `blocks`=[ids] to save tokens; 'text' for Markdown.",
    "parameters": {
        "type": "object",
        "properties": {
            "id": _ID,
            "revision": {"type": "integer", "minimum": 1},
            "view": {"type": "string", "enum": ["full", "outline", "text"]},
            "blocks": {"type": "array", "maxItems": 32, "items": _ID},
        },
        "required": ["id"],
    },
}

LIST = {
    "name": "atlas_list",
    "description": "Search the user's Atlas canvas library by title, newest first.",
    "parameters": {
        "type": "object",
        "properties": {
            "q": {"type": "string", "maxLength": 256},
            "limit": {"type": "integer", "minimum": 1, "maximum": 100},
            "offset": {"type": "integer", "minimum": 0},
        },
    },
}

EXPORT = {
    "name": "atlas_export",
    "description": "Export a canvas to an 'html', 'markdown', or 'json' file and return a `media` line.",
    "parameters": {
        "type": "object",
        "properties": {
            "id": _ID,
            "revision": {"type": "integer", "minimum": 1},
            "format": {"type": "string", "enum": ["html", "markdown", "json"]},
        },
        "required": ["id"],
    },
}

RESOURCES = {
    "name": "atlas_resources",
    "description": "Read-only host OS counters (disk, memory, swap, CPU, load) for capacity checks.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
}

ALL = (COMPONENTS, RENDER, UPDATE, GET, LIST, EXPORT, RESOURCES)
NAMES = tuple(schema["name"] for schema in ALL)
