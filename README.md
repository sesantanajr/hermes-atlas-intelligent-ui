<div align="center">

![Atlas Intelligent UI — Canvases interativos para Hermes Agent e Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Transforme respostas de IA em painéis vivos, tabelas editáveis, cronogramas e mini-apps interativos — com retorno automático do que você alterou para o agente.**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Versão](https://img.shields.io/badge/vers%C3%A3o-1.2.1-0b7a5c)
![Catálogo](https://img.shields.io/badge/cat%C3%A1logo-77%20blocos-0f766e)
![Hermes Agent](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%20v0.23.6-1f2937)
![Atlas UI](https://img.shields.io/badge/Atlas%20UI-Desktop%20%26%20Web-1d4ed8)
[![Wiki](https://img.shields.io/badge/docs-Wiki%20PT%20%2F%20EN-2563eb)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)
![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-64748b)

**🇧🇷 Português** · **[🇺🇸 Read in English](README.en.md)** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[🧩 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos)** · **[📋 Changelog](CHANGELOG.md)**

</div>

---

## O que o Atlas Intelligent UI faz?

Em conversas comuns com agentes de IA, toda resposta complexa vira um bloco longo de texto estático. Quando você precisa ajustar um número, marcar o que já fez, repriorizar riscos ou simular um orçamento, precisa explicar tudo de novo por escrito.

O **Atlas Intelligent UI** resolve isso adicionando uma **camada visual declarativa e bidirecional** ao **[Hermes Agent](https://github.com/NousResearch/hermes-agent)** e ao ecossistema **Atlas (Portal Web + Atlas Desktop)**:

1. **Você pede naturalmente** — *"Monte o painel da migração Microsoft 365 com indicadores, ritmo semanal, ondas, custos e riscos"* ou *"Crie um simulador de orçamento Cloud e um quadro Kanban da sprint"*.
2. **O agente responde com um canvas interativo real** — composto por **77 tipos de bloco** validados em JSON Schema/Pydantic (zero HTML ou JavaScript gerado pelo modelo), renderizado nativamente dentro da conversa.
3. **Você interage direto na tela** — edita células com clique duplo ou `Tab`, cria novas linhas vendo somas e médias atualizarem na hora, ajusta o progresso no Gantt (`0%`–`100%`), prende notas pessoais em qualquer bloco, arrasta cartões na matriz 2×2, filtra blocos sem diferenciar acentos e inspeciona séries com mira interativa.
4. **O agente sabe o que você mudou** — suas edições ficam salvas como rascunho vivo (`live_state`); na mensagem seguinte o Hermes avisa o agente automaticamente (`pre_llm_call`), `atlas_get` entrega o estado completo e `atlas_update` evolui o canvas preservando suas alterações. Se preferir, um clique em **Enviar alterações ao chat** escreve o resumo legível na sua caixa de mensagem (nunca envia sem sua revisão).

```mermaid
flowchart LR
  U["👤 Você pede na conversa"] --> A["🤖 Hermes Agent / Bot Atlas"]
  A -- "atlas_render / atlas_update<br/>(JSON validado · 77 blocos)" --> C["📊 Canvas Interativo Vivo"]
  C -- "Edições, notas, células,<br/>progresso e escolhas" --> S[("💾 Biblioteca SQLite WAL<br/>+ Rascunho ao vivo")]
  S -- "pre_llm_call + atlas_get<br/>(próximo turno)" --> A
```

![Conversa real no Hermes Desktop com canvas interativo, mira em gráfico de séries e envio de alterações ao chat](docs/screenshots/desktop-conversation.png)

---

## Por que usar na versão `1.2.1`?

| Capacidade | O que entrega na prática |
| --- | --- |
| **77 blocos em 9 categorias** | Gráficos (`series`, `waterfall`, `funnel`, `heatmap`, `radar`, `donut`…), tabelas editáveis, formulários, checklists, mapas, roteiros, Kanban, Gantt, calendário, matriz 2×2, organograma, calculadora, quiz, flashcards e simulador de orçamento. |
| **Ida e volta sem perder rascunhos** | `live_state()` preserva rascunhos não salvos durante `atlas_update` e `atlas_export`; vínculos por `session_key` sobrevivem à compressão de histórico do Hermes `v0.23.6`; resumos automáticos cobrem todos os **21 blocos interativos**. |
| **100% nativo no Hermes e no Atlas** | Extensão leve no Hermes Desktop/Webapp (`467 KB`, abaixo do teto de `512 KB`), quadro isolado vivo (`::atlas{…}`) no **Portal Atlas Web** e **Atlas Desktop** (inclusive para bots especialistas via API `/v1/runs` e `/v1/chat/completions`), aba no Dashboard Web (`360 KB`) e app loopback (`hermes atlas serve`). |
| **6 exportações 100% offline** | **PNG** em alta definição, **PDF** A4 paginado com corte inteligente em faixas limpas, **CSV** para Excel (BOM UTF-8 + proteção contra fórmulas), **HTML interativo** único (`~570 KB`), **Markdown** e **JSON**. |
| **Rápido, seguro e zero dependências** | ~19 ms na carga do plugin; zero pacotes Node ou Python extras para instalar; renderizador GFM próprio (`SafeMarkdown`) sem HTML bruto; CSP por hash SHA-256 sem acesso à rede na página exportada. |

---

## Instalação Rápida

Requer **Hermes Agent `0.21.0+`** (**`0.23.6+`** recomendado para suporte multi-perfil via RPC no Desktop/Webapp e `/atlas` imediato). Os bundles já vêm compilados no repositório.

```sh
# Instalar e habilitar no perfil padrão
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Opcional) Instalar em outros perfis do Hermes (ex.: atlas-ai, atlas-code, atlas-docs)
hermes -p atlas-ai plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# Verificar saúde completa (13 checagens ao vivo)
hermes atlas doctor --live
```

- **Hermes Desktop e Webapp**: em **Capacidades → Plugins**, ative as duas chaves de **Atlas Intelligent UI** (**Agente** + **Desktop**). Se instalou pelo terminal com o app aberto, clique em **Reescanear**.
- **Portal Atlas Web e Atlas Desktop**: funcionam automaticamente assim que o plugin está ativo no perfil do bot — cada diretiva `::atlas{…}` abre o quadro interativo sincronizado ao tema claro/escuro e à caixa de mensagem.
- **Dashboard Web (`hermes dashboard`)**: recarregue a página para exibir a aba **Atlas**.
- **Listas explícitas de toolsets**: se o seu `config.yaml` usa `platform_toolsets`, inclua `atlas` (`hermes tools enable atlas --platform cli`).

> Migrando da versão `1.0` (`hermes-atlas`)? Reinstale uma vez e execute `hermes atlas migrate` — sua biblioteca e configurações são copiadas automaticamente ([Guia de Migração](docs/MIGRATION.md)).

---

## Vitrine Real em Cada Superfície

### 1. Atlas Desktop & Portal Atlas Web (`::atlas{…}`)
Nos clientes Atlas, a resposta do agente abre um quadro isolado (`iframe sandbox`) que ajusta sua altura dinamicamente, acompanha o tema escuro/claro, suprime títulos duplicados na moldura dupla do Atlas Desktop e envia o resumo de alterações para revisão na caixa de mensagem:

| Atlas Desktop (moldura nativa sem título duplicado) | Portal Atlas Web (tema escuro) |
| --- | --- |
| ![Janela real do Atlas Desktop com simulador FinOps e gráfico Waterfall](docs/screenshots/atlas-desktop-chat.png) | ![Conversa no Portal Atlas Web em tema escuro com indicadores e séries](docs/screenshots/chat-frame-dark.png) |
| **Portal Atlas Web (tema claro)** | **Ida e volta: alterações prontas na caixa de mensagem** |
| ![Conversa no Portal Atlas Web em tema claro](docs/screenshots/chat-frame-light.png) | ![Resumo detalhado das alterações do usuário inserido na caixa de mensagem](docs/screenshots/chat-frame-changes.png) |

### 2. Hermes Desktop, Dashboard Web & Catálogo de 77 Blocos
Um mesmo workspace React adapta-se às variáveis nativas de tema de cada host, conectado ao servidor do Hermes e exibindo biblioteca, histórico de conversas e catálogo interativo:

| Página Atlas no Hermes Desktop (tema escuro) | Aba Atlas no Dashboard Web do Hermes |
| --- | --- |
| ![Página Atlas no Hermes Desktop com conversas recentes e canvas aberto](docs/screenshots/desktop-atlas-page.png) | ![Aba Atlas no Dashboard Web do Hermes conectada ao vivo](docs/screenshots/dashboard.png) |

![Catálogo interativo dos 77 blocos lado a lado com um simulador FinOps aberto](docs/screenshots/canvas-catalog.png)

---

## Interatividade Real nos Blocos

| | |
| --- | --- |
| ![Gráfico de séries com mira vertical interativa e barra de leitura ao vivo](docs/screenshots/canvas-series.png) | ![Cronograma Gantt com controle deslizante de progresso em 85% e nota presa ao bloco](docs/screenshots/canvas-gantt-note.png) |
| **Séries com mira ao vivo (`series`)**: passe o cursor ou navegue pelo teclado para comparar todas as séries naquela data na barra inferior, ou alterne para tabela. | **Cronograma e notas pessoais (`gantt` + `state.note`)**: clique no nome ou na barra da tarefa para ajustar o progresso (`0%`–`100%`) e prenda anotações em qualquer cartão. |
| ![Filtro ao vivo do canvas isolando a tabela editada com nova linha](docs/screenshots/canvas-filter.png) | ![Tabela editável com menu elevado opaco, nova linha e somas automáticas](docs/screenshots/canvas-table.png) |
| **Busca rápida sem acentos**: em painéis com 4+ blocos, filtre títulos, notas e células em tempo real ou recolha tudo de uma vez. | **Tabela editável inteligente (`table`)**: edite células (`Tab` e setas navegam, `Escape` cancela), adicione linhas, ordene datas cronológicas sem soma falsa e exporte CSV. |
| ![Simulador de orçamento mensal, gráfico de cascata e quadro Kanban FinOps](docs/screenshots/canvas-finops-apps.png) | ![Matriz 2x2 de riscos com cartões arrastáveis entre quadrantes](docs/screenshots/canvas-matrix.png) |
| **Mini-apps declarativos (`budget_planner`, `waterfall`, `kanban`)**: simule quantidades frente a um teto de gastos, visualize decomposição financeira e mova tarefas da sprint. | **Matriz 2×2 (`matrix`)**: arraste riscos ou prioridades entre quadrantes (ou use as setas do teclado); o agente lê onde cada cartão ficou. |

![Calendário operacional mensal com detalhe da janela de corte MX DNS aberto](docs/screenshots/canvas-calendar.png)

---

## Catálogo das 9 Categorias e 77 Blocos

Os **21 blocos marcados com `*`** possuem estado interativo bidirecional lido por `atlas_get` e descrito automaticamente em linguagem natural. Veja esquemas e exemplos completos na **[Wiki: Catálogo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos)**.

| Categoria | Qtd. | Tipos de bloco (`type`) |
| --- | :---: | --- |
| **Texto e formatação** (`text`) | 9 | `text`, `heading`, `callout`, `quote`, `markdown`, `equation`, `badges`, `facts`, `article` |
| **Layout e organização** (`layout`) | 7 | `tabs`, `accordion`, `cards`, `columns`, `carousel`, `steps_list`*, `table`* |
| **Formulários** (`forms`) | 8 | `form`*, `short_answer`*, `long_answer`*, `number_input`*, `date_picker`*, `date_range`*, `single_choice`*, `multi_choice`* |
| **Controles interativos** (`controls`) | 10 | `checklist`*, `checklist_group`*, `flashcards`*, `toggle`*, `slider`*, `rating`*, `segmented`*, `poll`*, `quiz`*, `timer` |
| **Visualização de dados** (`data`) | 18 | `metric`, `chart`, `series`, `donut`, `pie`, `scatter`, `bubble`, `radar`, `heatmap`, `histogram`, `waterfall`, `funnel`, `gauge`, `progress`, `sparkline`, `ranking`, `treemap`, `dashboard` |
| **Mídia e visual** (`media`) | 5 | `image`, `gallery`, `video`, `audio`, `diagram` |
| **Informações conectadas** (`info`) | 10 | `map`, `places`, `route`, `product`*, `collection`*, `entity`, `bibliography`, `glossary`, `timeline`, `comparison` |
| **Aplicações e documentos** (`apps`) | 6 | `document`*, `code`, `calculator`*, `kanban`*, `decision_tree`*, `budget_planner`* |
| **Planejamento** (`planning`) | 4 | `gantt`*, `calendar`, `matrix`*, `tree` |

<details>
<summary><b>Ver exemplo de JSON declarativo enviado pelo agente (<code>atlas_render</code>)</b></summary>

```json
{
  "title": "Operação Cloud & Migração Microsoft 365 — Q4",
  "description": "Acompanhamento executivo de caixas, ritmo semanal e licenciamento.",
  "blocks": [
    { "type": "metric", "id": "caixas", "title": "Caixas migradas", "value": "384 de 420", "detail": "91,4% concluído" },
    { "type": "metric", "id": "custo", "title": "Custo mensal", "value": "R$ 41.280", "detail": "−11,8% vs. legado" },
    {
      "type": "series",
      "id": "ritmo",
      "title": "Ritmo semanal vs. Meta",
      "kind": "line",
      "x_axis": "date",
      "unit": "caixas",
      "labels": ["2026-11-23", "2026-11-30", "2026-12-06", "2026-12-13"],
      "datasets": [
        { "id": "real", "label": "Caixas migradas", "values": [234, 318, 384, 420] },
        { "id": "meta", "label": "Meta acumulada", "values": [210, 300, 370, 420] }
      ]
    }
  ]
}
```
</details>

---

## Ferramentas do Agente, Comandos e Configuração

### As 7 ferramentas do toolset `atlas`

| Ferramenta | Finalidade |
| --- | --- |
| `atlas_components` | Lista os 77 blocos, filtra por categoria, busca em PT/EN por sinônimos ou devolve schema + exemplo de até 6 tipos. |
| `atlas_render` | Valida e grava a revisão `1` de um canvas (até 32 blocos), orientando como exibi-lo na superfície ativa. |
| `atlas_update` | Aplica até 40 operações atômicas (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) preservando rascunhos ao vivo. |
| `atlas_get` | Lê o canvas (`full`, `outline` ou `text`) fundido ao estado atual do usuário. |
| `atlas_list` | Pesquisa canvases na biblioteca do perfil sem diferenciar maiúsculas ou acentos. |
| `atlas_export` | Exporta o canvas (com rascunhos ao vivo) em `html`, `markdown` ou `json` e devolve `MEDIA:<caminho>`. |
| `atlas_resources` | Mede disco, RAM disponível, swap, CPUs e carga da máquina do Hermes (somente leitura). |

### Comandos na conversa e no terminal

```text
# Em qualquer conversa (responde na hora mesmo com execução em andamento no Hermes 0.23+)
/atlas                                        resumo e canvases recentes
/atlas list [termo]                           buscar por título (sem acentos)
/atlas show <id ou título> [revisão]          exibir em Markdown completo
/atlas export <id ou título> [html|md|json]   exportar e anexar arquivo

# No terminal
hermes atlas status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui    # opções: reply_style, context_hints, resources_tool, locale
```

### Dados locais e privacidade
Toda a biblioteca fica isolada por perfil em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db` (SQLite `WAL`) e `exports/` (60 exportações mais recentes). Nenhum dado ou telemetria sai da sua máquina.

---

## Documentação Completa (Wiki PT-BR & English)

| 🇧🇷 Wiki em Português | 🇺🇸 Wiki in English | 📁 Docs no Repositório |
| --- | --- | --- |
| [Início da Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Wiki Home (Bilingual)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Arquitetura (`ARCHITECTURE.md`)](docs/ARCHITECTURE.md) |
| [Visão Geral e Como Funciona](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Visao-Geral-e-Como-Funciona) | [Overview & How It Works](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works) | [Compatibilidade (`COMPATIBILITY.md`)](docs/COMPATIBILITY.md) |
| [Instalação e Início Rápido](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Instalacao-e-Inicio-Rapido) | [Installation & Quick Start](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Installation-and-Quick-Start) | [Ferramentas (`TOOLS.md`)](docs/TOOLS.md) |
| [Superfícies: Hermes e Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Superficies-Hermes-e-Atlas) | [Surfaces: Hermes & Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Surfaces-Hermes-and-Atlas) | [Segurança (`SECURITY.md`)](docs/SECURITY.md) |
| [Interatividade e Exportação](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Interatividade-e-Exportacao) | [Interactivity & Exports](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Interactivity-and-Exports) | [Migração (`MIGRATION.md`)](docs/MIGRATION.md) |
| [Catálogo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos) | [Complete 77-Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue) | [Desenvolvimento (`DEVELOPMENT.md`)](docs/DEVELOPMENT.md) |
| [Ferramentas, Comandos e Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Ferramentas-Comandos-e-Configuracao) | [Tools, Commands & Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Tools-Commands-and-Configuration) | [Changelog (`CHANGELOG.md`)](CHANGELOG.md) |
| [Arquitetura, Segurança e Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Arquitetura-Seguranca-e-Desenvolvimento) | [Architecture, Security & Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Architecture-Security-and-Development) | [Licença MIT (`LICENSE`)](LICENSE) |

---

<div align="center">

Licença **[MIT](LICENSE)** © 2026 **sesantanajr** · Hermes Agent é um projeto da Nous Research; Atlas Intelligent UI é um plugin independente da comunidade.

</div>
