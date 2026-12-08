![Atlas Intelligent UI — Canvases interativos para Hermes Agent e Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Transforme respostas de IA em painéis vivos, tabelas editáveis, cronogramas e mini-apps interativos — com retorno automático do que você alterou para o agente.**

**[🇺🇸 Read in English](README.md)** · **🇧🇷 Português** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[🧩 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos)** · **[📋 Changelog](CHANGELOG.md)**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Versão](https://img.shields.io/badge/vers%C3%A3o-1.3.0-0b7a5c)
![Catálogo](https://img.shields.io/badge/cat%C3%A1logo-77%20blocos-0f766e)
[![Hermes Agent >= 0.21.0](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%20v0.23.6-1f2937)](https://github.com/NousResearch/hermes-agent)
![Hermes install scan: safe](https://img.shields.io/badge/Hermes%20install%20scan-safe-2ea44f)
![Dependências: nenhuma](https://img.shields.io/badge/depend%C3%AAncias-nenhuma%20%28Hermes%20core%29-555)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-64748b)](LICENSE)

---

## O que o Atlas Intelligent UI faz?

Em conversas comuns com agentes de IA, toda resposta complexa vira um bloco longo de texto estático. Quando você precisa ajustar um número, marcar o que já fez, repriorizar riscos ou simular um orçamento, precisa explicar tudo de novo por escrito.

O **Atlas Intelligent UI** (`atlas-intelligent-ui`) resolve isso adicionando uma **camada visual declarativa e bidirecional** ao **[Hermes Agent](https://github.com/NousResearch/hermes-agent)** e ao ecossistema **Atlas (Portal Web + Atlas Desktop)**:

1. **Você pede naturalmente** — *"Monte o painel da migração Microsoft 365 com indicadores, ritmo semanal, ondas, custos e riscos"* ou *"Crie um simulador de orçamento Cloud e um quadro Kanban da sprint"*.
2. **O agente responde com um canvas interativo real** — composto por **77 tipos de bloco** validados em JSON Schema/Pydantic (zero HTML ou JavaScript gerado pelo modelo), renderizado nativamente dentro da conversa.
3. **Você interage direto na tela** — edita células com clique duplo ou `Tab`, cria novas linhas vendo somas e médias atualizarem na hora, ajusta o progresso no Gantt (`0%`–`100%`), prende notas pessoais em qualquer bloco, arrasta cartões na matriz 2×2, filtra blocos sem diferenciar acentos e inspeciona séries com mira interativa.
4. **O agente sabe o que você mudou** — suas edições ficam salvas como rascunho vivo (`live_state`); na mensagem seguinte o Hermes entrega um resumo compacto das alterações (`pre_llm_call`), `atlas_ui_get` lê apenas os blocos necessários em JSON enxuto e `atlas_ui_update` (`patch_block` / `replace_block`) evolui o canvas preservando suas alterações. Se preferir, um clique em **Enviar alterações ao chat** escreve o resumo legível na sua caixa de mensagem (nunca envia sem sua revisão).

```mermaid
flowchart LR
  U["Você pede na conversa"] --> A["Hermes Agent"]
  A -- "atlas_ui_render / atlas_ui_update (JSON validado · 77 blocos)" --> C["Canvas Interativo Vivo"]
  C -- "Edições, notas, células, progresso e escolhas" --> S[("Biblioteca SQLite WAL + Rascunho ao vivo")]
  S -- "Delta em pre_llm_call + atlas_ui_get (próximo turno)" --> A
```

![Conversa real no Hermes Desktop com canvas interativo, mira em gráfico de séries e envio de alterações ao chat](docs/screenshots/desktop-conversation.png)

---

## Por que usar na versão `1.3.0`?

| Capacidade | O que entrega na prática |
| --- | --- |
| **77 blocos em 9 categorias** | Gráficos (`series`, `waterfall`, `funnel`, `heatmap`, `radar`, `donut`…), tabelas editáveis, formulários, checklists, mapas, roteiros, Kanban, Gantt, calendário, matriz 2×2, organograma, calculadora, quiz, flashcards e simulador de orçamento. |
| **Namespace isolado e app independente protegido (`1.3.0`)** | Ferramentas dedicadas `atlas_ui_*` (toolset `atlas_ui`), CLI `hermes atlas-ui`, comando `/atlas-ui` e rota `/atlas-ui` convivem sem colisão com outros plugins; o app independente `hermes atlas-ui serve` exige um token aleatório por execução (cookie `HttpOnly` ou cabeçalho `X-Atlas-Token`) em todas as rotas da API. |
| **Alta eficiência de tokens e Prompt Cache (`1.2.2–1.3.0`)** | Instruções de chat estáveis preservam o Prompt Cache do provedor; canvases salvos enviam referência compacta + delta limitado uma única vez (sem duplicar turnos seguidos nem reagir a cliques de ordenação/filtro); `atlas_ui_components` entrega assinaturas compactas ~93% menores; `pre_llm_call` traz o resumo direto das edições sem duplicar o texto do usuário; `patch_block` altera blocos sem regerar tudo; schemas de tools (~1,2k tokens) e `SKILL.md` (~1,8k tokens) enxutos. |
| **Ida e volta sem perder rascunhos** | `live_state()` preserva rascunhos não salvos durante `atlas_ui_update` e `atlas_ui_export`; vínculos por `session_key` sobrevivem à compressão de histórico do Hermes `v0.23.6`; resumos automáticos cobrem todos os **21 blocos interativos**. |
| **100% nativo no Hermes e no Atlas** | Extensão leve no Hermes Desktop/Webapp (`473 KB`, abaixo do teto de `512 KB`), quadro isolado vivo (`::atlas{…}`) em clientes de chat com suporte a moldura, aba no Dashboard Web (`366 KB`) e app loopback (`hermes atlas-ui serve`). |
| **6 exportações 100% offline** | **PNG** em alta definição, **PDF** A4 paginado com corte inteligente em faixas limpas, **CSV** para Excel (BOM UTF-8 + proteção contra fórmulas), **HTML interativo** único (`~571 KB`), **Markdown** e **JSON**. |
| **Rápido, seguro e zero dependências** | Zero pacotes Node ou Python extras para instalar; renderizador GFM próprio (`SafeMarkdown`) sem HTML bruto; CSP por hash SHA-256 sem acesso à rede na página exportada. |

---

## Instalação Rápida

Requer **Hermes Agent `0.21.0+`** (**`0.23.6+`** recomendado para suporte multi-perfil via RPC no Desktop/Webapp e `/atlas-ui` imediato). Os bundles já vêm compilados no repositório.

```sh
# Instalar pela loja oficial (Hermes Plugin Catalog) ou direto pelo GitHub
hermes plugins install atlas-intelligent-ui --enable
# ou: hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Opcional) Instalar em outros perfis do Hermes (ex.: atlas-ai, atlas-code, atlas-docs)
hermes -p atlas-ai plugins install atlas-intelligent-ui --enable

# Verificar saúde completa (13 checagens ao vivo)
hermes atlas-ui doctor --live
```

- **Hermes Desktop e Webapp**: em **Capacidades → Plugins**, ative as duas chaves de **Atlas Intelligent UI** (**Agente** + **Desktop**). Se instalou pelo terminal com o app aberto, clique em **Reescanear**.
- **Dashboard Web (`hermes dashboard`)**: recarregue a página para exibir a aba **Atlas**.
- **Portal Atlas Web e Atlas Desktop (`::atlas{…}`)**: funcionam automaticamente assim que o plugin está ativo no perfil — cada diretiva `::atlas{…}` abre o quadro interativo sincronizado ao tema claro/escuro e à caixa de mensagem.
- **Listas explícitas de toolsets**: se o seu `config.yaml` usa `platform_toolsets`, inclua `atlas` (`hermes tools enable atlas --platform cli`).

> Migrando da versão `1.0` (`hermes-atlas`)? Reinstale uma vez e execute `hermes atlas-ui migrate` — sua biblioteca e configurações são copiadas automaticamente ([Guia de Migração](docs/MIGRATION.md)).

---

## Vitrine Real em Cada Superfície

### 1. Hermes Desktop, Dashboard Web & Catálogo de 77 Blocos

Um mesmo workspace React adapta-se às variáveis nativas de tema de cada host, conectado ao servidor do Hermes e exibindo biblioteca, histórico de conversas e catálogo interativo:

| Página Atlas no Hermes Desktop (tema escuro) | Aba Atlas no Dashboard Web do Hermes |
| --- | --- |
| ![Página Atlas no Hermes Desktop com conversas recentes e canvas aberto](docs/screenshots/desktop-atlas-page.png) | ![Aba Atlas no Dashboard Web do Hermes conectada ao vivo](docs/screenshots/dashboard.png) |

![Catálogo interativo dos 77 blocos lado a lado com um simulador FinOps aberto](docs/screenshots/canvas-catalog.png)

### 2. Atlas Desktop & Portal Atlas Web (`::atlas{…}`)

Nos clientes Atlas, a resposta do agente abre um quadro isolado (`iframe sandbox`) que ajusta sua altura dinamicamente, acompanha o tema escuro/claro, suprime títulos duplicados na moldura dupla do Atlas Desktop e envia o resumo de alterações para revisão na caixa de mensagem:

| Atlas Desktop (moldura nativa sem título duplicado) | Portal Atlas Web (tema escuro) |
| --- | --- |
| ![Janela real do Atlas Desktop com simulador FinOps e gráfico Waterfall](docs/screenshots/atlas-desktop-chat.png) | ![Conversa no Portal Atlas Web em tema escuro com indicadores e séries](docs/screenshots/chat-frame-dark.png) |
| **Portal Atlas Web (tema claro)** | **Ida e volta: alterações prontas na caixa de mensagem** |
| ![Conversa no Portal Atlas Web em tema claro](docs/screenshots/chat-frame-light.png) | ![Resumo detalhado das alterações do usuário inserido na caixa de mensagem](docs/screenshots/chat-frame-changes.png) |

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

Os **21 blocos marcados com `*`** possuem estado interativo bidirecional lido por `atlas_ui_get` e descrito automaticamente em linguagem natural. Veja esquemas e exemplos completos na **[Wiki: Catálogo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos)**.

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

### Exemplo de JSON declarativo (`atlas_ui_render`)

```json
{
  "title": "Operação Cloud & Migração Microsoft 365 — Q4",
  "description": "Acompanhamento executivo de caixas, ritmo semanal e licenciamento.",
  "blocks": [
    { "type": "metric", "id": "caixas", "title": "Caixas migradas", "value": "384 de 420", "detail": "91,4% concluído" },
    { "type": "metric", "id": "custo", "title": "Custo mensal", "value": "R$ 41.280", "detail": "-11,8% vs. legado" },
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

---

## Ferramentas do Agente, Comandos e Configuração

### As 7 ferramentas do toolset `atlas_ui`

| Ferramenta | Finalidade |
| --- | --- |
| `atlas_ui_components` | Lista os 77 blocos, filtra por categoria, busca em PT/EN por sinônimos ou devolve schema + exemplo de até 6 tipos. |
| `atlas_ui_render` | Valida e grava a revisão `1` de um canvas (até 32 blocos), orientando como exibi-lo na superfície ativa. |
| `atlas_ui_update` | Aplica até 40 operações atômicas (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) preservando rascunhos ao vivo. |
| `atlas_ui_get` | Lê o canvas (`full`, `outline` ou `text`) fundido ao estado atual do usuário. |
| `atlas_ui_list` | Pesquisa canvases na biblioteca do perfil sem diferenciar maiúsculas ou acentos. |
| `atlas_ui_export` | Exporta o canvas (com rascunhos ao vivo) em `html`, `markdown` ou `json` e devolve `MEDIA:<caminho>`. |
| `atlas_ui_resources` | Mede disco, RAM disponível, swap, CPUs e carga da máquina do Hermes (somente leitura). |

### Comandos na conversa e no terminal

```text
# Em qualquer conversa (responde na hora mesmo com execução em andamento no Hermes 0.23+)
/atlas-ui                                        resumo e canvases recentes
/atlas-ui list [termo]                           buscar por título (sem acentos)
/atlas-ui show <id ou título> [revisão]          exibir em Markdown completo
/atlas-ui export <id ou título> [html|md|json]   exportar e anexar arquivo

# No terminal
hermes atlas-ui status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui    # opções: reply_style, context_hints, resources_tool, locale
```

---

## Transparência (Disclosure)

- **Rede e telemetria:** Nenhuma telemetria e nenhuma chamada de rede para terceiros. O HTML exportado fixa seu script por hash SHA-256 (`default-src 'none'`) e só carrega imagens ou mídias HTTPS explicitamente citadas por blocos do canvas.
- **Sem auto-atualização e sem leitura de arquivos de credenciais:** Nunca baixa código do GitHub por conta própria e nunca lê arquivos `.env` ou `auth.json`. Dentro do Hermes, chaves e configurações vêm exclusivamente por `agent.secret_scope.get_secret` e pelos transportes autenticados do próprio Hermes.
- **Dados gravados:** Canvases, revisões, rascunhos vivos (`live_state`) e vínculos de sessão ficam isolados por perfil em SQLite (`WAL`) em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db` (copiando somente para leitura uma biblioteca legada de `plugin-data/hermes-atlas/` uma única vez, se existir). `atlas_ui_export` grava arquivos `.html`, `.md` ou `.json` em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/exports/` (mantendo os 60 mais recentes) ou no caminho informado a `hermes atlas-ui export`.
- **Leituras fora dos dados do plugin:** `atlas_ui_resources` (ativo por padrão; desativável com `resources_tool: false`) lê disco, memória, swap, CPUs, carga e uptime locais (`/proc/meminfo`, `/proc/stat`, `/proc/uptime`, `os.statvfs`) quando acionado pelo agente. `hermes atlas-ui doctor` lê `config.yaml` em modo somente leitura (`load_config_readonly`).
- **Superfícies Hermes e ações sob controle do usuário:** Registra 7 tools (`atlas_ui_*`), 1 hook `pre_llm_call` (adiciona um aviso curto e único no próximo turno da mesma conversa após você editar um canvas, quando `context_hints` está ligado), `/atlas-ui`, `hermes atlas-ui`, extensão Desktop + rota `/atlas-ui` (`desktop/plugin.js` dentro de `@hermes/plugin-sdk`), aba no Dashboard Web + rotas `/api/plugins/atlas-intelligent-ui/` e handler RPC no Gateway (`plugin.atlas-intelligent-ui.http`, restrito às próprias rotas). Botões e formulários nunca executam código nem enviam mensagens sozinhos — apenas preparam texto puro na sua caixa de mensagem.
- **Servidor local opcional:** `hermes atlas-ui serve` inicia manualmente um servidor FastAPI restrito a loopback (`127.0.0.1`) conectado ao servidor local do Hermes (`127.0.0.1:8642`).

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

Licença **[MIT](LICENSE)** © 2026 **sesantanajr** · Projeto independente da comunidade, sem afiliação com a Nous Research.


**Compatibilidade:** use o toolset `atlas_ui` e os comandos `atlas-ui` junto ao plugin de acompanhamento de objetivos `atlas`. Consulte [a migração de namespace](docs/MIGRATION.md#namespace-isolation-next-release). Os dados e referências `::atlas{…}` existentes são preservados.
