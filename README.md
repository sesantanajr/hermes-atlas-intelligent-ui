![Atlas Intelligent UI. Um cartógrafo conecta um globo a cartões interativos.](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

[![Verificações](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Versão](https://img.shields.io/badge/vers%C3%A3o-1.2.1-0b7a5c)
![Blocos](https://img.shields.io/badge/blocos-77%20tipos-0f766e)
![Hermes Agent](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%200.23.6-1f2937)
[![Wiki](https://img.shields.io/badge/docs-Wiki-2563eb)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)
![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-informational)

**[English](README.en.md)** · **[Wiki Completa](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[Catálogo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)** · **[Instalar](#instalar)** · **[Superfícies](#usar)** · **[Ferramentas](#ferramentas-do-agente)** · **[Changelog](CHANGELOG.md)**

**Canvases interativos, declarativos e bidirecionais para o [Hermes Agent](https://github.com/NousResearch/hermes-agent), Atlas Desktop e Portal Atlas.** Peça um painel executivo, um cronograma Gantt, uma comparação, uma matriz de prioridades ou um orçamento, e o agente responde com um canvas vivo que você marca, anota, edita, reorganiza, filtra e exporta — dentro da conversa no Hermes Desktop, no Webapp, no Portal Atlas, no Atlas Desktop, numa aba do dashboard ou como página HTML autossuficiente. Na mensagem seguinte, o agente já sabe exatamente o que você mudou.

![Um painel "Migração para o Microsoft 365" dentro de uma resposta no Hermes Desktop, com busca rápida, indicadores e um cronograma](docs/screenshots/desktop-conversation.png)

> **Novidades na versão `1.2.1`**: compatibilidade integral com **Hermes Agent `v0.23.6`**, **Atlas Desktop**, **Portal Atlas Web** e bots especialistas via API (`::atlas{…}` entregue automaticamente em todas as conversas interativas e em segundo plano via `session_viewers`); preservação ao vivo de rascunhos não salvos (`live_state`) em `atlas_update` e `atlas_export`; vínculo `session_key` resistente à compressão de sessão; mira vertical interativa e barra de leitura nos gráficos `series`; ordenação cronológica de datas (`ISO` e `DD/MM/AAAA`) e navegação `Tab`/`ArrowUp`/`ArrowDown` em tabelas; resumos em linguagem natural para todos os **21 blocos interativos** + botão **Enviar alterações ao chat**; busca SQLite sem acentos (`atlas_casefold`); ponte RPC com loop persistente; exportações PNG/PDF/CSV aprimoradas e extensão Desktop enxuta em **~466 KB**. Veja o [Histórico de versões](CHANGELOG.md) e a [Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki).

---

## Destaques

- **77 tipos de bloco em 9 categorias**: gráficos de séries e cascata, tabelas editáveis com totais automáticos, formulários, checklists, mapas, roteiros, Kanban, cronogramas Gantt, calendários, matrizes 2×2 arrastáveis, organogramas, calculadoras, quizzes, flashcards, planejadores de orçamento e mais. Tudo é JSON declarativo validado — o modelo nunca escreve HTML nem JavaScript.
- **Um canvas que se mexe, se edita e se anota**: filtre blocos ao vivo sem diferenciar acentos, recolha ou expanda tudo, arraste blocos para reordenar, alterne entre meia largura e largura total, prenda **notas pessoais** em qualquer cartão (`state.note`), ajuste o progresso (`0%`–`100%`) no Gantt, adicione linhas e edite células de tabela com clique duplo, `Tab` ou setas vendo os totais recalculados na hora (`Ctrl/Cmd+Z` e `Ctrl/Cmd+Y` no painel).
- **Ida e volta real com o agente**: cada interação vira estado tipado do canvas. O agente lê tudo com `atlas_get` (marcações, células editadas, linhas adicionadas, notas, progresso e layout), o gancho `pre_llm_call` avisa o modelo quando você altera um canvas da conversa (mesmo após compressão de sessão), e `atlas_update` preserva rascunhos abertos sem sobrescrever seu trabalho. Em qualquer canvas embutido ou enquadrado, **Enviar alterações ao chat** escreve um resumo claro na caixa de mensagem (nunca envia sozinho).
- **Exporta em 6 formatos, 100% offline**: **PNG** em alta definição, **PDF** paginado em A4 com corte inteligente em faixas limpas, **CSV** pronto para Excel (BOM UTF-8 + proteção contra fórmulas), **HTML interativo** autossuficiente (`~569 KB`, cache ~20× mais rápido), **Markdown** e **JSON**.
- **Nativo em cada superfície**: canvas vivo na conversa do Hermes Desktop e Webapp (`desktop/plugin.js` com **467 KB**, compatível também com shells sem `readPluginSource`), quadro isolado vivo no Portal Atlas e Atlas Desktop (sem título duplicado em molduras aninhadas), aba **Atlas** no dashboard web (`dashboard/dist/index.js` com **360 KB**), aplicativo independente (`hermes atlas serve`), resumo em texto no terminal e nos mensageiros (Telegram, WhatsApp, Discord), e página HTML em anexo (`~570 KB`) quando você pedir.
- **Bonito, acessível e bilíngue**: tema Atlas claro e escuro (ou as variáveis nativas de tema do Hermes), respeito a `prefers-reduced-motion`, navegação por teclado, anúncios para leitores de tela e suporte completo a **português (`pt-BR`) e inglês (`en`)**.
- **Leve e seguro**: zero dependências Python ou Node para instalar; inicialização em ~19 ms; renderizador GFM próprio (`SafeMarkdown`) sem HTML bruto; CSP por hash SHA-256 sem acesso à rede na página exportada. Veja [Segurança](docs/SECURITY.md).

---

## As 9 Categorias e 77 Tipos de Bloco

Os blocos marcados com `*` (**21 tipos**) mantêm estado interativo bidirecional lido por `atlas_get` e resumido automaticamente em linguagem natural. Consulte os campos e exemplos completos no **[Catálogo dos 77 Blocos na Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)**.

| Categoria | Qtd. | Tipos de bloco (`type`) |
| --- | :---: | --- |
| **Texto e formatação** (`text`) | 9 | `text`, `heading`, `callout`, `quote`, `markdown`, `equation`, `badges`, `facts`, `article` |
| **Layout e organização** (`layout`) | 7 | `tabs`, `accordion`, `cards`, `columns`, `carousel`, `steps_list`*, `table`* |
| **Formulários** (`forms`) | 8 | `form`*, `short_answer`*, `long_answer`*, `number_input`*, `date_picker`*, `date_range`*, `single_choice`*, `multi_choice`* |
| **Controles interativos** (`controls`) | 10 | `checklist`*, `checklist_group`*, `flashcards`*, `toggle`*, `slider`*, `rating`*, `segmented`*, `poll`*, `quiz`*, `timer` |
| **Visualização de dados** (`data`) | 18 | `metric`, `chart`, `series`, `donut`, `pie`, `scatter`, `bubble`, `radar`, `heatmap`, `histogram`, `waterfall`, `funnel`, `gauge`, `progress`, `sparkline`, `ranking`, `treemap`, `dashboard` |
| **Mídia e conteúdo visual** (`media`) | 5 | `image`, `gallery`, `video`, `audio`, `diagram` |
| **Informações conectadas** (`info`) | 10 | `map`, `places`, `route`, `product`*, `collection`*, `entity`, `bibliography`, `glossary`, `timeline`, `comparison` |
| **Aplicações e documentos** (`apps`) | 6 | `document`*, `code`, `calculator`*, `kanban`*, `decision_tree`*, `budget_planner`* |
| **Planejamento** (`planning`) | 4 | `gantt`*, `calendar`, `matrix`*, `tree` |

---

## Instalar

Requer **Hermes Agent `0.21.0`** ou mais recente (**`0.23.6+`** recomendado para suporte multi-perfil completo via RPC no Desktop/Webapp e `/atlas` imediato). Não é preciso Node.js nem pacotes Python extras: os bundles da interface já vêm compilados no repositório.

```sh
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable
```

Sem `--enable`, o Hermes instala o plugin desligado; ative com `hermes plugins enable atlas-intelligent-ui`. Cada perfil do Hermes possui seus próprios plugins e sua biblioteca isolada: para usar em outros perfis (como `atlas-ai`, `atlas-code`, `atlas-docs`), instale neles com `hermes -p <perfil> plugins install sesantanajr/hermes-atlas-intelligent-ui --enable`.

- **Hermes Desktop e Webapp**: em **Capacidades → Plugins**, ative as duas chaves da linha **Atlas Intelligent UI**: **Agente** (ferramentas, `/atlas` e skill) e **Desktop** (canvas vivo na conversa e página **Atlas** na barra lateral). Após instalar pelo terminal, clique em **Reescanear** e ligue a chave **Desktop**.
- **Portal Atlas Web e Atlas Desktop**: funcionam automaticamente assim que o plugin está habilitado no perfil do bot — toda resposta com `::atlas{…}` abre o quadro interativo sincronizado ao tema e à caixa de mensagem.
- **Dashboard web**: recarregue o navegador para exibir a aba **Atlas** (se rodar como serviço `systemd`, reinicie `hermes-dashboard.service` na primeira instalação).
- **Lista explícita de toolsets**: se seu `config.yaml` define `platform_toolsets`, inclua `atlas` (`hermes tools enable atlas --platform cli`).

Conferir saúde (13 verificações), atualizar e remover:

```sh
hermes plugins doctor atlas-intelligent-ui
hermes atlas doctor --live
hermes plugins update atlas-intelligent-ui
hermes plugins remove atlas-intelligent-ui   # preserva a biblioteca em plugin-data/atlas-intelligent-ui
```

Vindo da versão `1.0` (`hermes-atlas`)? Veja [Migração](docs/MIGRATION.md#da-10-para-a-11): reinstale uma única vez e execute `hermes atlas migrate` para copiar sua biblioteca e opções automaticamente.

---

## Usar

Peça naturalmente, como pediria a um colega:

- *“Monte um painel da migração para o Microsoft 365 com indicadores, cronograma Gantt, custos e matriz de riscos.”*
- *“Compare três notebooks de até R$ 6.500 num canvas, com tabela pesquisável e pontuação para cada um.”*
- *“Organize minhas tarefas da semana numa matriz de urgência e importância.”*
- *“Crie um calendário de estudos para a prova AZ-104 com flashcards e um simulado.”*
- *“Transforme este CSV num gráfico de séries por mês com metas.”* (com o arquivo anexado)

A skill `atlas-intelligent-ui:canvas` orienta o agente sobre quando criar um canvas, quais blocos combinar e como atualizá-lo sem recriar do zero:

| Onde você conversa | O que aparece |
| --- | --- |
| **Hermes Desktop / Webapp** (com extensão ligada) | Canvas vivo dentro da resposta (`InlineCanvas`), com rascunho automático, exportações e **Enviar alterações ao chat**, além da página **Atlas** na barra lateral. |
| **Hermes Desktop** (sem extensão) | Cartão com a página interativa do canvas aberta na pré-visualização. |
| **Portal Atlas Web, Atlas Desktop e bots via API** | A linha `::atlas{…}` vira um quadro isolado (`iframe` sandbox) que ajusta a altura automaticamente, acompanha o tema claro/escuro, salva o estado da conversa e oferece **Enviar alterações ao Atlas**. Veja o [protocolo do quadro](docs/ARCHITECTURE.md#o-canvas-enquadrado-por-outro-app). |
| **Dashboard web e `hermes atlas serve`** | Aba **Atlas** (ou app em `127.0.0.1:7331`): biblioteca, catálogo dos 77 blocos e conversa durável via Runs API com o canvas aberto ao lado. |
| **Terminal (CLI e TUI)** | Resumo conciso em texto. `/atlas show <id>` exibe o canvas inteiro em Markdown. |
| **Telegram, WhatsApp, Discord e outros** | Resumo em texto. Peça *“me mande o canvas”* e o agente anexa a página HTML autossuficiente, que abre interativa no celular ou computador. |

![O mesmo canvas enquadrado na conversa de um app de chat, no tema escuro](docs/screenshots/chat-frame-dark.png)

### Interagir com o canvas

| | |
| --- | --- |
| ![Gráfico de séries com mira vertical interativa e barra de leitura ao vivo](docs/screenshots/canvas-series.png) | ![Cronograma com controle de progresso da tarefa aberta e nota pessoal presa ao bloco](docs/screenshots/canvas-gantt-note.png) |
| **Séries com mira interativa (`1.2.1`)**: passe o cursor ou navegue pelo teclado para comparar todas as séries naquela data na barra de leitura ao vivo, ou alterne entre gráfico e tabela. | **Cronograma interativo e notas por bloco**: clique no nome ou na barra da tarefa no `gantt` para ajustar o progresso (`0%`–`100%`) e prenda notas pessoais (`state.note`) em qualquer cartão. |
| ![Busca rápida ao vivo filtrando os blocos do canvas e tabela com linha adicionada](docs/screenshots/canvas-filter.png) | ![Tabela com célula editada, linha adicionada, totais e o menu do bloco aberto](docs/screenshots/canvas-table.png) |
| **Busca rápida sem acentos**: em painéis com quatro ou mais blocos, filtre ao vivo por títulos, notas e dados, ou recolha/expanda todos de uma vez. | **Tabela editável inteligente**: clique duplo numa célula (`Tab` e setas navegam, `Escape` cancela), **+ Nova linha**, datas cronológicas sem soma indevida, totais por coluna e menu de ações. |
| ![Matriz de riscos com cartões arrastáveis entre quadrantes](docs/screenshots/canvas-matrix.png) | ![Calendário do mês com eventos e o detalhe de um evento aberto](docs/screenshots/canvas-calendar.png) |
| **Matriz de prioridades**: arraste cartões entre os quatro quadrantes (ou mova pelas setas do teclado). O agente lê onde cada item ficou. | **Calendário responsivo**: navegue entre meses e abra detalhes de janelas e marcos; em telas estreitas transforma-se em agenda. |

![Alterações do canvas resumidas na caixa de mensagem do chat](docs/screenshots/chat-frame-changes.png)
**Enviar alterações ao chat**: em todas as superfícies interativas (Hermes Desktop, Portal Atlas, Atlas Desktop e painel do Dashboard), o resumo legível de notas, progresso, linhas, marcações e escolhas entra na sua caixa de mensagem para você revisar e enviar.

O canvas também acompanha automaticamente o tema claro:

![O canvas no tema claro](docs/screenshots/chat-frame-light.png)

### Comandos

Em qualquer conversa (responde na hora mesmo durante execuções ativas no Hermes `0.23+`):

```text
/atlas                                        resumo da biblioteca e canvases recentes
/atlas list [texto]                           buscar por título (sem diferenciar acentos)
/atlas show <id ou título> [revisão]          ver o canvas completo em Markdown
/atlas export <id ou título> [html|md|json]   exportar e receber o arquivo
```

No terminal: `hermes atlas status`, `list`, `show`, `export`, `doctor [--live]`, `migrate` e `serve`. Este último abre o Atlas como aplicativo independente em `http://127.0.0.1:7331` (apenas loopback, lendo `API_SERVER_KEY` do `.env` do perfil; veja [Desenvolvimento](docs/DEVELOPMENT.md#app-independente-como-serviço)).

![A aba Atlas no dashboard web do Hermes, com o canvas aberto ao lado](docs/screenshots/dashboard.png)

![A página Atlas no Hermes Desktop, no tema escuro: descobrir, biblioteca, catálogo de blocos e o canvas aberto ao lado](docs/screenshots/desktop-atlas-page.png)

---

## Configurar

```sh
hermes plugins config atlas-intelligent-ui
```

Todas as opções já iniciam no modo recomendado:

| Opção | Padrão | O que faz |
| --- | --- | --- |
| `reply_style` | `auto` | Como o canvas entra na resposta: `auto` escolhe pela superfície e pelo cliente do turno; `file` sempre anexa a página HTML; `directive` sempre usa `::atlas{…}`; `text` responde apenas em texto. |
| `context_hints` | `true` | Avisa o agente, uma única vez por alteração, quando você modifica um canvas criado naquela sessão. |
| `resources_tool` | `true` | Habilita `atlas_resources` (leitura de disco, RAM, swap e carga da máquina do Hermes). |
| `locale` | `auto` | Idioma de `/atlas`, `hermes atlas` e exportações: `auto` (segue o Hermes/host), `pt-BR` ou `en`. |

O chat embutido da aba do dashboard e do app independente usa o servidor de API do Hermes (`API_SERVER_ENABLED=true` e `API_SERVER_KEY` no `.env` do perfil; padrão `http://127.0.0.1:8642/v1` ou `/p/<perfil>/v1`). Canvases na conversa, biblioteca e ferramentas funcionam mesmo sem ele.

---

## Ferramentas do Agente

| Ferramenta | Para quê |
| --- | --- |
| `atlas_components` | Lista os 77 tipos de bloco, filtra por categoria, pesquisa em PT/EN com sinônimos ou devolve schema + exemplo de até 6 tipos por chamada. |
| `atlas_render` | Cria um canvas (até 32 blocos), valida com dicas claras de correção, salva a revisão `1` e informa como apresentá-lo na superfície atual. |
| `atlas_update` | Aplica até 40 operações atômicas (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) preservando rascunhos ao vivo do usuário. |
| `atlas_get` | Lê um canvas (`full`, `outline` ou `text`) com todo o estado atual do usuário (marcações, células editadas, novas linhas, notas, progresso e layout). |
| `atlas_list` | Busca na biblioteca do perfil ativo sem diferenciar maiúsculas ou acentos. |
| `atlas_export` | Grava o canvas (incluindo rascunhos ao vivo) em HTML interativo, Markdown ou JSON e devolve a linha `MEDIA:` para anexar. |
| `atlas_resources` | Mede disco, memória disponível, swap, CPUs e carga da máquina do Hermes (somente leitura). |

Detalhes completos de parâmetros e respostas em [docs/TOOLS.md](docs/TOOLS.md) e na [Wiki de Ferramentas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Ferramentas-Comandos-e-Skill).

---

## Seus Dados e Privacidade

Tudo permanece localmente em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/`: a biblioteca SQLite em modo WAL (`atlas.db`, com revisões imutáveis, rascunhos e conversas) e as 60 exportações mais recentes (`exports/`). Cada perfil do Hermes tem sua própria pasta isolada, acessível apenas pelo usuário do sistema. Nenhum dado ou telemetria é enviado a terceiros.

---

## Documentação e Wiki

### Wiki Oficial no GitHub
- **[Início da Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[English Guide](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide)**
- **[Instalação e Primeiros Passos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Instalacao-e-Primeiros-Passos)** · **[Superfícies: Hermes e Atlas UI](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Superficies-Hermes-e-Atlas-UI)**
- **[Catálogo Completo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)** · **[Interatividade, Ida e Volta e Exportação](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Interatividade-Ida-e-Volta-e-Exportacao)**
- **[Ferramentas, Comandos e Skill](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Ferramentas-Comandos-e-Skill)** · **[Configuração, Perfis e Diagnóstico](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Configuracao-Perfis-e-Diagnostico)**
- **[Arquitetura e Protocolo do Quadro](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Arquitetura-e-Protocolo-do-Quadro)** · **[Segurança e Privacidade](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Seguranca-e-Privacidade)**
- **[Migração e Atualização](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Migracao-e-Atualizacao)** · **[Desenvolvimento, Testes e Contribuição](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Desenvolvimento-Testes-e-Contribuicao)**

### Documentos no Repositório
- [Arquitetura](docs/ARCHITECTURE.md) · [Compatibilidade](docs/COMPATIBILITY.md) · [Ferramentas](docs/TOOLS.md) · [Segurança](docs/SECURITY.md) · [Migração](docs/MIGRATION.md) · [Desenvolvimento](docs/DEVELOPMENT.md) · [Histórico de versões](CHANGELOG.md)

---

## Licença

[MIT](LICENSE) © 2026 sesantanajr. Hermes Agent é um projeto da Nous Research; o Atlas Intelligent UI é um plugin da comunidade, sem vínculo oficial.
