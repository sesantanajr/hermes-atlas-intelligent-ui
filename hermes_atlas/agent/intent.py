"""Bilingual intent routing with a bounded, turn-specific hint and no network calls."""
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


_OPT_OUT = re.compile(
    r"\b(?:sem (?:canvas|graficos?|blocos?|imagens?|interface visual)|(?:so|apenas|somente) (?:em )?(?:texto|markdown)"
    r"|nao (?:use|utilize|crie|quero|gere) (?:um |o )?(?:canvas|graficos?|blocos?)"
    r"|(?:plain |only |just )?text only|plain text|no (?:canvas|charts?)|without (?:a )?canvas|markdown only)\b"
)
_OFFLINE = re.compile(
    r"\b(?:sem (?:pesquis\w*|busca|internet|web|consultar a internet)|nao (?:busque|pesquise|acesse|use a internet)"
    r"|offline|no (?:web|search)|do not (?:search|browse)|don't (?:search|browse)|provided data only"
    r"|(?:somente|apenas|so) (?:os )?(?:dados (?:fornecidos|enviados)|anexos?)"
    r"|(?:only use|use only) (?:the )?(?:attached|provided|supplied))\b"
)
_REQUEST = re.compile(r"\b(?:crie|gere|monte|faca|mostre|organize|compare|exiba|construa|desenhe|trace|quero|preciso|pesquise|create|build|make|show|display|design|plot|give me|render)\b")
_FORMAT = re.compile(r"\b(?:canvas|atlas_render|blocos? (?:do )?atlas|interactive (?:view|canvas)|blocos? interativos?)\b")
_SPECIAL = (
    ("travel", r"\b(?:roteiro (?:de viagem|de \d+ dias|para)|itinerario|itinerary|pontos turisticos|viagem para)\b"),
    ("study", r"\b(?:estudar|plano de estudos?|revisao para|aprendizado|study plan|practice questions|study guide)\b"),
    ("research", r"\b(?:pesquis[ae]r?|investigue|levantamento|research|find sources|fontes sobre|analise de mercado)\b.{0,180}\b(?:fontes|artigos|opcoes|resultados|tendencias|estudos|dados|evidencias|sources|articles|trends|studies|data)\b"),
    ("finance", r"\b(?:orcamento|planejamento financeiro|despesas mensais|budget|expenses)\b"),
    ("data", r"\b(?:grafico[s]?|chart[s]?|plot|serie historica|tabela (?:interativa|dinamica|filtravel)|histograma|grafico de dispersao|dados por mes|data visualization)\b"),
    ("workflow", r"\b(?:fluxograma|diagrama|flowchart|arvore de decisao|decision tree|process map|mapa mental)\b"),
    ("spatial", r"\b(?:mapa (?:de |com |interativo)|localize no mapa|route map|map of|interactive map)\b"),
    ("planning", r"\b(?:checklist|lista de tarefas|plano semanal|linha do tempo|project plan|schedule|timeline|action plan)\b"),
    ("interactive", r"\b(?:formulario|questionario|calculadora|pesquisa de satisfacao|survey|interactive form|calculator|simulation)\b"),
    ("curation", r"\b(?:recomende|sugira|recomendacoes|recommendations|best|compare)\b.{0,120}\b(?:produtos|compras|notebooks|celulares|smartphones|monitores|laptops|movies|books|places|restaurants)\b"),
    ("comparison", r"\b(?:comparison|compare|comparacoes|comparando|melhor opcao|vantagens e desvantagens|which is better)\b"),
)
_SPECIAL = tuple((k, re.compile(rx)) for k, rx in _SPECIAL)
_RECIPES = {
    "curation": "table + collection (items: id,title,description,highlight,badge,metadata,source). Use original title for films. Omit missing images.",
    "comparison": "comparison (options: name,description,features) + table for evidence + callout for trade-offs.",
    "planning": "timeline or gantt for dates, kanban or checklist_group for tasks. Show dependencies when known.",
    "dashboard": "metric + series or ranking + table. Show units and time ranges. Never estimate missing values.",
    "interactive": "Choose form, calculator, poll, quiz or decision_tree. Provide clear labels and usable choices.",
    "study": "glossary + flashcards + quiz with answer_id and explanation. Use the learner's level.",
    "travel": "timeline + places or route + checklist. Only map verified coordinates.",
    "research": "facts + comparison or table + bibliography. Distinguish findings from unknowns.",
    "finance": "budget_planner (limit_cents and price_cents are integers) + donut or table. Keep currencies separate.",
    "data": "series (labels, datasets with id,label,values) or chart + table. Use only supplied or verified values.",
    "workflow": "diagram or decision_tree + steps_list. Keep branch labels short.",
    "spatial": "map or places + cards or route. Use verified lat/lon only.",
    "custom": "Use complementary blocks appropriate to the data. Inspect only unfamiliar types via atlas_components.",
}


