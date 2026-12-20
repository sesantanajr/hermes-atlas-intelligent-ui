"""The block catalogue: every type the renderer supports, with a working example of each.

``catalog.json`` is generated from the front end's own samples (``npm run build``), so the agent
discovers exactly what the canvas can draw. Listing and searching read only that file; the
pydantic models are imported the first time a caller asks for a JSON schema.
"""
from functools import lru_cache
from pathlib import Path
from typing import get_args
import json
import re
import unicodedata


@lru_cache(maxsize=1)
def entries():
    return json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))


def normalized(value):
    return ''.join(ch for ch in unicodedata.normalize('NFKD', value.casefold()) if not unicodedata.combining(ch))


def _haystack(item):
    return normalized(' '.join(filter(None, (
        item['type'], item['label'], item.get('label_en', ''), item.get('summary', ''), item['example']['title']))))


def _category_matches(item, category):
    wanted = normalized(category)
    return wanted in (normalized(item['category']), normalized(item.get('category_en', '')), item.get('category_id', ''))


def summary(item):
    return {key: item[key] for key in ('type', 'label', 'label_en', 'category', 'category_en', 'summary') if key in item}


_CONNECTORS = {'de', 'da', 'do', 'das', 'dos', 'em', 'no', 'na', 'of', 'in', 'to', 'on', 'by'}


def search(q='', category=''):
    query = normalized(q.strip())
    pool = [item for item in entries() if not category or _category_matches(item, category)]
    if not query:
        return [summary(item) for item in pool]
    direct = [summary(item) for item in pool if query in _haystack(item)]
    if direct:
        return direct
    tokens = [tok for tok in re.findall(r'[a-z0-9_]+', query) if tok not in _CONNECTORS]
    if len(tokens) >= 2:
        multi = [summary(item) for item in pool if all(tok in _haystack(item) for tok in tokens)]
        if multi:
            return multi
    if tokens:
        return [summary(item) for item in pool
                if any(tok in _SYNONYMS.get(item['type'], ()) or tok.rstrip('s') in _SYNONYMS.get(item['type'], ())
                       for tok in tokens)]
    return []


def categories():
    seen = {}
    for item in entries():
        key = item.get('category_id') or item['category']
        seen.setdefault(key, {'id': key, 'label': item['category'], 'label_en': item.get('category_en', ''), 'types': []})
        seen[key]['types'].append(item['type'])
    return list(seen.values())


def types():
    return [item['type'] for item in entries()]


@lru_cache(maxsize=1)
def model_types():
    from .schema.canvas import Component
    return {model.model_fields['type'].annotation.__args__[0]: model
            for model in get_args(get_args(Component)[0])}


def entry(kind):
    for item in entries():
        if item['type'] == kind:
            return item
    raise KeyError(kind)


def detail(kind):
    if kind not in model_types():
        raise KeyError(kind)
    return {**entry(kind), 'schema': model_types()[kind].model_json_schema()}


@lru_cache(maxsize=128)
def compact_shape(kind):
    """Single-line field signature for *kind* derived directly from its Pydantic JSON Schema."""
    from .compact import compact_schema_shape
    return compact_schema_shape(model_types()[kind].model_json_schema())


def compact_detail(kind):
    """Token-efficient block reference for the LLM: compact field shape + minimal example."""
    if kind not in model_types():
        raise KeyError(kind)
    from .compact import compact_block_for_llm
    item = entry(kind)
    return {
        'type': kind,
        'label': item.get('label_en') or item['label'],
        'category': item.get('category_id', ''),
        'purpose': item.get('summary', ''),
        'shape': compact_shape(kind),
        'example': compact_block_for_llm(item['example']),
    }


_STOP = {'com', 'dos', 'das', 'para', 'por', 'uma', 'campo', 'grafico', 'controle', 'lista', 'mapa', 'tipo',
         'the', 'and', 'for', 'with', 'list', 'chart', 'field', 'type', 'block', 'bloco', 'dados', 'data',
         'show', 'mostrar', 'criar', 'create', 'build', 'monte', 'faca', 'make', 'one', 'items', 'item'}
_GENERIC_KINDS = {'text', 'map', 'code', 'quote', 'image', 'video', 'audio', 'cards', 'form', 'table',
                  'chart', 'series', 'tree', 'matrix', 'calendar', 'progress', 'heading', 'markdown', 'document'}
