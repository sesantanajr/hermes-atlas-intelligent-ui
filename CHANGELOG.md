# Histórico de versões

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e as versões seguem
[SemVer](https://semver.org/lang/pt-BR/).

## [2.0.0] - 2026-12-20

- Galeria local com as nove categorias, busca global e exportação de JSON importável. Gere a página com `npm run gallery`.
- Estúdio com modelo de sete blocos, seleção em lote, edição validada de dados e metadados, duplicação, exclusão com confirmação e modo de apresentação.
- O Desktop reinicializa o estado ao mudar de conexão ou perfil. O estúdio acompanha rascunhos da conversa e preserva edições feitas durante uma gravação.
- Nova matriz de integração das versões oficiais 1.0.0 a 1.0.8 do Hermes Agent.
- Catálogo com 80 blocos. Tabela dinâmica, gráfico antes/depois e matriz de decisão compartilham os dados da tela com CSV, Markdown e o agente.
- O painel do Desktop passa por contêineres sem caixa ao medir a altura. Créditos a Apostol Apostolov pelas contribuições #10 e #12 sobre idioma e dimensionamento.
- A versão para Desktop reutiliza trechos de CSS e o build exige o limite de 512 KiB.
- Proteção de rascunhos entre janelas, inclusive durante operações do agente. O protocolo RPC aceita o orçamento completo de miniaturas.
- O diagnóstico também identifica junções de diretório no Windows.

## [1.7.0] - 2026-12-16

- O novo formato de consulta plan escolhe até três tipos em português ou inglês e devolve apenas os campos de cada bloco. Uma lista explícita aceita até seis nomes. Os 77 tipos e os formatos anteriores seguem disponíveis.
- A leitura de alterações do rascunho pelo atlas_get devolve os identificadores afetados e um resumo curto. Não inclui o restante do documento nem consome o aviso de edição.
- O roteamento diferencia mapas de calor, mapas mentais e mapas geográficos. Pedidos de JSON, CSV ou código puro podem dispensar o canvas. Pedidos limitados aos dados fornecidos dispensam a sugestão de busca online.
- Séries com identificadores ausentes, matrizes, coordenadas e tabelas por chave aceitam variações comuns. Colunas incompatíveis geram uma mensagem de correção antes de perder valores.
- Uma edição feita logo após a gravação sobrevive à sincronização atrasada. Falhas de notificação ou atualização da área de trabalho preservam a confirmação da revisão já salva.

## [1.6.0] - 2026-12-15

- As sugestões visuais em português e inglês cobrem mais pedidos de análise, mapas, estudo, pesquisa e planejamento. Os 77 tipos continuam disponíveis. Pedidos de texto simples, voz e pesquisa offline são respeitados.
- O modo `atlas_components(format="index")` lista os tipos por categoria. Os formatos anteriores permanecem disponíveis para consultar campos e exemplos.
- Uma biblioteca indisponível deixa de interromper as sugestões visuais. Consultas sem alterações são reaproveitadas por até 30 segundos, com invalidação ao mudar de perfil ou atualizar o banco e seu WAL.
- As capas usam um prazo compartilhado de 3,5 segundos, até quatro trabalhadores e deduplicação de downloads. Resultados tardios não alteram um canvas já salvo.
- O manifesto, o pacote JavaScript, a extensão para o Desktop, o painel e o visualizador foram sincronizados. Os testes cobrem os 77 nomes de bloco, filtros de apresentação e lentidão das imagens.

## [1.4.0] - 2026-12-10

Evolução completa de **Intelligent UI nível ChatGPT** com **100% dos recursos ativos por padrão**, roteamento visual e de pesquisa ao vivo proativo em `pre_llm_call` (`< 0,15 ms`), vitrine editorial multi-bloco (`table` panorâmica inteira + `collection` com pôsteres `2:3` reais, `highlight` editorial e pílula `badge` + citação compacta de fontes), motor universal de pôsteres/capas em 4 estágios (MediaWiki PT/EN + Apple iTunes BR/US + OpenLibrary + SearXNG local + auto-cura de URLs mortas) e renderização **100% inteira sem barras de rolagem internas ou cortes** nos **77 tipos de blocos** no Hermes e no Portal Atlas.

### Adicionado, Corrigido e Evoluído

- **100% dos recursos ativos por padrão e convergência de versões (`plugin.yaml`, `hermes_atlas/agent/settings.py`, `dashboard/manifest.json`, `package.json`, `skills/canvas/SKILL.md`):** ativa por padrão `proactive_visual_routing: true`, `auto_thumbnails: true`, `inline_thumbnails: true`, `context_hints: true`, `resources_tool: true` e `reply_style: "auto"`, e realinha `dashboard/manifest.json` para `1.4.0` (`hermes atlas doctor` 100% verde).
- **Roteador proativo de intenção visual e frescor factual (`hermes_atlas/agent/intent.py`, `hermes_atlas/agent/hooks.py`):** classificador ultraleve em stdlib pura (`< 0,15 ms`, zero imports pesados) que detecta turnos de curadoria/ranking, comparativo, planejamento/roteiro, dashboard/KPIs e ferramentas interativas, injetando no `pre_llm_call` tanto a obrigatoriedade de pesquisa web ao vivo para fatos de `2025/2026+` (estreias, preços, streaming, rankings) quanto as assinaturas exatas dos blocos recomendados para composição em 1 único passo sem `atlas_components`. Respeita automaticamente turnos de voz, superfícies de mensageria (`telegram`, `whatsapp`, `cli`) e modo `interface ESSENCIAL`.
- **Vitrine editorial nível ChatGPT em múltiplos blocos (`hermes_atlas/schema/canvas.py`, `hermes_atlas/agent/tool_schemas.py`, `skills/canvas/SKILL.md`, `skills/canvas/references/shapes.md`, `src/blocks/collection.tsx`, `src/blocks/collection.css`, `src/blocks/Canvas.tsx`):** adiciona os campos opcionais `highlight` (destaque/recomendação editorial abaixo da sinopse) e `badge` (pílula de plataforma/status) a `CollectionItem`, remove numeração duplicada quando o título já vem prefixado (`"1. A Odisseia"`), formata ênfases `*itálico*` / `**negrito**` com segurança sem HTML bruto, adiciona pílula compacta de citação de domínios em `.canvas-sources` (ex.: `bfi.org.uk +2`), expande `references/shapes.md` para todos os **77** blocos e orienta curadorias/rankings a combinar tabela panorâmica completa + vitrine editorial com pôsteres.
- **Motor universal de pôsteres e artes oficiais em 4 estágios + orçamento dedicado de armazenamento (`hermes_atlas/agent/thumbnails.py`, `hermes_atlas/storage/store.py`, `hermes_atlas/schema/base.py`):** combina MediaWiki PT/EN em lote (`pilicense=any`), Apple iTunes Search API (`BR`/`US`, arte oficial `600x600`), OpenLibrary Covers, ponte local SearXNG (`127.0.0.1:8888`) para títulos traduzidos sem artigo em PT, embutimento server-side de URLs HTTPS confiáveis fornecidas pelo modelo com auto-cura caso retornem `404`, compressão WebP `240x360` em memória quando `Pillow` está disponível e orçamento dedicado de `512 KB` para miniaturas inline (`CANVAS_STORAGE_LIMIT_BYTES = 768 KB`, preservando o teto estrito de `256 KB` para prosa/estrutura e `0` tokens de base64 no contexto do LLM).
- **Todos os 77 blocos inteiros, otimizados e sem cortes no Hermes e no Atlas (`src/blocks/canvas.css`, `src/blocks/table.tsx`, `src/blocks/chrome.css`, `src/host/viewer.css`, `src/host/viewer.tsx`, `src/blocks/analytics.css`, `src/blocks/explore.css`, `src/blocks/miniapps.css`):** elimina a caixa de rolagem artificial de `880px` em `.atlas-app .inline-body` no Hermes Desktop/Web, eleva o limiar `.tall` de tabelas de `12` para `30` linhas (desativando corte vertical em iframes embutidos para rankings completos de 15–25 itens), remove `overflow: hidden` e tetos baixos em gráficos `.ana-plot`, `.explore-timeline` e `.atlas-media`, carrega pôsteres inline com `loading="eager"` e sincroniza `reportHeight` imediatamente no `load` de imagens e `toggle` de `<details>`.
- **Normalizador zero-retry expandido (`hermes_atlas/agent/canvas_ops.py`):** aceita `highlight`/`destaque`/`recommendation`/`why_watch`, `badge`/`streaming`/`platform`/`onde_assistir`, promove `original_title`/`titulo_original`/`genre`/`director`/`cast`/`year` para `metadata`, converte strings numéricas (`"42"`, `"85%"`) nos blocos analíticos e mapeia aliases de datas em `timeline`, `calendar` e `gantt`.
- **Diagnóstico anti-bloqueio de atualização multi-perfil e documentação `1.4.0` completa (`hermes_atlas/doctor.py`, `README.md`, `README.pt-BR.md`, `after-install.md`, `docs/*.md`, Wiki PT/EN e 19 capturas Retina):** `check_install_record` e `check_sibling_profiles` passam a detectar pastas de plugin instaladas via `symlink` (que bloqueiam `hermes plugins update`) e divergências de revisão em `plugins/.install-metadata.json` em qualquer perfil; toda a documentação bilíngue, a Wiki de 17 páginas e todas as 19 capturas de tela foram renovadas para a `1.4.0`.

## [1.3.0] - 2026-12-09

### Performance & Token Economy
- Compacted `skills/canvas/SKILL.md` by 50% (`6,472 B` -> `3,253 B`, `< 6,000` Hermes proactive prune ceiling) and extracted extended 77-block shape catalog into on-demand `skills/canvas/references/shapes.md`, eliminating prune-and-reload `skill_view` loops in long multi-turn sessions while keeping 1-step canvas rendering.

## [1.2.6] - 2026-12-09

Motor de pôsteres/miniaturas em 3 estágios **à prova de CSP `sandbox` e `HTTP 429`** (consultas MediaWiki em lote único com `pilicense=any`, desambiguação semântica por `description` + nomes próprios de direção/elenco, e embutimento server-side `data:image/(webp|jpeg|png);base64,...` validado por magic bytes), apresentação editorial **ultra-clean nível ChatGPT** (fundo transparente no chat sem caixa cinza, rodapé e subtítulos duplicados ocultos, link direto sublinhado no título, rodapé de seleção oculto até marcar um item) e roteamento de 1 bloco `collection` limpo para listas/curadorias.

### Adicionado, Corrigido e Evoluído

- **Pôsteres reais garantidos em `<iframe>` `sandbox` (`hermes_atlas/agent/thumbnails.py`, `hermes_atlas/schema/base.py`, `hermes_atlas/compact.py`):** corrige as duas causas raiz pelas quais filmes de 2026 ficavam sem pôster no Portal Atlas: (1) adiciona `pilicense="any"` e lotes únicos de até 48 títulos na API MediaWiki (eliminando `None` em pôsteres *fair-use* na Wikipédia EN e eliminando `HTTP 429 Too Many Requests`), com ponte semântica por diretor/elenco/ano para títulos traduzidos (*Caminhos do Crime* → *Crime 101*, *A Noiva!* → *The Bride!*) e rejeição automática de livros/quadrinhos/biografias; (2) baixa e valida os magic bytes no servidor convertendo cada pôster em `data:image/(webp|jpeg|png);base64,...` (`<= 42 KB`), atravessando qualquer `Content-Security-Policy: sandbox; img-src data:` sem vazar IP do navegador e removendo o base64 automaticamente em `compact_canvas_for_llm` (`0` tokens extras para o LLM).
- **Apresentação editorial minimalista no chat (`src/blocks/collection.tsx`, `src/blocks/collection.css`, `src/host/viewer.css`, `src/blocks/canvas.css`):** `.atlas-viewer.framed` passa a ter `background: transparent` (sem retângulo cinza dentro da conversa escura), oculta `.viewer-foot` e `h3` duplicado em coleções únicas, transforma o título do item em link sublinhado direto quando há `source.url`, separa cada par `Onde assistir:` em linha própria e mantém o rodapé de seleção invisível até que o usuário selecione um item.
- **Curadorias enxutas sem excesso de blocos (`hermes_atlas/agent/tool_schemas.py`, `skills/canvas/SKILL.md`):** instrui o modelo a usar **1 único bloco `collection` limpo** para listas/recomendações de filmes, livros e produtos (reservando composições de 3–6 blocos apenas para dashboards e planos).

## [1.2.5] - 2026-12-09

Layout editorial empilhado estilo ChatGPT (`um abaixo do outro`) com **miniaturas fotográficas/pôsteres reais automáticos** (zero cliques para CDNs públicas confiáveis + resolvedor paralelo Wikimedia), remoção de bordas duplas/triplas nos canvases embutidos no chat, composer minimalista em linha única e **Fast-Path Zero-Extra-Turn** nos schemas das ferramentas para respostas muito mais rápidas.

### Adicionado e Evoluído

- **Lista editorial empilhada por padrão (`um abaixo do outro`) + alternância Lista/Grade (`src/blocks/collection.tsx`, `src/blocks/collection.css`, `src/host/viewer.css`):** `collection` passa a exibir itens empilhados verticalmente por padrão com pôster `2:3` à esquerda, numeração + título limpo, subtítulo automático de gênero/categoria (`Gênero`, `Categoria`, `Tipo`), sinopse legível em largura total e metadados inline destacados (`Onde assistir:`, `Direção:`, etc.), sem caixas aninhadas nem truncamento horizontal, mantendo botão discreto para alternar para `Grade`.
- **Resolvedor paralelo automático de pôsteres/miniaturas reais + auto-load seguro em CDNs confiáveis (`hermes_atlas/agent/thumbnails.py`, `hermes_atlas/agent/tools.py`, `src/blocks/thumbnails.tsx`, `src/blocks/editorial.tsx`):** `atlas_render` e `atlas_update` resolvem automaticamente em paralelo (`ThreadPoolExecutor`, teto de `1,8s`, cache LRU) pôsteres e fotos oficiais via API `pageimages` da Wikipédia PT/EN (incluindo redirecionamentos PT↔EN como *Devoradores de Estrelas* → *Project Hail Mary*), e o frontend renderiza `<img>` imediatamente para CDNs estáticas confiáveis (`upload.wikimedia.org`, `thumb.wikimedia.org`, `image.tmdb.org`, `*.mzstatic.com`, `m.media-amazon.com`, `covers.openlibrary.org`, etc.) mantendo `referrerPolicy="no-referrer"` e consentimento explícito para origens desconhecidas.
- **Composer minimalista em pílula de linha única e moldura embutida sem excesso de bordas (`src/app/Composer.tsx`, `src/app/shell.css`, `src/host/viewer.css`):** reduz drasticamente a altura vertical ocupada pelo campo *Pergunte ao Atlas* (`rows=1` auto-expansível, clipe e botão circular inline) e elimina bordas duplas em blocos editoriais embutidos no chat (`.atlas-viewer.framed`).
- **Fast-Path Zero-Extra-Turn para reduzir etapas de raciocínio do modelo (`hermes_atlas/agent/tool_schemas.py`, `skills/canvas/SKILL.md`):** inclui as assinaturas compactas dos blocos principais diretamente na definição de `atlas_render` (`< 4.500` bytes totais) e instrui o modelo a executar 1 lote curto de busca sem *scraping* individual por item e sem chamadas prévias a `skill_view` / `atlas_components`.

## [1.2.4] - 2026-12-09

Miniaturas visuais automáticas em todos os cartões, fichas, produtos e biblioteca, carregamento de
miniaturas externas HTTPS em 1 clique, exposição imediata dos **77 tipos de blocos** em 1 único passo
e compatibilidade aprofundada com o **Hermes Agent `v1.0.0` (*The Olympus Release*)** e frotas
multiperfil.

### Adicionado e Evoluído

- **Sistema de miniaturas vetoriais Retina com 16 temas + inferência semântica PT-BR/EN (`src/blocks/thumbnails.tsx`,
  `src/blocks/collection.tsx`, `src/blocks/editorial.tsx`, `src/blocks/experienceView.tsx`, `src/app/LibraryView.tsx`,
  `hermes_atlas/schema/canvas.py`):** cartões de `collection` sem imagem externa carregada deixam de exibir apenas
  monogramas vazios de 2 letras e passam a renderizar pôsteres vetoriais ricos orientados por tokens CSS
  (`coast`, `orbit`, `rain`, `dining`, `cinema`, `horror`, `scifi`, `music`, `book`, `tech`, `cloud`,
  `security`, `finance`, `shopping`, `travel`, `health`) inferidos automaticamente pelo título/descrição/metadados
  ou declarados em `illustration`. Blocos `product`, `entity` e os cartões salvos de `Minha biblioteca` também
  passam a exibir miniaturas visuais temáticas.
- **Botão de 1 clique `Carregar miniaturas (N)` com isolamento de origem (`src/blocks/collection.tsx`,
  `src/i18n/en.blocks.ts`):** quando o modelo fornece miniaturas externas HTTPS (`image_url`), a barra de
  ferramentas de `collection` oferece aprovação em lote em 1 clique vinculada estritamente às URLs presentes
  na revisão atual (sem carregar imagens automaticamente no `onload` e sem transferir permissão para URLs novas).
- **Descoberta em 1 passo e 48 formas inline para destravar todos os 77 blocos (`hermes_atlas/agent/tools.py`,
  `hermes_atlas/catalog.py`, `skills/canvas/SKILL.md`):** `atlas_components()` e `atlas_components(q=..., category=...)`
  passam a incluir o `shape` compacto de cada bloco diretamente na resposta (eliminando uma segunda chamada de
  ferramenta), `catalog.search()` ganha fallback de sinônimos em PT-BR/EN para todas as 9 famílias, e `SKILL.md`
  expande as assinaturas inline de 38 para **48 blocos** dentro do orçamento estrito de `< 6.500` bytes.
- **Normalizador zero-retry expandido para todas as famílias (`hermes_atlas/agent/canvas_ops.py`):** aceita
  `poster`/`thumbnail`/`thumb`/`image`/`cover` e sinônimos de `illustration` em `collection`, `src`/`alt` planos
  em `image`, `images`/`items` em `gallery`, `axes` com `max: 100` padrão em `radar`, `samples` em `histogram`,
  `points` em `scatter`/`bubble`, `value`/`max` em `progress`/`gauge`, defaults e aliases em `entity`, `product`,
  `flashcards`, `quiz`, `poll`, `single_choice`, `multi_choice`, `segmented` e `kanban`, mantendo `Strict`
  (`extra="forbid"`) intacto contra campos desconhecidos ou executáveis.
- **Compatibilidade nativa com Hermes Agent `v1.0.0` e diagnóstico de frota multiperfil (`skills/canvas/SKILL.md`,
  `hermes_atlas/runtime.py`, `hermes_atlas/doctor.py`):** descrição da skill otimizada nos primeiros 60 caracteres
  para o novo limite `skills.index_desc_limit = 60` do Hermes `v1.0.0`, suporte a `API_SERVER_HOST` /
  `API_SERVER_PORT` em `runtime.gateway_url()`, e nova verificação `check_sibling_profiles()` (`profile fleet`)
  em `hermes atlas doctor` que detecta imediatamente perfis irmãos (`~/.hermes/profiles/*`) desatualizados.

## [1.2.1] - 2026-12-08

Restauração integral do contrato público `1.2` (`atlas_*`, toolset `atlas`, `hermes atlas`, `/atlas`
e rota `/atlas`) para compatibilidade total com o Portal Atlas `15.9.x` e o Atlas Desktop, consolidando
todas as evoluções de eficiência de tokens, composição diversificada entre os **77 tipos de blocos**,
normalização tolerante anti-retries, correção visual de tabelas embutidas e segurança do modo standalone.

### Evoluído e Corrigido

- **Compatibilidade total `1.2.1` com Portal Atlas e Atlas Desktop (`plugin.yaml`, `agent/tool_schemas.py`,
  `agent/tools.py`, `src/host/desktop.tsx`, `dashboard/manifest.json`):** restaura os nomes públicos
  `atlas_components`, `atlas_render`, `atlas_update`, `atlas_get`, `atlas_list`, `atlas_export`,
  `atlas_resources`, CLI `hermes atlas`, comando `/atlas` e rota `/atlas`, mantendo rótulos retrocompatíveis
  em `RunActivity.tsx` e token de acesso aleatório por inicialização no servidor standalone (`server/app.py`).
- **Diversidade real de composição entre os 77 blocos e layout Bento em 2 colunas (`agent/tool_schemas.py`,
  `skills/canvas/SKILL.md`, `server/protocol.py`):** regras explícitas anti-monotonia orientam o modelo a
  combinar 3 a 6 tipos complementares de blocos adaptados ao tema (`collection`, `comparison`, `ranking`,
  `radar`, `donut`, `treemap`, `series`, `tabs`, `timeline`, `cards`, `gantt`, `matrix`, `kanban`,
  `budget_planner`, `calculator`, etc.) com pares lado a lado (`width: "half"`), expondo todos os 77 tipos
  e limitando pesquisas a 1–3 buscas focadas antes de `atlas_render`.
- **Normalizador tolerante zero-retry (`agent/canvas_ops.py`, `server/protocol.py`):** mapeia automaticamente
  aliases não ambíguos frequentemente gerados por LLMs (`text`↔`body`, `items`→`entries`/`steps`/`points`/`tasks`/`events`/`pins`/`places`/`options`,
  linhas em dicionário ou curtas em `table`, itens `{label, checked}` em `checklist`, `score` textual `"95%"` e
  `source` em URL simples em `collection`, IDs ausentes ou com espaços/acentos e dicas `width`/`collapsed`/`note`
  no nível do bloco) antes da validação Pydantic estrita (`Strict` continua rejeitando propriedades desconhecidas
  ou executáveis como `onclick`).
- **Correção visual de molduras (`viewer.html`) no Portal Atlas (`src/blocks/canvas.css`, `src/host/viewer.css`,
  `src/host/viewer.tsx`, `src/theme/base.css`, `agent/tools.py`):** remove `max-height: 520px` forçado em
  tabelas de até 12 linhas (eliminando a barra de rolagem vertical interna em tabelas normais), aplica
  `color-scheme: dark`/`light` e barras finas discretas para evitar barras cinzas clássicas do Windows em
  tema escuro, reenvia `height` exato após o handshake `hello` e carga de fontes, e instrui o modelo a não
  repetir o título do canvas em cabeçalho Markdown acima de `::atlas{...}`.

### Consolidado das melhorias internas de motor, cache e streaming (`1.2.2–1.2.3`)

As otimizações internas abaixo permanecem integradas nesta versão `1.2.1`:

### Corrigido

- **Zero falsos alertas por cliques somente de visualização (`changes.py`, `storage/store.py`,
  `agent/tools.py`, `src/host/viewer.tsx`):** ordenar tabelas, filtrar listas, trocar abas ou
  alternar tipos de gráfico não dispara mais `pre_llm_call`, não marca o canvas com alterações
  pendentes em `atlas_get` e não emite `changed: true` com `changes: []` no iframe embutido; além
  disso, `viewer.tsx` elimina o `postState` duplicado no handshake `hello`/`reset`.
- **Fim da injeção duplicada/triplicada de contexto e diffs (`server/api.py`, `agent/hooks.py`):**
  turnos consecutivos no mesmo canvas não reenviam o bloco `[Atlas active canvas]` (nem o JSON de
  rascunhos não salvos inalterados), usando ponteiro curto `unchanged` rastreado em `chat_context`;
  `create_run` marca as edições como vistas após reservar o run e `pre_llm_call` detecta quando a
  mensagem do usuário já inclui `"Atualizei o canvas"` / `"I updated the canvas"`, encerrando
  duplicações 2×/3× no mesmo turno. `delete_conversation` agora limpa `chat_context` órfãos.
- **Limites de payload e schemas exatos (`agent/tools.py`, `src/host/embed.ts`, `skills/canvas/SKILL.md`):**
  `atlas_components(q=...)` limita buscas amplas a 20 resultados com `total` e `truncated: true`;
  `describeChanges` limita resumos enviados ao Portal/Desktop a 12 linhas / 1.200 caracteres;
  `SKILL.md` corrige os shapes estritos de `tabs` vs `timeline` e `ranking` vs `waterfall` (eliminando
  retries de validação Pydantic).
- **Streaming SSE, tempestade de retentativas e cancelamento RPC (`server/gateway.py`, `server/runs.py`,
  `agent/rpc.py`):** `gateway.events()` remove o timeout de leitura de 20s em conexões SSE (evitando
  quedas silenciosas durante raciocínio ou execução longa de ferramentas); `runs.py` aplica backoff
  exponencial por run (2s–30s) em erros 502/503/504, acorda imediatamente em eventos SSE terminais e
  usa polling adaptativo; `rpc._run()` elimina a condição de corrida ao cancelar coroutines após 90s.
- **Estabilidade Desktop e troca de perfil (`src/host/InlineCanvas.tsx`, `src/host/desktop.tsx`,
  `src/app/App.tsx`):** o flush ao desmontar `InlineCanvas` usa a API capturada no efeito (evitando
  gravar rascunho no gateway errado); `desktop.tsx` vincula a sonda RPC à época do gateway e move
  `sayHello` para `useEffect`; `openSaved` evita respostas fora de ordem e codifica o ID na URL;
  blips transitórios em `/status` não descartam mais execuções ativas em andamento.
- **Confirmações compatíveis com Desktop e layout responsivo (`src/app/App.tsx`, `src/app/ChatView.tsx`,
  `src/app/Sidebar.tsx`, `src/app/shell.css`, `src/theme/tokens.css`, `src/blocks/chrome.css`):**
  substitui `window.confirm` por barras inline acessíveis (`role="alertdialog"`) para excluir
  conversas/canvases e reenviar execuções `unknown`; unifica o breakpoint estreito (`760px`) com
  backdrop, botão de fechar e `Escape`; corrige o recorte horizontal entre 901–918px ao calcular
  `compact` pela largura real do painel principal; corrige a colisão de CSS em `.canvas-toolbar`,
  melhora o contraste WCAG AA de `--atlas-faint` e torna ações de lista visíveis em telas touch.

### Melhorado

- **Chat mais transparente e responsivo (`src/app/ChatView.tsx`, `src/app/Composer.tsx`, `src/app/App.tsx`):**
  mensagens exibem uso de tokens com percentual real de Prompt Cache (`{total} tokens · {pct}% cache`)
  e tooltip com detalhamento (`Entrada / Saída / Leitura de cache / Escrita de cache`), estado
  `waiting_for_clarification`, auto-expansão cross-browser do campo de mensagem (62–240px), tamanho em
  KB nos anexos, auto-scroll ao surgir cartões de aprovação/atividade e envio nativo ao Desktop com
  diffs compactos preservados mesmo após mais de 20 edições (`baselineCanvas` separado da pilha undo).

### Removido

- Código e CSS mortos ou redundantes (`runtime.py:inside_hermes`, `agent/plugin.py:HOOKS`,
  `agent/surfaces.py:STYLES`, `agent/tools.py:_live_state`, duplicação em `server/preview.py`,
  `catalogData.ts:categoryList`, seletores/variáveis/keyframes CSS não utilizados) e timers pendentes
  ao desmontar `Canvas.tsx`.

## [1.2.2] - 2026-12-07

Otimização profunda de consumo de tokens e preservação do **Prompt Cache** em toda a jornada entre
Hermes Agent e Atlas (Desktop, Dashboard, Portal e app independente), reduzindo em **70%–85%** o
custo de tokens por uso sem perda de funcionalidade ou compatibilidade.

### Corrigido

- **Preservação do Prompt Cache no Chat do Atlas (`server/protocol.py`, `server/api.py`):**
  `instructions_for()` agora envia instruções **estáticas e idênticas byte a byte** entre turnos da
  mesma sessão (em vez de variar exemplos por mensagem na camada de sistema), evitando invalidar o
  Prompt Cache do histórico da conversa a cada turno.
- **Fim da reinjeção quadrática do JSON completo do canvas (`server/api.py`, `src/app/App.tsx`):**
  ao enviar mensagens com um canvas salvo aberto no Chat do Atlas ou na página Atlas do Desktop, o
  Atlas agora anexa apenas uma referência compacta (`id`, `revision` e lista de blocos) mais o resumo
  das edições não salvas — em vez de duplicar o JSON inteiro do canvas no histórico permanente da
  sessão em todo turno. Canvases locais ainda não salvos (`revision=0`) usam serialização compacta.
- **Fim do bloat de 19 campos default por bloco em `state` (`compact.py`, `storage/store.py`,
  `agent/tools.py`):** `Store.save`, `Store.save_draft` e `atlas_get` removem chaves vazias/default de
  `Interaction` (reduzindo de **45% a 68%** o tamanho do JSON trafegado ao modelo) e `atlas_get`
  normaliza defaults vazios opcionais mantendo round-trip exato de todos os 77 blocos; o limite de
  retorno direto (`RESULT_LIMIT`) passa para `24 KB`, orientando leituras por `outline` ou `blocks=[…]`.

### Melhorado

- **Assinaturas compactas em `atlas_components` (`compact.py`, `catalog.py`, `agent/tools.py`):**
  consultas de blocos por `type`/`types` agora retornam por padrão o campo `shape` (DSL de uma linha
  derivada diretamente do modelo Pydantic, **~93% menor** que o JSON Schema bruto) junto ao exemplo
  compacto — reduzindo consultas de 6 blocos de ~4.100 tokens para ~700 tokens (`format="json_schema"`
  continua disponível sob demanda e a rota HTTP `/components/{kind}` permanece inalterada).
- **Delta real direto no gancho `pre_llm_call` (`changes.py`, `agent/hooks.py`, `storage/store.py`):**
  quando o usuário marca itens, edita células, adiciona linhas, ajusta progresso no Gantt ou deixa
  notas, o aviso único `[Atlas]` já entrega o resumo exato em 2–6 linhas (cobrindo os 21 blocos
  interativos), eliminando o round-trip extra de `atlas_get` quando a resposta não precisa editar o
  JSON. `atlas_get(view="outline")` agora inclui `changed_blocks` e `changes`.
- **Edições cirúrgicas com `patch_block` e erros autoexplicativos (`agent/canvas_ops.py`):**
  `atlas_update` ganha a operação `patch_block` (`patch` para mesclar campos e `append` para anexar
  linhas/itens/tarefas sem regerar o bloco inteiro em tokens de saída), e erros de validação de
  `atlas_render`/`atlas_update` passam a incluir inline o `shape` exato do bloco que falhou, evitando
  chamadas extras a `atlas_components` antes de tentar novamente.
- **Taxa fixa enxuta e fim da contradição de fluxo (`agent/tool_schemas.py`, `skills/canvas/SKILL.md`):**
  as 7 definições de ferramentas caem de ~1.800 para ~1.050 tokens por chamada (~40% menos taxa fixa),
  `SKILL.md` cai de ~3.020 para ~1.500 tokens (~50% menor) e o fluxo alinha `tool_schemas.py` e
  `SKILL.md` para chamar `atlas_render` direto nos blocos comuns sem consultar `atlas_components`.

## [1.2.1] - 2026-12-06

Grande evolução de estabilidade, inteligência, eficiência e compatibilidade total entre **Atlas**
(Atlas Desktop, portal web Atlas e bots especialistas) e **Hermes Agent 0.23.6**: entrega impecável
de todos os 77 blocos interativos em qualquer superfície, preservação integral de rascunhos e edições
ao vivo em `atlas_update` e exportações, ponte RPC persistente, busca sem acentos em SQLite e no
catálogo bilíngue, mira interativa nos gráficos de séries, protocolo do quadro refinado sem barras
duplicadas nem efeito catraca de altura, e bundles enxutos (`desktop/plugin.js` ~466 KB).

### Corrigido

- **Canvases em conversas do Atlas Desktop e do portal Atlas pela API (`api_server`):** quando o
  Atlas Desktop (`atlas-desktop-…` / `atlas-desktop:<dispositivo>:<bot>`) ou o portal Atlas e seus
  bots especialistas (`atlas:personal:…`, `atlas:bot:…`) chamavam `/v1/chat/completions` ou
  `/v1/runs`, a superfície reportada era `api_server` e `atlas_render` respondia `show: "text"`
  pedindo ao modelo para **não** escrever a linha `::atlas{…}`. Agora `surfaces.is_atlas_chat`
  reconhece essas sessões interativas (inclusive após rotação/compressão de sessão pelo
  `HERMES_SESSION_KEY`), preservando `show: "text"` em sondas internas (`percepcao`, `saude`),
  terminais e apps de mensagem; turnos de notificação em segundo plano no Hermes Desktop consultam
  também `ctx.session_viewers()` quando `turn_client()` vem vazio.
- **Preservação de rascunhos e edições do usuário em `atlas_update`, `atlas_export`, `/atlas` e API
  (`agent/tools.py`, `agent/canvas_ops.py`, `storage/store.py`, `server/api.py`, `server/runs.py`):**
  `atlas_update` agora aplica operações sobre o estado vivo (`canvas_draft` ou `workspace.current`) em
  vez de sobrescrever marcações, notas, células editadas, linhas adicionadas e progresso do usuário;
  `replace_block` no mesmo tipo de bloco higieniza índices/chaves inválidas sem quebrar a validação e
  preserva metadados de layout e notas; `sync_after_save` avança o workspace aberto sem conflitos; e
  canvases em blocos cercados ```` ```atlas ```` vinculam sessão, limpam rascunhos e tratam conflitos
  de revisão com segurança.
- **Loop de eventos persistente na ponte RPC e robustez SSE (`agent/rpc.py`, `server/rpc.py`,
  `server/gateway.py`, `server/app.py`):** `agent/rpc.py` mantém uma thread de loop assíncrono
  persistente (em vez de `asyncio.run` descartável por chamada), garantindo que tarefas `runs.follow()`
  sobrevivam após `POST /runs` via RPC e reutilizando conexões HTTP; `gateway.events()` descarrega o
  buffer SSE no EOF e aceita `id:` como `seq`; e `TrustedHostMiddleware` envolve a pilha HTTP como
  camada mais externa.
- **Persistência de idioma, protocolo do quadro e altura dinâmica (`useWorkspace.ts`, `viewer.tsx`,
  `embed.ts`, `hello.ts`):** `setWorkspace` agora detecta mudanças em `locale` nas Configurações;
  `viewer.tsx` mede o próprio cartão (permitindo encolher o `iframe` ao recolher blocos), oculta a
  barra interna redundante quando hospedado pelo Atlas UI, persiste filtros/visualizações no
  `localStorage` do host (`changed: dirty`) sem exibir botão falso de alterações e aplica
  `hello.locale` e `reset` imediatamente; `sayHello` registra cada instância de transporte ao alternar
  perfis no Desktop.
- **Tabelas, `SafeMarkdown`, renderização Markdown e SQLite (`tabular.ts`, `table.tsx`,
  `SafeMarkdown.tsx`, `render/markdown.py`, `storage/store.py`):** `parseNumber` não confunde mais
  datas ISO/`DD/MM/AAAA`, horários ou telefones com números somáveis, e colunas de datas ordenam
  cronologicamente com células vazias no fim; `Escape` na edição de célula não dispara gravação no
  `blur`; `SafeMarkdown` preserva `<...>` dentro de código inline (`` `Array<string>` ``);
  `render/markdown.py` corrige `slider` com `initial: null`, votos em `poll`, gabarito em `quiz`,
  `calculator` indefinido, citações multilinha e cercas de código com crases; e `atlas_casefold` no
  SQLite passa a ser insensível a acentos e seguro contra títulos `NULL`.
- **Exportação PNG e PDF sem cortes nem falhas de mídia (`exporters.ts`, `viewer.css`,
  `scripts/build.mjs`):** destrava `max-height` de contêineres roláveis na captura completa, expande
  todos os tokens `--atlas-*` para WebKit/Safari, escolhe quebras de página em faixas limpas no PDF,
  isola mídias externas sem contaminar o `<canvas>` e aceita `blob:` na CSP de `viewer.html`.
- **Colisões CSS, menus em blocos recolhidos e molduras aninhadas (`shell.css`, `canvas.css`,
  `chrome.css`, `tokens.css`, `viewer.tsx`, `agent/rpc.py`):** renomeia a animação de escrita do chat
  para `atlas-shimmer` (sem colidir com `atlas-pulse` de `motion.css`), restringe o seletor
  `.canvas-pane > .canvas-toolbar`, garante superfície opaca e elevação própria (`--atlas-menu-bg` /
  `--atlas-menu-shadow`) sem corte por `overflow: hidden` quando menus abrem em blocos curtos ou
  recolhidos, suprime o título duplicado em molduras aninhadas do Atlas Desktop (`canvas-quadro.html`
  ou `hello.hideTitle`), permite abrir detalhes no `gantt` clicando também no nome da tarefa, adiciona
  **Enviar alterações ao chat** também no `CanvasPane` do workspace e silencia avisos em IDs
  temporários `.update-<id>/plugin` durante `hermes plugins update`.

### Melhorado

- **Gráficos de séries interativos e todos os 21 blocos interativos descritos (`series.tsx`,
  `embed.ts`, `InlineCanvas.tsx`):** `series` ganha linha-guia vertical e barra de leitura ao vivo ao
  mover o cursor, datas compactas no eixo X e tooltips completos nos pontos; `describeChanges` passa a
  descrever em linguagem natural as alterações dos 21 blocos interativos (incluindo `budget_planner`,
  `quiz`, `poll`, `checklist_group`, `steps_list`, `decision_tree`, `product`, `document`,
  `collection`, `flashcards` e controles), e `InlineCanvas` ganha botão direto **Enviar alterações ao
  chat** além de exportar o rascunho vivo.
- **Ergonomia para LLMs, schemas mais inteligentes e referência rápida (`schema/*.py`, `catalog.py`,
  `skills/canvas/SKILL.md`):** marcos em `gantt` aceitam `end` omitido e detectam ciclos de
  dependência; escalares numéricos em `metric.value`, `facts`, `table.rows` e metadados de `collection`
  são convertidos sem perda; `atlas_render` aceita também `{title, blocks}` direto no topo; erros de
  validação listam os campos válidos do bloco; `catalog.suggestions` usa sinônimos bilíngues PT/EN e
  `SKILL.md` inclui tabela compacta de formatos dos blocos mais usados (reduzindo chamadas extras a
  `atlas_components`).
- **Eficiência e tamanho dos bundles (`render/html.py`, `experienceView.tsx`, `scripts/build.mjs`):**
  `export_html` faz cache do template pré-dividido (~20× mais rápido), o tom de áudio embutido passa a
  ser gerado em PCM WAV leve em memória e `esbuild` usa `charset: "utf8"`, mantendo `desktop/plugin.js`
  em **~466 KB** (bem abaixo do teto de 512 KB).
- **Comando `/atlas` imediato e diagnósticos ampliados (`agent/plugin.py`, `agent/commands.py`,
  `doctor.py`):** `/atlas` registra `busy_policy="dispatch"` no Hermes 0.23+, títulos terminados em
  ano (`Orçamento 2026`) funcionam em `show` sem confundir o ano com revisão, `/atlas export` valida
  formatos inválidos e `hermes atlas doctor` confere `desktop-plugins/` e `.install-metadata.json`.

## [1.2.0] - 2026-11-30

Canvases mais vivos na ida e volta com o agente — notas pessoais em qualquer bloco, busca ao vivo
entre blocos, tabelas com adição de linhas e navegação por `Tab`, progresso editável direto no
cronograma (`gantt`) — e extensão do Hermes Desktop enxugada para **abaixo de 512 KB**, eliminando a
barreira de carregamento em shells antigos do Desktop e reduzindo todos os bundles em cerca de 38%.

### Novo

- **Notas por bloco (`state.note`):** qualquer bloco de um canvas editável aceita uma anotação da
  pessoa pela barra do bloco (**Adicionar nota** / **Editar nota**, `Ctrl+Enter` grava). A nota fica
  visível no próprio cartão (inclusive recolhido e nas exportações), entra em `atlas_get` (JSON e
  Markdown) e vai resumida em **Enviar alterações ao Atlas**.
- **Barra rápida do canvas:** canvases editáveis com quatro ou mais blocos ganham filtro ao vivo
  insensível a acentos (**Filtrar blocos…**, pesquisando títulos, notas, células e textos) e botão
  para **Recolher tudo** / **Expandir tudo** de uma vez.
- **Tabela com novas linhas e `Tab` (`state.added_rows`):** botão **+ Nova linha** acrescenta linhas
  editáveis sem tocar nas linhas originais do agente, somando nos totais automáticos, na ordenação e
  no CSV; durante a edição de uma célula, `Tab` e `Shift+Tab` gravam e avançam ou voltam entre
  células. **Restaurar original** desfaz edições e linhas adicionadas.
- **Progresso interativo no cronograma (`state.progress`):** abrir uma tarefa num bloco `gantt`
  permite ajustar a porcentagem concluída (`0%`–`100%`) ou clicar em **Marcar concluída** /
  **Reabrir tarefa**, atualizando na hora a barra, o contador de concluídas, o CSV, o `atlas_get` e o
  resumo de alterações.

### Melhorado

- **Extensão do Desktop abaixo de 512 KB (`765 KB` → `465 KB`):** shells do Hermes Desktop sem a
  ponte `readPluginSource` leem no máximo 512 KB de um plugin; `desktop/plugin.js` agora passa com
  folga abaixo desse teto e sem avisos em `scripts/check-bundles.mjs`.
- **Renderizador GFM próprio e seguro (`SafeMarkdown`):** substitui `react-markdown` e `remark-gfm`
  por um renderizador nativo sem dependências externas (tabelas GFM com alinhamento, listas de
  tarefas, citações, código cercado, links verificados, imagens como rótulos inertes e HTML bruto
  descartado).
- **Bundles e exportações ~34%–40% menores:** deduplicação de ilustrações entre JS e CSS, compressão
  WebP das mídias de exemplo e mapa-múndi (`worldLand.ts`) em coordenadas SVG relativas reduzem
  `dashboard/dist/index.js` (`598 KB` → `356 KB`), `dashboard/dist/index.css` (`144 KB` → `87 KB`) e
  cada página exportada `viewer.html` (`863 KB` → `571 KB`).

## [1.1.3] - 2026-11-28

### Corrigido

- **SQLite otimizado para concorrência (WAL):** conexões com `atlas.db` agora aplicam `PRAGMA journal_mode=WAL`, `busy_timeout=5000`, `synchronous=NORMAL` e `temp_store=MEMORY`, eliminando contenção de escrita entre o agente, o RPC de plugins e o portal Atlas.

## [1.1.2] - 2026-11-25

Uma versão grande: o canvas fica vivo dentro de qualquer conversa que o enquadre (o portal Atlas
entre elas), ganha edição, reorganização, exportação e quatro blocos de planejamento, e volta a
funcionar no Hermes Desktop e no Webapp em todos os perfis do Hermes 0.23.

### Corrigido

- **Canvas pedido como arquivo em apps de chat que não abrem arquivos.** Desde o Hermes 0.23, toda
  sessão local aberta com `source: gui` responde `desktop` como superfície, seja o Hermes Desktop,
  seja outro app (o portal Atlas, por exemplo). O Atlas pedia ao modelo a linha `MEDIA:` com a página
  (um link morto nesses apps) e gravava 0,8 MB de exportação a cada canvas. Agora ele lê quem enviou
  o turno (`ctx.turn_client()`): Hermes Desktop e Webapp continuam com o arquivo vivo; os outros
  apps recebem a linha `::atlas{…}`, que eles desenham.
- **Hermes Desktop e Webapp sem canvas nos perfis secundários.** No Hermes 0.23 o dashboard só
  serve as rotas de um plugin da comunidade no perfil com que foi iniciado (PLG-3): em Atlas IA,
  Atlas Code e qualquer outro perfil, toda chamada da extensão respondia 404 e o canvas não
  carregava. A extensão agora fala com o plugin pelo RPC de plugins do gateway
  (`plugin.atlas-intelligent-ui.http`), que roda no perfil certo, e volta a `ctx.rest` num Hermes
  sem esse recurso.
- **Botões "perguntar no chat" que não chegavam a lugar nenhum** numa página exportada aberta num
  quadro isolado (sem área de transferência). Agora o texto vai para a caixa de mensagem do app que
  enquadra o canvas.
- Texto de canal de mensagens: a orientação ao modelo diz para não escrever a linha `::atlas` nem
  `MEDIA:` ali e explica como mandar a página interativa (`atlas_export`).

### Novo

- **Canvas vivo em qualquer conversa que o enquadre** (protocolo do quadro, `postMessage`): a
  página diz a altura de que precisa (sem barra de rolagem interna), segue o tema claro ou escuro do
  app, entrega o que a pessoa fez para o app guardar e devolver ao reabrir, manda à caixa de
  mensagem um resumo das alterações ("Atualizei o canvas…") e aceita pedidos de exportação, de
  ampliar e de desfazer. Só mensagens da janela que enquadra são lidas; o conteúdo dos blocos sempre
  vem da própria página. [Detalhes](docs/ARCHITECTURE.md#o-canvas-enquadrado-por-outro-app).
- **Reorganizar o canvas:** arrastar blocos (ou mover pelo teclado e pelo menu), meia largura ou
  largura total, recolher um bloco. A ordem e o layout ficam no estado do canvas, e o agente vê.
- **Tabela editável:** clique duplo numa célula para editar (Enter grava, Esc desiste), restaurar o
  original, totais automáticos nas colunas numéricas (soma, ou média para porcentagens, nos
  formatos `R$ 1.234,56` e `1,234.56`), ordenação numérica e contagem de linhas.
- **Exportar** em todo canvas: PNG, PDF (A4, várias páginas), CSV (cada bloco com dados, com BOM e
  `;` no português, protegido contra fórmulas), página interativa HTML com as alterações, JSON e
  Markdown. Tudo no navegador, sem rede, inclusive dentro do quadro isolado.
- **Quatro blocos de planejamento** (77 tipos no total, nove categorias): `gantt` (tarefas no tempo,
  progresso, responsáveis, marcos, dependências e zoom de dias, semanas ou meses), `calendar` (mês
  com eventos, navegação e agenda em telas estreitas), `matrix` (matriz 2x2 com cartões que se
  arrastam entre quadrantes, também pelas setas do teclado) e `tree` (organograma, mapa mental ou
  estrutura de trabalho, com ramos que se recolhem).
- **Tema Atlas** claro e escuro (grafite e o azul Atlas) nas páginas exportadas e no app
  independente; dentro do Hermes as cores continuam as do tema do host.
- **Movimento:** blocos entram em sequência, barras crescem, blocos reorganizados deslizam para o
  lugar. Tudo some com "reduzir movimento" do sistema.
- `hermes atlas doctor` mostra se este Hermes tem RPC de plugins e o cliente do turno, e em quais
  plataformas o toolset `atlas` está fora da lista.

### Mudado

- `atlas_get` descreve também o layout (ordem, `width`, `collapsed`) e as células editadas
  (`cells`); a skill ensina o agente a respeitar o layout da pessoa e a ler o resumo de alterações.
- Rodapé da página exportada: "Feito com Atlas Intelligent UI".

## [1.1.1] - 2026-11-22

### Corrigido

- **App independente com o Python do Hermes.** Quando os pacotes do Hermes eram importáveis mas os
  módulos de nível superior não (um serviço que roda o Python do Hermes sem o checkout no
  `sys.path`, como a unidade de exemplo de [Desenvolvimento](docs/DEVELOPMENT.md)), toda chamada à
  API respondia erro 500. Nesse caso o Atlas usa as variáveis de ambiente; a recusa do Hermes em ler
  um segredo sem escopo, sob multiplexação, continua valendo.
- `hermes atlas migrate` e a documentação descreviam a pasta antiga como intocada. Ela não é
  apagada, mas uma biblioteca ainda no formato da 0.6 recebe antes, no lugar, a mesma atualização de
  formato que a 1.0 faria, que é o que mantém o dono dos canvases e das conversas.

## [1.1.0] - 2026-11-22

O plugin passa a se chamar **`atlas-intelligent-ui`**: `hermes plugins doctor atlas-intelligent-ui`,
`hermes plugins update atlas-intelligent-ui`. O Hermes recusa atualizar uma instalação cujo nome
mudou, então quem tem a 1.0 (`hermes-atlas`) reinstala uma vez; a biblioteca de canvases e as
opções vêm junto sozinhas. [Como migrar](docs/MIGRATION.md#da-10-para-a-11).

### Novo

- **Um nome só em todo lugar:** pasta do plugin, opções (`plugins.entries.atlas-intelligent-ui`),
  pasta de dados, rotas `/api/plugins/atlas-intelligent-ui/`, extensão do Desktop, eventos
  `plugin.atlas-intelligent-ui.*` e skill `atlas-intelligent-ui:canvas`. Ferramentas `atlas_*`,
  toolset `atlas`, `/atlas` e `hermes atlas` não mudaram.
- **Migração automática da biblioteca.** Na primeira vez que a 1.1 abre a biblioteca num perfil,
  ela copia `plugin-data/hermes-atlas/atlas.db` com a cópia nativa do SQLite, sob uma trava entre
  processos e com troca atômica. A pasta antiga não é apagada; uma biblioteca ainda no formato
  da 0.6 recebe antes, no lugar, a mesma atualização de formato que a 1.0 faria. Até a cópia,
  gancho e diagnóstico leem a biblioteca antiga.
- **Opções herdadas.** Uma opção que só existe na entrada `hermes-atlas` vale na 1.1 e é gravada
  uma vez na entrada nova, para sobreviver a `hermes plugins remove hermes-atlas`.
- **Restos da instalação anterior** aparecem em `hermes atlas doctor` e no resumo de `/atlas`:
  `plugins/hermes-atlas` ainda instalado (ele registraria as mesmas ferramentas e venceria),
  `hermes-atlas` em `plugins.enabled`, a extensão antiga do Desktop, uma cópia instalada com o nome
  antigo, ou uma cópia da biblioteca que falhou.
- **`hermes atlas serve` como serviço:** o app independente lê sozinho a chave do servidor de API
  do Hermes (`API_SERVER_KEY` no `.env` do perfil), então uma unidade systemd não precisa de um
  lançador próprio. O wheel independente ganhou o comando `atlas-intelligent-ui`; `hermes-atlas`
  continua como apelido.

### Corrigido

**No agente:**

- **A skill `canvas` ficava invisível para o modelo** em todos os sistemas: o campo `platforms`
  chegava ao filtro de plataforma do Hermes como texto e não casava com nenhum sistema. O
  frontmatter agora é lido com o YAML do próprio Hermes, e a skill vale para todos os sistemas.
- **Avisos de canvas alterado se perdiam com `plugins.isolation: host`.** As ferramentas sempre
  avisam a sessão (`ctx.emit_to_session`) e só transmitem aos Desktops quando o processo tem a
  conexão deles, como o próprio núcleo do Hermes faz.
- **Canvas duplicado depois de uma falha ao gerar a página.** Se o canvas já foi salvo e a página
  HTML não pôde ser escrita (disco cheio, permissão), a ferramenta respondia erro e o modelo tentava
  de novo; agora responde sucesso com outra forma de exibição.
- A limpeza da pasta de exportações não falha mais quando outro processo apaga um arquivo ao mesmo
  tempo.
- O gancho chamado a cada turno não pega mais a trava de escrita do SQLite quando nada mudou, e
  `/status` lê o banco fora do laço de eventos do dashboard.
- Bibliotecas novas ficam só com o dono (arquivo 0600, pasta 0700) em sistemas POSIX.
- O comando de terminal não é mais registrado dentro do processo isolado de plugins, onde o Hermes o
  ignora e registrava um aviso a cada início.
- O exemplo de variáveis do app independente saiu da raiz (`docs/standalone.env.example`): o Hermes
  copia todo `*.example` da raiz de um plugin e criava um `.env` solto dentro da pasta dele.

**Nas interfaces (Desktop, Webapp e dashboard):**

- Uma reconexão do Desktop ao gateway não descarta mais as edições abertas na página Atlas, e uma
  troca de fonte no mesmo perfil atualiza a página em vez de deixar todas as chamadas falhando.
- "Salvar versão" num canvas da conversa fixado numa versão não volta a mostrar a versão anterior.
- As gravações de rascunho de cada canvas da conversa entram numa fila: nenhuma edição se perde entre
  digitar, salvar versão, descartar e fechar o cartão, e uma falha ao descartar aparece.
- Só a resposta "Canvas não encontrado" é mostrada como canvas apagado. Plugin desligado, backend
  sem rota ou conexão caída mostram um erro com "Tentar de novo", e no Desktop o cartão volta a ser o
  cartão de arquivo do próprio Hermes.
- Hosts em idiomas que não são português usam inglês (antes, qualquer idioma diferente de inglês
  caía em português).
- "Enviar para a sessão" na página Atlas funciona sem um campo de mensagem visível, e o botão só
  aparece onde há como enviar.
- Erros do Desktop chegam traduzidos, sem o JSON da resposta.
- Renomear uma conversa funciona no Desktop nativo: um campo na própria lista substitui o
  `window.prompt`, que o Electron não abre.
- O idioma escolhido no Hermes não se perde quando o primeiro contato com o servidor falha.
- `scripts/check-bundles.mjs` confere que `plugin.yaml`, o manifesto do dashboard, o `id` da
  extensão, a base da API e o registro do dashboard usam o mesmo nome; examina todo
  `desktop/**/*.js` também sem tirar comentários; e avisa quando o `plugin.js` passa de 512 KB, o
  limite de versões antigas do Desktop.

### Integração contínua

- O job do Hermes instala o Hermes Agent pelo instalador oficial (o `pip install` do repositório
  passou a ser recusado pelo próprio Hermes) e roda `validate` e `doctor`; depois instala o checkout
  com `hermes plugins install`, liga o plugin e roda `hermes atlas migrate`, `doctor` e `status`. Os
  testes Python rodam no 3.11 e no 3.14.

## [1.0.0] - 2026-11-21

Reconstrução completa para o contrato atual de plugins do Hermes Agent. A biblioteca, o formato
dos canvases (`schema_version` 1.0) e os 73 tipos de bloco continuam os mesmos: canvases salvos
na 0.6 abrem sem conversão. [Como migrar](docs/MIGRATION.md).

### Novo

- **Canvas vivo na conversa do Hermes Desktop e do Webapp.** As ferramentas gravam o canvas como
  página HTML e pedem ao modelo a linha `MEDIA:`, que toda superfície do Hermes entende; a
  extensão troca o cartão do arquivo pelo canvas interativo (`TOOL_MEDIA_RENDERER_AREA`). Em
  Desktops anteriores, a extensão desenha a diretiva `::atlas{id rev}`.
- **O agente vê o que você fez.** Interações num canvas viram rascunho no servidor;
  `atlas_get` devolve o estado e `unsaved_user_changes`; o gancho `pre_llm_call` avisa o agente,
  uma única vez, quando você muda um canvas dele.
- **Novas ferramentas** `atlas_update` (mudanças parciais com `expected_revision`, sem reenviar o
  canvas) e `atlas_export` (HTML interativo, Markdown ou JSON, com a linha `MEDIA:` para anexar).
  `atlas_get` ganhou as visões `outline` e `text` e a leitura de blocos específicos.
- **Apresentação por superfície**: canvas vivo no Desktop, texto no terminal e nos apps de
  mensagem, página HTML sob demanda. Opção `reply_style` para forçar um modo.
- **Skill `hermes-atlas:canvas`**, comando **`/atlas`** em qualquer superfície e
  **`hermes atlas`** no terminal (`status`, `list`, `show`, `export`, `doctor`, `serve`).
- **Opções do plugin** (`hermes plugins config hermes-atlas` e o formulário do Desktop):
  `reply_style`, `context_hints`, `resources_tool`, `locale`.
- **Inglês**, além do português: interface, mensagens do servidor, `/atlas` e exportações.
  O idioma segue o do Hermes.
- **Temas do Hermes**: as cores vêm das variáveis do tema do host, inclusive temas
  personalizados; claro ou escuro é medido do fundo pintado atrás do Atlas.
- **Página exportada autossuficiente**: um arquivo HTML interativo com CSP que fixa o script por
  hash e não acessa a rede.
- **Representação em texto dos 73 tipos de bloco**, usada no terminal, nos apps de mensagem e em
  `atlas_get(view="text")`.
- `hermes atlas doctor`: diagnóstico só leitura da instalação, da biblioteca e, com `--live`, da
  conexão com o servidor de API.

### Mudou

- **Nenhuma dependência Python declarada.** O Hermes já traz pydantic, FastAPI, httpx e
  uvicorn; a instalação não pede mais consentimento de dependências nem reinício por causa delas,
  e vários perfis podem ter o plugin sem conflito.
- **Inicialização ~35× mais leve**: `register()` caiu de cerca de 650 ms para cerca de 19 ms e
  não importa mais FastAPI, Starlette, httpx nem pydantic (`scripts/benchmark.py`).
- Pacote Python reorganizado em `hermes_atlas/` (`schema`, `storage`, `render`, `agent`,
  `server`, `chat`), só com imports relativos e somente APIs públicas do Hermes.
- A extensão do Desktop importa o SDK por namespace e detecta cada recurso, então carrega em
  qualquer Desktop com o carregador de plugins; o CSS é embutido e removido ao descarregar.
- Os botões de um canvas na conversa colocam o texto no campo de mensagem **daquela** conversa
  (`host.composer.insertText`) e nunca enviam sozinhos.
- Interface reescrita sobre tokens de tema; os estilos dos blocos não têm mais cores fixas.
- Exportação e chat próprio do Atlas recebem as mensagens do servidor traduzidas.
- O wheel independente (opcional) é gerado de uma cópia preparada (`scripts/build_wheel.py`);
  a raiz do repositório é só o plugin.

### Corrigido

- A extensão do Desktop importava membros do SDK por nome: num Desktop sem um deles, o módulo
  inteiro deixava de carregar. Agora cada membro é detectado antes do uso.

### Removido

- `setup.py`, `MANIFEST.in`, `scripts/start.*` e `hermes-atlas install-plugin`: o Hermes instala o
  plugin pelo Git (`hermes plugins install`).
- `python_dependencies` do manifesto.
- Notas de versão separadas da 0.x (`docs/0.*.md`); o resumo está abaixo.

### Verificação

Testes Python (contrato de carregamento do Hermes, ferramentas, API, renderização em texto,
distribuição) e de interface (extensão do Desktop contra um duplo do SDK, canvas embutido,
traduções, tema). As três interfaces foram conferidas no navegador com páginas de teste que
carregam os bundles reais. O CI instala o Hermes Agent e roda `hermes plugins validate` e
`hermes plugins doctor --ci`. A 1.0 não foi executada dentro de um Hermes Desktop real antes da
publicação; veja [Compatibilidade](docs/COMPATIBILITY.md).

## [0.6.0] - 2026-11-21

Resultado de cada etapa na conversa, inclusive quando uma ferramenta falha e o Hermes entrega a
resposta; ferramenta `atlas_resources` (disco, memória, swap e carga); prévias de formulário do
catálogo que funcionam; instalações Git em vários perfis que compartilham o `uv`.

## [0.5.1] - 2026-11-21

Turnos concluídos sem texto (`[SILENT]`) deixam de aparecer como resposta; menos consultas
repetidas durante uma execução.

## [0.5.0] - 2026-11-21

De 15 para 73 tipos de bloco em oito categorias, com validação, componente, exemplo e catálogo
navegável; ferramenta `atlas_components`.

## [0.4.0] - 2026-11-21

Blocos interativos de dados, espaço e estudo (séries, mapa, rota, flashcards, linha do tempo,
formulários ampliados).

## [0.3.0] - 2026-11-21

Coleções interativas (ordenar, selecionar, comparar) e espaços de trabalho recuperáveis por
perfil e gateway.

## [0.2.0] - 2026-11-21

Execuções duráveis pela Runs API, interface nativa no Desktop e canvases persistentes com
revisões.

## [0.1.0] - 2026-11-21

Primeira versão: plugin, aba do dashboard e espaço de trabalho com canvases.

[1.0.0]: https://github.com/sesantanajr/hermes-atlas-intelligent-ui/compare/v0.6.0...v1.0.0
[0.6.0]: https://github.com/sesantanajr/hermes-atlas-intelligent-ui/releases/tag/v0.6.0