_TARGETS = (
    ("pivot", "data", r"tabela dinamica|tabela cruzada|pivot table|crosstab"),
    ("dumbbell", "data", r"grafico de halteres|antes e depois|before and after|dumbbell chart"),
    ("scorecard", "data", r"matriz de decisao(?: ponderada)?|pontuacao ponderada|weighted (?:decision matrix|scorecard)|decision matrix"),
    ("heatmap", "data", r"mapa de calor|heat ?map"),
    ("scatter", "data", r"(?:grafico de )?dispersao|scatter ?plot"),
    ("histogram", "data", r"histograma|histogram"),
    ("bubble", "data", r"grafico de bolhas|bubble chart"),
    ("pie", "data", r"grafico de (?:pizza|setores)|pie chart"),
    ("donut", "data", r"grafico de rosca|doughnut chart|donut chart"),
    ("funnel", "data", r"funil de (?:conversao|vendas)|(?:conversion|sales) funnel"),
    ("waterfall", "data", r"grafico de cascata|waterfall chart"),
    ("series", "data", r"serie (?:temporal|historica)|time series|(?:line|area) chart|grafico de linhas?"),
    ("tree", "workflow", r"mapa mental|organograma|mind ?map|org chart"),
    ("decision_tree", "workflow", r"arvore de decisao|decision tree"),
    ("budget_planner", "finance", r"orcamento mensal|monthly budget"),
    ("gantt", "planning", r"cronograma de projeto|gantt"),
    ("timeline", "planning", r"linha do tempo|timeline"),
    ("kanban", "planning", r"kanban"),
    ("matrix", "planning", r"matriz de (?:prioridades|riscos)|(?:risk|priority) matrix"),
    ("flashcards", "study", r"cartoes de (?:estudo|revisao)|flashcards"),
    ("quiz", "interactive", r"quiz"),
    ("poll", "interactive", r"enquete|poll"),
    ("calculator", "interactive", r"calculadora|calculator"),
)
_TARGET_RE = re.compile(r"\b(?:" + "|".join(f"(?P<{k}>{rx})" for k, _, rx in _TARGETS) + r")\b")
_TARGET_KIND = {k: family for k, family, _ in _TARGETS}
_DEFAULT_TYPES = {
    "data": ("series", "table"), "comparison": ("comparison", "table", "callout"),
    "finance": ("budget_planner", "donut"), "travel": ("route", "places", "checklist"),
    "dashboard": ("metric", "series", "ranking"), "workflow": ("steps_list", "decision_tree"),
    "interactive": ("form", "poll"), "curation": ("table", "collection"),
    "planning": ("timeline", "gantt", "kanban"), "study": ("flashcards", "quiz", "glossary"),
    "spatial": ("map", "places"), "research": ("facts", "table", "bibliography"),
}


def _requested_blocks(text):
    # Only explicit canvas requests need the catalogue. Ordinary chat stays on the cheap path.
    from ..catalog import types
    known = set(types())
    # Match full phrases before generic words such as “map” or “chart”.
    cursor = 0
    names = []
    for match in _TARGET_RE.finditer(text):
        names.extend(re.findall(r"\b[a-z][a-z0-9_]*\b", text[cursor:match.start()]))
        names.append(match.lastgroup)
        cursor = match.end()
    names.extend(re.findall(r"\b[a-z][a-z0-9_]*\b", text[cursor:]))
    return list(dict.fromkeys(w for w in names if w in known))[:6]


