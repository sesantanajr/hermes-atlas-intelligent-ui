![Atlas Intelligent UI — Canvases interativos para Hermes Agent e Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Crie e edite painéis, tabelas, cronogramas e miniaplicativos dentro do Hermes. O agente consegue ler as mudanças do canvas e continuar o trabalho.**

**[🇺🇸 Read in English](README.md)** · **🇧🇷 Português** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[80 blocos](skills/canvas/references/shapes.md)** · **[📋 Changelog](CHANGELOG.md)**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
[![Hermes 1.0.x](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/hermes-1.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/hermes-1.yml)
![Versão](https://img.shields.io/badge/vers%C3%A3o-2.0.0-0b7a5c)
![Catálogo](https://img.shields.io/badge/cat%C3%A1logo-80%20blocos-0f766e)
[![Hermes Agent 1.0.0–1.0.8](https://img.shields.io/badge/Hermes%20Agent-1.0.0%20to%201.0.8-1f2937)](docs/COMPATIBILITY.md)
![Dependências: nenhuma](https://img.shields.io/badge/depend%C3%AAncias-nenhuma%20%28Hermes%20core%29-555)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-64748b)](LICENSE)

---

## Como experimentar o Atlas 2.0

**[Baixar a galeria interativa dos 80 blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/releases/download/v2.0.0/Atlas-2.0.0-Galeria.html)** · [Versão 2.0.0 e arquivos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/releases/tag/v2.0.0)

Abra o arquivo HTML no navegador. A galeria funciona sem servidor e exporta os exemplos em JSON para a biblioteca do Atlas.

Abra **Atlas → Descobrir → Abrir modelo**. O exemplo usa oito semanas de dados fictícios. Compare as entregas com a meta, inverta os eixos da tabela, altere os pesos de decisão e marque uma tarefa. Salve uma versão e abra **Apresentar** para percorrer os sete blocos com as setas do teclado.

- **Montagem**. Selecione **Combinar blocos** e pesquise por nome ou tipo. A seleção mantém a ordem entre buscas. Cada canvas comporta até 32 blocos.
- **Edição**. Use o menu de cada bloco para editar dados, duplicar ou excluir. A aba JSON valida a estrutura antes de aplicar. O histórico permite desfazer mudanças locais.
- **Análise**. `pivot` agrupa valores por linha e coluna. `dumbbell` mostra a diferença entre duas medições. `scorecard` recalcula a classificação conforme os pesos. Os controles também influenciam a tabela exportada.
- **Continuidade**. Ao abrir a versão mais recente da biblioteca, o Atlas pode recuperar o rascunho da conversa. Se outra janela tiver alterado o rascunho, preserve o seu trabalho exportando JSON antes de reabrir a versão atual.

Os 80 tipos estão disponíveis assim que o plugin é habilitado. Os controles do agente e da interface continuam sob responsabilidade do Hermes. Confira as [versões testadas e os limites](docs/COMPATIBILITY.md) e as [assinaturas dos blocos](skills/canvas/references/shapes.md).

![Modelo interativo do Atlas 2.0 com metas e entregas semanais](docs/screenshots/studio-2.png)

## O que o Atlas Intelligent UI faz?

Em chats comuns de IA, respostas ricas viram blocos longos de texto estático, capas externas quebradas ou tabelas cortadas ao meio. Sempre que você quer ajustar um número, marcar tarefas concluídas, repriorizar riscos ou simular um orçamento, precisa explicar tudo de novo por escrito.

O **Atlas Intelligent UI 2.0.0** oferece 80 tipos de bloco para os chats compatíveis do Hermes e do Atlas. A seleção considera o pedido e as preferências de apresentação.

1. **Você pergunta naturalmente** — *"Melhores filmes já lançados em 2026"*, *"Compare Claude vs GPT-5 vs Gemini"* ou *"Monte o painel da migração Microsoft 365 com indicadores, ritmo semanal, ondas, custos e riscos"*.
2. **Seleção de blocos** — o plugin sugere uma composição curta. Para consultar os nomes disponíveis por categoria, use `atlas_components(format="index")`.
3. **Pôsteres `2:3` automáticos embutidos + cartões editoriais** — o motor universal de capas em 4 estágios resolve pôsteres reais de filmes, séries, álbuns e livros (Wikimedia PT/EN + Apple iTunes BR/US + OpenLibrary + ponte SearXNG local + reparo de URLs quebradas) e embute miniaturas WebP/PNG `data:image/` verificadas (`0` tokens base64 enviados de volta ao LLM), garantindo imagens nítidas mesmo sob CSP `sandbox` estrito e em exportações offline.
4. **Você interage e tudo volta ao agente** — edite células com clique duplo ou `Tab`, crie novas linhas com recálculo instantâneo, ajuste o progresso no Gantt (`0%`–`100%`), prenda notas pessoais em qualquer bloco, arraste cartões na matriz 2×2 e inspecione séries com mira interativa. Suas edições ficam em `live_state`, avisam o modelo na mensagem seguinte via `pre_llm_call` e são preservadas em `atlas_update` (`patch_block`).

```mermaid
flowchart LR
  U["Você pergunta no chat"] --> H["Gancho pre_llm_call<br/>(Intenção Visual + Busca ao Vivo + Diffs)"]
  H --> A["Hermes Agent v1.0"]
  A -- "atlas_render / atlas_update (80 Blocos + Pôsteres 4 Estágios)" --> C["Canvas Interativo Integral"]
  C -- "Edições, notas, células, progresso e escolhas" --> S[("Biblioteca SQLite WAL + Rascunho Vivo")]
  S -- "Delta enxuto + atlas_get (0 tokens base64)" --> H
```

---

## O que mudou na versão 1.7.0

Use `atlas_components(format="plan", q="dashboard de vendas")` para obter só os campos de até três blocos. Para consultar até seis tipos conhecidos, passe os nomes em `types`. Os outros formatos de consulta continuam disponíveis. O agente distingue mapas de calor, mapas mentais e mapas geográficos.

Use `atlas_get(id=canvas_id, view="changes")` para comparar um rascunho com a revisão salva mais recente. A resposta traz os identificadores afetados e um resumo curto, sem consumir a notificação. Se uma gravação bem-sucedida indicar `refresh_required`, reabra a área de trabalho antes de editar de novo. A revisão já foi salva.

## O que mudou na versão 1.6.0

Pedidos de gráficos, mapas, estudo, fluxogramas e pesquisa recebem sugestões específicas. O agente pode reutilizar resultados já verificados. O modo de texto e os canais sem suporte a canvas continuam em texto. As capas compartilham um prazo de 3,5 segundos. O conteúdo principal continua disponível quando uma imagem demora.

## Recursos da versão 1.4.0

![Curadoria de filmes de 2026 no Atlas Intelligent UI v1.4.0 com pôsteres 2:3 resolvidos automaticamente em 4 estágios, selos de plataforma, destaques comentados, pílula bfi.org.uk +3 e tabela de 15 linhas sem cortes](docs/screenshots/curation-2026-showcase.png)

| O que a `v1.4.0` entrega na prática | Engenharia por trás |
| --- | --- |
| **100% dos recursos ativados por padrão** | `proactive_visual_routing`, `auto_thumbnails`, `inline_thumbnails`, `context_hints`, `resources_tool` e `reply_style: "auto"` já vêm **ligados de fábrica** em qualquer perfil novo ou atualizado. |
| **Roteador Proativo Visual e de Atualidade (`< 0,15 ms`)** | `hermes_atlas/agent/intent.py` detecta curadorias/rankings, comparações, roteiros/cronogramas, dashboards, calculadores e perguntas de atualidade mesmo antes de `atlas.db` existir (permanecendo silencioso no WhatsApp/Telegram, voz e conversas casuais). |
| **Motor Universal de Pôsteres e Capas em 4 Estágios** | `hermes_atlas/agent/thumbnails.py` resolve e cura URLs mortas via Wikimedia PT/EN (`pilicense=any`), Apple iTunes Search API (BR/US `600x600bb`), OpenLibrary Covers e SearXNG local, convertendo imagens verificadas em WebP/PNG `data:image/` (`<= 96 KB` por item). O `Store` reserva orçamento dedicado de `768 KB` para pôsteres inline (mantendo `256 KB` estritos para texto), enquanto `compact.py` troca base64 por `[inline-poster]` (`0` tokens desperdiçados no LLM). |
| **Cartões `collection` Editoriais & Pílula de Fontes** | `CollectionItem` ganha faixa `highlight` (*Destaque: …*), selo `badge` (*Prime Video*, *Cinemas · IMAX 70mm*), ênfase `*itálico*`/`**negrito**`, remoção automática de numeração duplicada, carregamento imediato e pílula compacta de fontes no topo (`bfi.org.uk +3`). |
| **Todos os 77 Blocos Integrais e Sem Cortes** | Fim de cortes e barras de rolagem internas prematuras: tabelas exibem até **30 linhas inteiras**, quadros crescem livremente até `16.000 px` (`2 MiB` por revisão, `1 MiB` de estado salvo, `loading="eager"`) e `desktop/plugin.js` mantém **`494 KB`** (abaixo do limite de `512 KiB` do Hermes Desktop). |
| **Ida e Volta Sem Perdas & Doctor Multi-Perfil** | `patch_block` edita campos ou adiciona linhas sem regerar o bloco; `hermes atlas doctor --live` executa **14 verificações**, incluindo `profile fleet` e detecção de symlinks/metadados defasados para que `hermes plugins update` funcione em todos os perfis. |

![Conversa real no Hermes Desktop com canvas interativo, mira em gráfico de séries e envio de alterações ao chat](docs/screenshots/desktop-conversation.png)

---

## Instalação Rápida e Atualização

O mínimo declarado é o Hermes Agent `0.21.0`. A série `1.0.0` a `1.0.8` tem testes de integração. As interfaces vêm compiladas. Não é preciso instalar Node para usar o plugin.

```sh
# Instalar diretamente pelo GitHub (ou Hermes Plugin Catalog)
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Opcional) Instalar em outros perfis do Hermes — use sempre instalação real por perfil, nunca symlinks
hermes -p atlas-ai plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# Atualizar pela origem configurada
hermes plugins update atlas-intelligent-ui
hermes -p atlas-ai plugins update atlas-intelligent-ui

# Verificar saúde completa (14 checagens ao vivo)
hermes atlas doctor --live
```

- **Hermes Desktop e Webapp**: em **Capacidades → Plugins**, ative as duas chaves de **Atlas Intelligent UI** (**Agente** + **Desktop**). Se instalou ou atualizou com o app aberto, clique em **Reescanear**.
- **Dashboard Web (`hermes dashboard`)**: recarregue a página para exibir a aba **Atlas**.
- **Portal Atlas Web e Atlas Desktop (`::atlas{…}`)**: funcionam automaticamente assim que o plugin está ativo no perfil — cada diretiva `::atlas{…}` abre o quadro interativo imediato sincronizado ao tema escuro/claro e à caixa de mensagem.
- **Importante sobre múltiplos perfis (`-p`)**: o Hermes recusa `hermes plugins update` quando `plugins/atlas-intelligent-ui` é um link simbólico (`is a link to ..., outside the plugins directory`). Mantenha sempre clones Git reais em cada perfil; `hermes atlas doctor` avisa na hora se encontrar algum symlink ou `.install-metadata.json` defasado ([Guia de Atualização e Migração](docs/MIGRATION.md)).

---

## Vitrine Real em Cada Superfície

### 1. Hermes Desktop, Dashboard Web & Catálogo de 80 Blocos

Um mesmo workspace React adapta-se às variáveis nativas de tema de cada host, conectado ao servidor do Hermes e exibindo biblioteca, histórico de conversas e catálogo interativo:

| Página Atlas no Hermes Desktop (tema escuro, `v1.4.0`) | Aba Atlas no Dashboard Web do Hermes (`v1.4.0`) |
| --- | --- |
| ![Página Atlas no Hermes Desktop com conversas recentes e canvas aberto](docs/screenshots/desktop-atlas-page.png) | ![Aba Atlas no Dashboard Web do Hermes conectada ao vivo](docs/screenshots/dashboard.png) |

![Catálogo interativo dos 77 blocos lado a lado com um simulador FinOps aberto](docs/screenshots/canvas-catalog.png)

### 2. Atlas Desktop & Portal Atlas Web (`::atlas{…}`)

Nos clientes Atlas, a resposta do agente abre um quadro isolado (`iframe sandbox`) que dimensiona sua altura integral até `16.000 px`, acompanha o tema escuro/claro, suprime títulos duplicados na moldura dupla do Atlas Desktop e prepara o resumo de alterações para revisão na caixa de mensagem:

| Atlas Desktop (`Hermes 1.0.0`, moldura sem título duplicado) | Portal Atlas Web (tema escuro) |
| --- | --- |
| ![Janela real do Atlas Desktop com simulador FinOps e gráfico Waterfall](docs/screenshots/atlas-desktop-chat.png) | ![Conversa no Portal Atlas Web em tema escuro com indicadores e séries](docs/screenshots/chat-frame-dark.png) |
| **Portal Atlas Web (tema claro)** | **Ida e volta: alterações prontas na caixa de mensagem (`v1.4.0`)** |
| ![Conversa no Portal Atlas Web em tema claro](docs/screenshots/chat-frame-light.png) | ![Resumo detalhado das alterações do usuário inserido na caixa de mensagem](docs/screenshots/chat-frame-changes.png) |

---

## Interatividade Real nos Blocos

| | |
| --- | --- |
| ![Gráfico de séries com mira vertical interativa e barra de leitura ao vivo](docs/screenshots/canvas-series.png) | ![Cronograma Gantt com controle deslizante de progresso em 85% e nota presa ao bloco](docs/screenshots/canvas-gantt-note.png) |
| **Séries com mira ao vivo (`series`)**: passe o cursor ou navegue pelo teclado para comparar todas as séries naquela data na barra inferior, ou alterne para tabela. | **Cronograma e notas pessoais (`gantt` + `state.note`)**: clique no nome ou na barra da tarefa para ajustar o progresso (`0%`–`100%`) e prenda anotações em qualquer cartão. |
| ![Filtro ao vivo do canvas isolando a tabela editada com nova linha](docs/screenshots/canvas-filter.png) | ![Tabela editável com menu elevado opaco, nova linha e somas automáticas](docs/screenshots/canvas-table.png) |
| **Busca rápida sem acentos**: em painéis com 4+ blocos, filtre títulos, notas e células em tempo real ou recolha tudo de uma vez. | **Tabela editável inteligente (`table`)**: exibe até 30 linhas inteiras sem corte; edite células (`Tab` e setas), adicione linhas, ordene datas sem soma falsa e exporte CSV. |
| ![Simulador de orçamento mensal, gráfico de cascata e quadro Kanban FinOps](docs/screenshots/canvas-finops-apps.png) | ![Matriz 2x2 de riscos com cartões arrastáveis entre quadrantes](docs/screenshots/canvas-matrix.png) |
| **Mini-apps declarativos (`budget_planner`, `waterfall`, `kanban`)**: simule quantidades frente a um teto de gastos, visualize decomposição financeira e mova tarefas da sprint. | **Matriz 2×2 (`matrix`)**: arraste riscos ou prioridades entre quadrantes (ou use as setas do teclado); o agente lê onde cada cartão ficou. |

![Calendário operacional mensal com detalhe da janela de corte MX DNS aberto](docs/screenshots/canvas-calendar.png)

---

## Catálogo das 9 Categorias e 80 Blocos

Os tipos marcados com `*` preservam escolhas para o agente. Veja a [referência atual do catálogo](skills/canvas/references/shapes.md).

| Categoria | Qtd. | Tipos de bloco (`type`) |
| --- | :---: | --- |
| **Texto e formatação** (`text`) | 9 | `text`, `heading`, `callout`, `quote`, `markdown`, `equation`, `badges`, `facts`, `article` |
| **Layout e organização** (`layout`) | 7 | `tabs`, `accordion`, `cards`, `columns`, `carousel`, `steps_list`*, `table`* |
| **Formulários** (`forms`) | 8 | `form`*, `short_answer`*, `long_answer`*, `number_input`*, `date_picker`*, `date_range`*, `single_choice`*, `multi_choice`* |
| **Controles interativos** (`controls`) | 10 | `checklist`*, `checklist_group`*, `flashcards`*, `toggle`*, `slider`*, `rating`*, `segmented`*, `poll`*, `quiz`*, `timer` |
| **Visualização de dados** (`data`) | 21 | `metric`, `chart`, `series`, `donut`, `pie`, `scatter`, `bubble`, `radar`, `heatmap`, `histogram`, `waterfall`, `funnel`, `gauge`, `progress`, `sparkline`, `ranking`, `treemap`, `dashboard`, `pivot`*, `dumbbell`*, `scorecard`* |
| **Mídia e visual** (`media`) | 5 | `image`, `gallery`, `video`, `audio`, `diagram` |
| **Informações conectadas** (`info`) | 10 | `map`, `places`, `route`, `product`*, `collection`*, `entity`, `bibliography`, `glossary`, `timeline`, `comparison` |
| **Aplicações e documentos** (`apps`) | 6 | `document`*, `code`, `calculator`*, `kanban`*, `decision_tree`*, `budget_planner`* |
| **Planejamento** (`planning`) | 4 | `gantt`*, `calendar`, `matrix`*, `tree` |

### Exemplo de JSON declarativo (`atlas_render`)

```json
{
  "title": "Melhores Filmes Lançados em 2026",
  "sources": [{ "title": "Sight and Sound — BFI 2026", "url": "https://www.bfi.org.uk/sight-and-sound" }],
  "blocks": [
    {
      "type": "collection",
      "id": "destaques",
      "title": "Os que mais recomendo em 2026",
      "items": [
        {
          "id": "odisseia",
          "title": "A Odisseia",
          "badge": "Cinemas · IMAX 70mm",
          "score": 9.4,
          "description": "*The Odyssey* — Épico dirigido por Christopher Nolan com **Matt Damon** e **Zendaya**.",
          "highlight": "Destaque: primeiro longa rodado 100% com as novas câmeras IMAX 70mm silenciosas.",
          "metadata": { "Título original": "The Odyssey", "Direção": "Christopher Nolan", "Ano": "2026" }
        }
      ]
    },
    {
      "type": "table",
      "id": "ranking",
      "title": "Ranking completo de 2026",
      "columns": ["#", "Filme", "Direção", "Crítica", "Onde assistir"],
      "rows": [["1", "A Odisseia (The Odyssey)", "Christopher Nolan", "94%", "Cinemas · IMAX"]]
    }
  ]
}
```

---

## Ferramentas do Agente, Comandos e Configuração

### As 7 ferramentas do toolset `atlas`

| Ferramenta | Finalidade |
| --- | --- |
| `atlas_components` | Lista os 80 blocos, filtra por categoria, busca em PT/EN por sinônimos ou devolve assinatura compacta `shape` (~93% menor que JSON Schema bruto) + exemplo de até 6 tipos. |
| `atlas_render` | Resolve/cura automaticamente pôsteres `2:3` em `collection` e `entity` (4 estágios), normaliza aliases, valida e grava a revisão `1` (até 32 blocos), orientando como exibi-lo na superfície ativa. |
| `atlas_update` | Aplica até 40 operações atômicas (`patch_block`, `add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) preservando rascunhos ao vivo (`live_state`). |
| `atlas_get` | Lê o canvas (`full`, `outline` ou `text`) fundido ao estado atual do usuário (trocando pôsteres base64 por `[inline-poster]` para gastar `0` tokens). |
| `atlas_list` | Pesquisa canvases na biblioteca do perfil sem diferenciar maiúsculas ou acentos. |
| `atlas_export` | Exporta o canvas (com rascunhos ao vivo e pôsteres inline) em `html`, `markdown` ou `json` e devolve `MEDIA:<caminho>`. |
| `atlas_resources` | Mede disco, RAM disponível, swap, CPUs e carga da máquina do Hermes (somente leitura). |

### As 7 opções de configuração (100% ativas por padrão)

| Opção | Padrão | Valores | Finalidade |
| --- | :---: | --- | --- |
| `proactive_visual_routing` | `true` | `true` / `false` | Roteador proativo (`< 0,15 ms`) de intenção visual e busca ao vivo em `pre_llm_call` nas superfícies com canvas. |
| `auto_thumbnails` | `true` | `true` / `false` | Busca automática em 4 estágios e cura de URLs quebradas de pôsteres/capas em blocos `collection` e `entity`. |
| `inline_thumbnails` | `true` | `true` / `false` | Converte miniaturas resolvidas em WebP/PNG `data:image/` para que quadros `sandbox` e exportações offline nunca fiquem sem capa. |
| `context_hints` | `true` | `true` / `false` | Avisa o agente automaticamente no próximo turno após você alterar um canvas da sessão. |
| `resources_tool` | `true` | `true` / `false` | Habilita a ferramenta somente-leitura `atlas_resources`. |
| `reply_style` | `auto` | `auto`, `file`, `directive`, `text` | Adapta automaticamente a entrega ao Desktop/Webapp, Portal/Desktop Atlas, terminal ou mensageiros. |
| `locale` | `auto` | `auto`, `pt-BR`, `en` | Idioma de `/atlas`, `hermes atlas` e exportações (`auto` segue o Hermes/host). |

### Comandos na conversa e no terminal

```text
# Em qualquer conversa (responde na hora mesmo com execução em andamento no Hermes 0.23+ / 1.0)
/atlas                                        resumo e canvases recentes
/atlas list [termo]                           buscar por título (sem acentos)
/atlas show <id ou título> [revisão]          exibir em Markdown completo
/atlas export <id ou título> [html|md|json]   exportar e anexar arquivo

# No terminal
hermes atlas status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui
```

---

## Transparência (Disclosure)

- **Rede e telemetria:** Zero telemetria. O HTML exportado (`viewer.html`) fixa seu script por hash SHA-256 (`default-src 'none'`). Quando o agente chama `atlas_render` ou `atlas_update` com blocos `collection` ou `entity` e `auto_thumbnails` está ativo (padrão `true`; desativável com `auto_thumbnails: false`), o backend consulta APIs públicas de capas (Wikimedia, Apple iTunes Search, OpenLibrary Covers ou um `SEARXNG_URL` local configurado) para resolver pôsteres ausentes/quebrados e os embute como WebP/PNG verificado (`inline_thumbnails: true`) para que o navegador não faça chamadas externas.
- **Sem auto-atualização e sem leitura de arquivos de credenciais:** Nunca baixa código executável e nunca lê arquivos `.env` ou `auth.json`. Dentro do Hermes, chaves e configurações vêm exclusivamente por `agent.secret_scope.get_secret` e pelos transportes autenticados do próprio Hermes.
- **Dados gravados:** Canvases, revisões (`256 KB` para prosa/dados puros, até `768 KB` com pôsteres inline validados), rascunhos vivos (`live_state`) e vínculos de sessão ficam isolados por perfil em SQLite (`WAL`) em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db`. `atlas_export` grava `.html`, `.md` ou `.json` em `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/exports/` (mantendo os 60 mais recentes).
- **Leituras fora dos dados do plugin:** `atlas_resources` (desativável com `resources_tool: false`) lê disco, memória, swap, CPUs, carga e uptime locais (`/proc/meminfo`, `/proc/stat`, `/proc/uptime`, `os.statvfs`). `hermes atlas doctor` lê `config.yaml` e os arquivos `plugin.yaml` / `.install-metadata.json` dos perfis irmãos em modo estritamente somente-leitura.
- **Superfícies Hermes e ações sob controle do usuário:** Registra 7 tools (`atlas_*`), 1 hook `pre_llm_call` (roteamento visual/atualidade + delta único de edições do usuário), `/atlas`, `hermes atlas`, extensão Desktop + rota `/atlas` (`desktop/plugin.js`, `478 KiB`), aba no Dashboard Web + rotas `/api/plugins/atlas-intelligent-ui/` e handler RPC no Gateway (`plugin.atlas-intelligent-ui.http`, restrito às próprias rotas). Botões e formulários nunca executam código nem enviam mensagens sozinhos — apenas preparam texto puro na sua caixa de mensagem.
- **Servidor local opcional:** `hermes atlas serve` inicia manualmente um servidor FastAPI restrito a loopback (`127.0.0.1`) protegido por token aleatório de 256 bits por inicialização.

---

## Documentação Completa (Wiki PT-BR & English)

| 🇧🇷 Wiki em Português | 🇺🇸 Wiki in English | 📁 Docs no Repositório |
| --- | --- | --- |
| [Início da Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Wiki Home (Bilingual)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Arquitetura (`ARCHITECTURE.md`)](docs/ARCHITECTURE.md) |
| [Visão Geral e Como Funciona](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Visao-Geral-e-Como-Funciona) | [Overview & How It Works](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works) | [Compatibilidade (`COMPATIBILITY.md`)](docs/COMPATIBILITY.md) |
| [Instalação e Início Rápido](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Instalacao-e-Inicio-Rapido) | [Installation & Quick Start](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Installation-and-Quick-Start) | [Ferramentas (`TOOLS.md`)](docs/TOOLS.md) |
| [Superfícies: Hermes e Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Superficies-Hermes-e-Atlas) | [Surfaces: Hermes & Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Surfaces-Hermes-and-Atlas) | [Segurança (`SECURITY.md`)](docs/SECURITY.md) |
| [Interatividade e Exportação](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Interatividade-e-Exportacao) | [Interactivity & Exports](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Interactivity-and-Exports) | [Atualização e Migração (`MIGRATION.md`)](docs/MIGRATION.md) |
| [Catálogo dos 80 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-80-Blocos) | [Complete 80-Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-80-Block-Catalogue) | [Desenvolvimento (`DEVELOPMENT.md`)](docs/DEVELOPMENT.md) |
| [Ferramentas, Comandos e Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Ferramentas-Comandos-e-Configuracao) | [Tools, Commands & Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Tools-Commands-and-Configuration) | [Changelog (`CHANGELOG.md`)](CHANGELOG.md) |
| [Arquitetura, Segurança e Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Arquitetura-Seguranca-e-Desenvolvimento) | [Architecture, Security & Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Architecture-Security-and-Development) | [Licença MIT (`LICENSE`)](LICENSE) |

---

Licença **[MIT](LICENSE)** © 2026 **sesantanajr** · Projeto independente da comunidade, sem afiliação com a Nous Research.
