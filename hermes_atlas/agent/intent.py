"""Zero-I/O visual & live-search intent classifier for ``pre_llm_call``.

Standard library only (no pydantic, no SQLite, no HTTP stack) so importing this module during
plugin registration adds <0.2 ms and zero memory overhead.

When a user turn asks for a curation, ranking, recommendation list, side-by-side comparison,
quantitative dashboard, roadmap/schedule/itinerary or interactive study/form tool on a canvas-capable
surface, ``proactive_visual_note`` returns a compact (~350-520 chars) turn hint with:
1. Live web-search grounding mandate whenever temporal/current-world cues (2025/2026/2027, releases,
   streaming availability, prices, news) appear — preventing stale training-memory hallucinations.
2. Topic-matched multi-block composition recipe + exact inline field shapes so the model calls
   ``atlas_render`` in one shot without wasting a round-trip on ``atlas_components`` or ``skill_view``.
"""
from __future__ import annotations

import re
import unicodedata

_NON_CANVAS_SURFACES = frozenset({
    "telegram", "whatsapp", "discord", "slack", "signal", "matrix", "cli", "tui", "cron",
})

_HOST_CONTRACT_MARKERS = (
    "\n\n[FORMATO DE RESPOSTA ATLAS",
    "\n\n[FORMATO ATLAS",
    "\n\n[APRESENTAÇÃO ATLAS]",
    "\n\n[APRESENTACAO ATLAS]",
    "\n\n[MODO VOZ EM TEMPO REAL",
)

_SKIP_MESSAGE_RE = re.compile(
    r"^\s*(?:atualizei\s+o\s+canvas|updated\s+the\s+canvas|/atlas\b)",
    re.I,
)

# Trivial or purely operational / plain-code requests where a canvas should not be forced.
_CODE_ONLY_RE = re.compile(
    r"^\s*(?:corrija\s+o\s+erro|explique\s+esta\s+linha|o\s+que\s+significa|traduz[ai]|resuma\s+em\s+uma\s+frase)\b",
    re.I,
)

_TEMPORAL_OR_LIVE_RE = re.compile(
    r"\b(?:202[5-9]|203\d|lancad[oa]s?|lancamentos?|estreias?|em\s+cartaz|onde\s+assistir|"
    r"streaming|atuais?|atualmente|recentes?|hoje|este\s+ano|neste\s+ano|agora|"
    r"preco|precos|cotacao|cotacoes|noticias?|novidades?|disponibilidade|bilheteria|"
    r"released|upcoming|where\s+to\s+watch|current\s+price|latest)\b",
    re.I,
)

_CURATION_MEDIA_RE = re.compile(
    r"\b(?:melhores?|top\s+\d+|ranking|curadoria|recomend\w*|sugir\w*|indicac(?:ao|oes)|"
    r"vale(?:m)?\s+(?:a\s+pena|assistir|ler|jogar|ouvir|comprar|conhecer)|"
    r"o\s+que\s+(?:assistir|ver|ler|jogar|ouvir)|destaques?\s+de|"
    r"best\s+(?:movies?|films?|series|shows?|books?|games?|albums?|apps?|tools?)|top\s+picks?)\b.*"
    r"\b(?:filmes?|cinema|series?|seriados?|livros?|leituras?|jogos?|games?|animes?|documentarios?|"
    r"albuns?|musicas?|podcasts?|cursos?|apps?|aplicativos?|ferramentas?|plugins?|restaurantes?|"
    r"hoteis?|lugares?|destinos?|202[4-9])\b"
    r"|"
    r"\b(?:filmes?|cinema|series?|livros?|jogos?|games?|animes?|documentarios?)\b.*"
    r"\b(?:melhores?|top\s+\d+|ranking|lancad[oa]s?|lancamentos?|estreias?|imperdiveis|favoritos?|202[5-9])\b"
    r"|"
    r"^\s*(?:melhores?\s+(?:ja\s+)?lancad[oa]s?(?:\s+em\s+202\d)?|top\s+\d+\s+de\s+202\d)\b",
    re.I,
)