def classify_visual_intent(raw_message: str, *, surface: str = "") -> dict | None:
    if str(surface or "").strip().lower() in _NON_CANVAS_SURFACES:
        return None
    visible, skip = extract_visible_user_text(raw_message)
    if skip or not visible or _SKIP_MESSAGE_RE.search(visible):
        return None
    # Long attachment bodies must not hide a short request or spend time in unbounded regexes.
    text = _fold(visible[:3200] + (" " + visible[-800:] if len(visible) > 4000 else visible[3200:]))
    text = " ".join(text.split())
    if _OPT_OUT.search(text) or _CODE_ONLY_RE.search(text) or re.search(
        r"\b(?:(?:apenas|somente|so) (?:o )?(?:json|csv|codigo)|(?:json|csv|code) only"
        r"|(?:sem|nao use) (?:visualizacoes|tabelas)|(?:do not|don't) (?:render|create a canvas))\b", text
    ):
        return None
    explicit = bool(_FORMAT.search(text))
    if re.match(r"^(?:como (?:usar|funciona|configurar|criar|fazer)|o que (?:e|sao)|what (?:is|are)|how (?:does|do i|to))\b", text):
        return None
    if re.search(r"\b(?:conserte|corrija|debug|fix|otimize|refatore|implemente|optimize|refactor"
                 r"|melhore|ajuste|improve|troubleshoot|diagnostique)\b", text) and not re.search(
        r"\b(?:mostre|exiba|apresente|render|show|display)\b.{0,32}\b(?:canvas|grafico|dashboard|chart)\b", text
    ):
        return None
    targets = list(dict.fromkeys(m.lastgroup for m in _TARGET_RE.finditer(text)))[:6]
    kind = ""
    if targets:
        kind = _TARGET_KIND[targets[0]]
    elif _CURATION_MEDIA_RE.search(text):
        kind = "curation"
    elif _COMPARISON_RE.search(text):
        kind = "comparison"
    else:
        offline = bool(_OFFLINE.search(text))
        kind = next((k for k, pat in _SPECIAL if not (offline and k == "research") and pat.search(text)), "")
    if not kind:
        for label, pattern in (("planning", _PLANNING_RE), ("dashboard", _DASHBOARD_RE), ("interactive", _INTERACTIVE_RE)):
            if pattern.search(text):
                kind = label
                break
    if explicit and (_REQUEST.search(text) or text.startswith(("canvas ", "atlas_render "))):
        kind = kind or "custom"
    if not kind:
        return None
    live = bool(_TEMPORAL_OR_LIVE_RE.search(text) or re.search(r"\b(?:today|latest|atualizados?|current|this year|recent|prices?)\b", text))
    live = live and not _OFFLINE.search(text)
    preferred = _requested_blocks(text) if explicit else targets
    recipe = ("Use " + ", ".join(preferred) + ". Preserve supplied values and requested count.") if preferred else _RECIPES[kind]
    prefix = "LIVE SEARCH FIRST for missing current facts only. Reuse verified results and cite sources. " if live else ""
    note = ("[Atlas Intelligent UI]\n" + prefix + "Use atlas_render once. " + recipe +
            " Follow present. Keep the directive on its own line. No duplicate prose.")
    return {"kind": "planning" if kind == "travel" else kind, "needs_live_search": live, "note": note,
            "types": preferred or list(_DEFAULT_TYPES.get(kind, ()))}


def proactive_visual_note(raw_message: str, *, surface: str = "") -> str:
    found = classify_visual_intent(raw_message, surface=surface)
    return found["note"] if found else ""


def offline_requested(raw_message: str) -> bool:
    """Honor explicit restrictions when the host passes the current turn to the tool."""
    visible, _ = extract_visible_user_text(raw_message)
    sample = visible if len(visible) <= 4000 else visible[:3200] + " " + visible[-800:]
    return bool(_OFFLINE.search(" ".join(_fold(sample).split())))


def plan_types(query: str, wanted: list[str], category: str) -> list[str]:
    """Return only known names, never prompt text or examples. No per-user cache."""
    from .. import catalog
    known = set(catalog.types())
    if category:
        known.intersection_update(entry["type"] for entry in catalog.search(category=category))
    if wanted:
        return [name for name in wanted if name in known][:6]
    if not query:
        return []
    if query.casefold() in known:
        return [query.casefold()]
    hit = classify_visual_intent(query)
    if hit:
        candidates = hit["types"]
    else:
        candidates = [item["type"] for item in catalog.search(query, category)]
        if not candidates:
            candidates = [item["type"] for item in catalog.suggestions(query)]
    return [name for name in candidates if name in known][:3]