_SYNONYMS = {
    'pivot': {'dinamica', 'cruzada', 'crosstab', 'agrupar'},
    'dumbbell': {'halteres', 'variacao', 'pareado', 'paired'},
    'scorecard': {'pesos', 'ponderada', 'criterios', 'weighted'},
    'collection': {'catalogo', 'curadoria', 'filmes', 'filme', 'livros', 'produtos', 'recomendacoes', 'vitrine', 'movies', 'picks', 'thumbnails', 'miniaturas'},
    'gantt': {'cronograma', 'projeto', 'roadmap', 'sprint', 'prazo', 'prazos', 'schedule', 'milestone', 'marcos'},
    'calendar': {'agenda', 'calendario', 'eventos', 'feriados', 'reunioes', 'mensal', 'compromissos'},
    'matrix': {'prioridade', 'prioridades', 'eisenhower', 'urgencia', 'importancia', 'quadrante', 'swot', 'risco'},
    'tree': {'organograma', 'hierarquia', 'arvore', 'mindmap', 'estrutura', 'wbs', 'taxonomia'},
    'kanban': {'quadro', 'tarefas', 'backlog', 'board', 'workflow', 'colunas'},
    'budget_planner': {'orcamento', 'gastos', 'despesas', 'custos', 'viagem', 'planejamento', 'budget', 'spending'},
    'calculator': {'calculadora', 'simulador', 'juros', 'compostos', 'parcelas', 'dividir', 'compound'},
    'series': {'evolucao', 'historico', 'tendencia', 'mensal', 'receita', 'vendas', 'trend', 'revenue'},
    'donut': {'proporcao', 'fatia', 'participacao', 'distribuicao', 'share', 'breakdown'},
    'treemap': {'alocacao', 'composicao', 'area', 'peso', 'portfolio', 'hierarchy'},
    'funnel': {'funil', 'conversao', 'pipeline', 'etapas'},
    'waterfall': {'cascata', 'variacao', 'fluxo', 'bridge'},
    'radar': {'competencias', 'habilidades', 'perfil', 'avaliacao', 'spider'},
    'scatter': {'dispersao', 'correlacao', 'pontos', 'xy', 'correlation'},
    'bubble': {'bolhas', 'tres', 'dimensoes', 'clusters'},
    'heatmap': {'calor', 'intensidade', 'grade', 'horarios', 'cohort'},
    'histogram': {'frequencia', 'faixas', 'amostras', 'bins', 'latencia'},
    'sparkline': {'micrografico', 'tendencia', 'compacto', 'pulso'},
    'gauge': {'medidor', 'velocimetro', 'meta', 'capacidade', 'sla'},
    'comparison': {'comparar', 'comparativo', 'versus', 'planos', 'alternativas', 'pros', 'contras'},
    'decision_tree': {'decisao', 'diagnostico', 'triagem', 'fluxograma', 'troubleshoot'},
    'flashcards': {'estudo', 'estudar', 'revisao', 'cartoes', 'memorizar'},
    'quiz': {'simulado', 'pergunta', 'teste', 'questao', 'prova'},
    'poll': {'enquete', 'votacao', 'pesquisa', 'voto'},
    'entity': {'ficha', 'entidade', 'biografia', 'empresa', 'autor', 'ator', 'diretor'},
    'product': {'produto', 'compra', 'preco', 'loja', 'sku', 'oferta'},
    'glossary': {'glossario', 'termos', 'dicionario', 'conceitos', 'siglas'},
    'bibliography': {'bibliografia', 'referencias', 'fontes', 'citacoes', 'artigos'},
    'gallery': {'galeria', 'fotos', 'imagens', 'album', 'mosaico'},
    'carousel': {'carrossel', 'slides', 'destaques', 'passos'},
    'route': {'roteiro', 'itinerario', 'paradas', 'trajeto'},
    'places': {'lugares', 'restaurantes', 'hoteis', 'enderecos', 'guia'},
    'dashboard': {'painel', 'kpis', 'indicadores', 'metricas', 'executivo'},
}


@lru_cache(maxsize=1)
def _suggestion_terms():
    """Only static catalogue labels go in this index. Never retain a user prompt."""
    terms = {}
    for item in entries():
        raw = ' '.join((item['label'], item.get('label_en', ''), item.get('summary', '')))
        terms[item['type']] = {t for t in re.findall(r'[a-z_][a-z0-9_]*', normalized(raw)) if len(t) > 2} - _STOP
    return terms


def suggestions(prompt):
    words = {w for w in re.findall(r'[a-z_][a-z0-9_]*', normalized(prompt)) if len(w) > 2} - _STOP
    if not words:
        return []
    ranked = []
    indexed = _suggestion_terms()
    for item in entries():
        kind = item['type']
        terms = indexed[kind]
        synonyms = _SYNONYMS.get(kind, set())
        matches = sum(
            len(word) for word in terms
            if word in words or word + 's' in words or (len(word) > 3 and word.rstrip('s') in words)
        )
        synonym_hits = sum(10 for syn in synonyms if syn in words or syn + 's' in words)
        kind_bonus = (16 if kind in _GENERIC_KINDS else 40) if kind in words else 0
        score = matches + synonym_hits + kind_bonus
        if score >= 6:
            ranked.append((score, item))
    return [item for _, item in sorted(ranked, key=lambda pair: -pair[0])[:3]]