_COMPARISON_RE = re.compile(
    r"\b(?:compar(?:e|ar|ativo|acao)|versus|\bvs\.?\b|qual\s+(?:escolher|comprar|vale\s+mais\s+a\s+pena|e\s+melhor)|"
    r"diferencas?\s+entre|pros?\s+e\s+contras?|custo[\s-]beneficio|side[\s-]by[\s-]side)\b",
    re.I,
)

_PLANNING_RE = re.compile(
    r"\b(?:cronograma|gantt|roadmap|plano\s+de\s+(?:acao|projeto|estudos?|migracao|viagem)|"
    r"roteiro\s+(?:de\s+viagem|em|para|\d+\s+dias)|itinerario|kanban|quadro\s+de\s+tarefas|"
    r"matriz\s+de\s+(?:prioridade|risco|eisenhower|swot)|calendario\s+de|organograma)\b",
    re.I,
)

_DASHBOARD_RE = re.compile(
    r"\b(?:dashboard|painel\s+(?:executivo|visual|de\s+metricas|de\s+controle|finops)|"
    r"kpis?|indicadores|auditoria\s+visual|analise\s+de\s+custos|orcamento\s+(?:mensal|de\s+viagem|detalhado)|"
    r"evolucao\s+mensal|distribuicao\s+por|funil\s+de|heatmap|mapa\s+de\s+calor)\b",
    re.I,
)

_INTERACTIVE_RE = re.compile(
    r"\b(?:quiz|simulado|flashcards?|cartoes\s+de\s+estudo|calculadora\s+interativa|simulador\s+de|"
    r"formulario\s+interativo|enquete|arvore\s+de\s+decisao)\b",
    re.I,
)


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.casefold())
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


def extract_visible_user_text(raw_message: str) -> tuple[str, bool]:
    """Return ``(visible_user_text, skip_canvas)`` after stripping host presentation tails."""
    if not isinstance(raw_message, str) or not raw_message.strip():
        return "", True
    lower = raw_message.lower()
    if "[modo voz" in lower or "[modo de voz" in lower or "interface essencial" in lower:
        return "", True
    visible = raw_message
    for marker in _HOST_CONTRACT_MARKERS:
        pos = visible.find(marker)
        if pos != -1:
            visible = visible[:pos]
    return visible.strip(), False


def classify_visual_intent(raw_message: str, *, surface: str = "") -> dict | None:
    """Return ``{"kind": str, "needs_live_search": bool, "note": str}`` or ``None``."""
    surf = str(surface or "").strip().lower()
    if surf in _NON_CANVAS_SURFACES:
        return None
    visible, skip = extract_visible_user_text(raw_message)
    if skip or not visible or len(visible) < 6 or len(visible) > 4000:
        return None
    if _SKIP_MESSAGE_RE.search(visible):
        return None
    folded = _fold(visible)
    if _CODE_ONLY_RE.search(folded):
        return None

    needs_live = bool(_TEMPORAL_OR_LIVE_RE.search(folded))

    kind = ""
    if _CURATION_MEDIA_RE.search(folded):
        kind = "curation"
    elif _PLANNING_RE.search(folded):
        kind = "planning"
    elif _DASHBOARD_RE.search(folded):
        kind = "dashboard"
    elif _INTERACTIVE_RE.search(folded):
        kind = "interactive"
    elif _COMPARISON_RE.search(folded):
        kind = "comparison"

    if not kind:
        return None

    live_line = (
        "1) LIVE SEARCH FIRST: run 1-2 fast web searches for verified current releases/dates/platforms/prices (never guess 2025/2026+ facts from memory).\n"
        if needs_live
        else ""
    )

    if kind == "curation":
        recipe = (
            "Compose an editorial Intelligent UI canvas via `atlas_render` (skip `atlas_components`; official posters auto-inline when `image_url` is omitted):\n"
            "- Block 1 `table` (full overview ranking, 8-15 rows: e.g. `['#','Título','Gênero','Onde assistir']`).\n"
            "- Block 2 `collection` (top 5-8 picks: `{items:[{id,title,description,highlight,badge,metadata:{'Gênero':...,'Título original':...},score?,source?:{title,url}}]}` — use `highlight` for 'Destaque: ...' or 'Excelente para quem gosta de ...', `badge` for streaming/platform, and include `'Título original'` when localized).\n"
            "- Optional Block 3 `comparison` or `callout` + top-level `sources:[{title,url}]`. Follow `present` (`::atlas{...}` or `MEDIA:...` alone; 1-2 short intro sentences, no duplicate list in prose)."
        )
    elif kind == "comparison":
        recipe = (
            "Compose a multi-block comparison canvas via `atlas_render` (skip `atlas_components`):\n"
            "- `callout` `{body,tone:'info'}` (clear winner/verdict by profile) + `comparison` `{options:[{name,description,features:[str]}]}` + `table` `{columns:[str],rows:[[str]]}` (specs/prices) + optional `radar` `{axes:[{label,value,max}]}` or `collection`. Include `sources:[{title,url}]`; follow `present`."
        )
    elif kind == "planning":
        recipe = (
            "Compose a multi-block planning canvas via `atlas_render` (skip `atlas_components`):\n"
            "- Use 3-5 blocks among: `gantt` `{tasks:[{id,label,start:'YYYY-MM-DD',end?,progress?:0..100,group?,owner?,depends_on?:[id]}]}` | `timeline` `{items:[{id,title,body,when?,status?:'done'|'current'|'upcoming'}]}` | `kanban` `{columns:[{id,label}],tasks:[{id,label,column}]}` | `matrix` `{x_axis,y_axis,quadrants:[{id,label}],items:[{id,label,quadrant,detail?}]}` | `route` `{items:[{id,title,body,lat,lon}]}` | `places` `{places:[{id,label,lat,lon,address,category,detail?}]}` | `budget_planner` `{currency:'BRL'|'USD'|'EUR',limit_cents:int,items:[{id,label,price_cents:int,quantity?:int}]}` | `checklist_group` `{groups:[{id,label,tasks:[{id,label,detail?}]}]}`. Follow `present`."
        )
    elif kind == "dashboard":
        recipe = (
            "Compose a 3-6 block executive dashboard canvas via `atlas_render` (skip `atlas_components`):\n"
            "- Pair KPI `metric` `{value,detail?}` or `gauge` `{value,min?,max?,unit?}` (`state:{id:{width:'half'}}`) + charts (`series` `{kind?:'line'|'bar'|'area',labels:[str],datasets:[{id,label,values:[num|null]}],unit?}`, `donut`|`ranking`|`treemap`|`funnel` `{items:[{label,value}],unit?}`, or `waterfall` `{items:[{label,value}],start?,unit?}`) + `table` + `callout`. Follow `present`."
        )
    else:  # interactive
        recipe = (
            "Compose an interactive canvas via `atlas_render` (skip `atlas_components`):\n"
            "- Shapes: `quiz` `{question,options:[{id,label,detail?}],answer_id,explanation}` | `flashcards` `{items:[{id,question,answer}]}` | `calculator` `{operation:'sum'|'product'|'split'|'compound',inputs:[{label,value,min,max,step}],unit?}` | `form` `{fields:[{id,label,kind?:'text'|'number'|'select'|'date'|'textarea'|'checkbox'|'radio',options?:[str],required?:bool}]}` | `decision_tree` `{start:id,nodes:[{id,label,choices?:[{label,target:id}]}]}` | `poll` `{options:[{id,label,detail?}]}`. Follow `present`."
        )

    note = f"[Atlas Intelligent UI]\n{live_line}{recipe}"
    return {"kind": kind, "needs_live_search": needs_live, "note": note}


def proactive_visual_note(raw_message: str, *, surface: str = "") -> str:
    found = classify_visual_intent(raw_message, surface=surface)
    return found["note"] if found else ""
