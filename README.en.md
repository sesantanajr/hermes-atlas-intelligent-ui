![Atlas Intelligent UI. A cartographer connects a globe to interactive cards.](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

[![Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.2.1-0b7a5c)
![Blocks](https://img.shields.io/badge/blocks-77%20types-0f766e)
![Hermes Agent](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%200.23.6-1f2937)
[![Wiki](https://img.shields.io/badge/docs-Wiki-2563eb)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide)
![MIT licence](https://img.shields.io/badge/licence-MIT-informational)

**[Português](README.md)** · **[English Wiki Guide](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide)** · **[77 Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)** · **[Install](#install)** · **[Surfaces](#use)** · **[Tools](#agent-tools)** · **[Changelog](CHANGELOG.md)**

**Interactive, declarative, round-trip canvases for [Hermes Agent](https://github.com/NousResearch/hermes-agent), Atlas Desktop, and the Atlas Web Portal.** Ask for an executive dashboard, a Gantt schedule, a comparison, a priority matrix, or a budget, and the agent answers with a live canvas you tick, annotate, edit, rearrange, filter, and export — right inside the conversation in Hermes Desktop, in the Webapp, in the Atlas Portal, in Atlas Desktop, in a dashboard tab, or as a self-contained HTML page. On your next message, the agent already knows what you changed.

![A "Microsoft 365 migration" dashboard inside a Hermes Desktop reply, with quick block search, headline numbers and a schedule](docs/screenshots/desktop-conversation-en.png)

> **What's new in `1.2.1`**: full compatibility across **Hermes Agent `v0.23.6`**, **Atlas Desktop**, the **Atlas Web Portal**, and specialist API bots (`::atlas{…}` delivered automatically on every interactive chat and via `session_viewers` on background notifications); live preservation of unsaved user drafts (`live_state`) across `atlas_update` and `atlas_export`; session-compression resilience via `session_key`; interactive hover crosshair and readout bar on `series` charts; chronological `ISO` & `DD/MM/YYYY` date sorting plus `Tab`/`ArrowUp`/`ArrowDown` navigation in `table`; natural-language summaries for all **21 interactive block types** + a direct **Send changes to the chat** button; accent-insensitive SQLite search (`atlas_casefold`); persistent plugin RPC event loop; smarter PNG/PDF/CSV exports, and a compact **~466 KB** Hermes Desktop extension. See [What changed](CHANGELOG.md) and the [English Wiki Guide](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide).

---

## Highlights

- **77 block types across 9 categories**: series and waterfall charts, editable tables with live column totals, forms, checklists, maps, routes, Kanban boards, Gantt schedules, calendars, draggable 2×2 matrices, org charts, calculators, quizzes, flashcards, budget planners, and more. Everything is validated declarative JSON — the model writes zero HTML or JavaScript.
- **A canvas you can arrange, edit, and annotate**: filter blocks live without worrying about accents, fold or unfold everything at once, drag blocks to reorder them, switch between half and full width, attach **personal notes** to any card (`state.note`), adjust task progress (`0%`–`100%`) on Gantt charts, append rows, and edit table cells with a double-click, `Tab`, or arrow keys while watching totals update (`Ctrl/Cmd+Z` and `Ctrl/Cmd+Y` in the workspace pane).
- **True round-trip with the agent**: every interaction becomes typed canvas state. The agent reads it with `atlas_get` (ticks, edited cells, added rows, notes, task progress, and layout), `pre_llm_call` notifies the model once when you change a canvas from that conversation (even across session compression), and `atlas_update` merges live user drafts without overwriting your edits. In any inline or framed canvas, **Send changes to the chat** inserts a clean summary into your message box (never sent automatically).
- **Exports in 6 formats, 100% offline**: high-DPI **PNG**, A4 **PDF** with smart whitespace page breaks, Excel-ready **CSV** (UTF-8 BOM + formula neutralisation), self-contained **interactive HTML** (`~569 KB`, ~20× faster cached exports), **Markdown**, and **JSON**.
- **Native on every surface**: live `InlineCanvas` inside Hermes Desktop and Webapp replies (`desktop/plugin.js` at **467 KB**, compatible with shells without `readPluginSource`), sandboxed live frame in the Atlas Portal and Atlas Desktop (with duplicate-title suppression in nested frames), **Atlas** web dashboard tab (`dashboard/dist/index.js` at **360 KB**), standalone loopback app (`hermes atlas serve`), text summaries in terminals and messaging apps (Telegram, WhatsApp, Discord), and an HTML attachment (`~570 KB`) whenever you ask for it.
- **Accessible & bilingual**: Atlas light and dark themes (or Hermes's own theme variables inside Hermes), `prefers-reduced-motion` support, full keyboard navigation, screen-reader announcements, and seamless **English (`en`) and Portuguese (`pt-BR`)** support.
- **Lightweight & safe**: zero Python or Node dependencies to install; ~19 ms startup import; custom GFM renderer (`SafeMarkdown`) that strips raw HTML; SHA-256 `script-src` CSP with zero network access in exported HTML. See [Security](docs/SECURITY.md).

---

## The 9 Categories & 77 Block Types

Blocks marked with `*` (**21 types**) carry bidirectional user state read by `atlas_get` and summarised automatically in plain language. Browse schemas and examples in the **[Wiki Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)** and **[English Guide](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide)**.

| Category | Count | Block types (`type`) |
| --- | :---: | --- |
| **Text & formatting** (`text`) | 9 | `text`, `heading`, `callout`, `quote`, `markdown`, `equation`, `badges`, `facts`, `article` |
| **Layout & organisation** (`layout`) | 7 | `tabs`, `accordion`, `cards`, `columns`, `carousel`, `steps_list`*, `table`* |
| **Forms** (`forms`) | 8 | `form`*, `short_answer`*, `long_answer`*, `number_input`*, `date_picker`*, `date_range`*, `single_choice`*, `multi_choice`* |
| **Interactive controls** (`controls`) | 10 | `checklist`*, `checklist_group`*, `flashcards`*, `toggle`*, `slider`*, `rating`*, `segmented`*, `poll`*, `quiz`*, `timer` |
| **Data visualisation** (`data`) | 18 | `metric`, `chart`, `series`, `donut`, `pie`, `scatter`, `bubble`, `radar`, `heatmap`, `histogram`, `waterfall`, `funnel`, `gauge`, `progress`, `sparkline`, `ranking`, `treemap`, `dashboard` |
| **Media & visual** (`media`) | 5 | `image`, `gallery`, `video`, `audio`, `diagram` |
| **Connected info** (`info`) | 10 | `map`, `places`, `route`, `product`*, `collection`*, `entity`, `bibliography`, `glossary`, `timeline`, `comparison` |
| **Apps & documents** (`apps`) | 6 | `document`*, `code`, `calculator`*, `kanban`*, `decision_tree`*, `budget_planner`* |
| **Planning** (`planning`) | 4 | `gantt`*, `calendar`, `matrix`*, `tree` |

---

## Install

Requires **Hermes Agent `0.21.0`** or later (**`0.23.6+`** recommended for multi-profile Desktop/Webapp RPC and immediate `/atlas` dispatch). No Node.js or extra Python packages are needed: all UI bundles are committed.

```sh
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable
```

Without `--enable`, Hermes installs the plugin disabled; turn it on with `hermes plugins enable atlas-intelligent-ui`. Each Hermes profile has its own plugins and isolated SQLite library: to use Atlas on secondary profiles, install it there too (`hermes -p <profile> plugins install sesantanajr/hermes-atlas-intelligent-ui --enable`).

- **Hermes Desktop and Webapp**: in **Capabilities → Plugins**, turn on both switches on the **Atlas Intelligent UI** row: **Agent** (tools, `/atlas`, and skill) and **Desktop** (live canvas in replies and **Atlas** sidebar page). After a terminal install, click **Rescan** and turn on the **Desktop** switch.
- **Atlas Web Portal and Atlas Desktop**: work out of the box once the plugin is enabled on the bot's profile — every `::atlas{…}` directive opens a live sandboxed canvas frame synced with the host theme and composer.
- **Web dashboard**: reload the browser to see the **Atlas** tab (restart `hermes-dashboard.service` once if running as a background service).
- **Explicit toolset list**: if your `config.yaml` defines `platform_toolsets`, include `atlas` (`hermes tools enable atlas --platform cli`).

Verify health (13 checks), update, and remove:

```sh
hermes plugins doctor atlas-intelligent-ui
hermes atlas doctor --live
hermes plugins update atlas-intelligent-ui
hermes plugins remove atlas-intelligent-ui   # keeps your library in plugin-data/atlas-intelligent-ui
```

Upgrading from `1.0` (`hermes-atlas`)? See [Migration](docs/MIGRATION.md#da-10-para-a-11): reinstall once and run `hermes atlas migrate` to bring your library and settings over automatically.

---

## Use

Ask naturally, the way you would ask a colleague:

- *“Build a dashboard for the Microsoft 365 migration with KPIs, a Gantt schedule, costs, and a risk matrix.”*
- *“Compare three laptops under $1,200 in a canvas, with a searchable table and scores for each.”*
- *“Sort my tasks for the week in an urgency and importance matrix.”*
- *“Make a study calendar for the AZ-104 exam with flashcards and a practice quiz.”*
- *“Turn this CSV into a monthly series chart against targets.”* (with the file attached)

The `atlas-intelligent-ui:canvas` skill teaches the agent when a canvas adds value, how to combine blocks, and how to update existing canvases in place:

| Where you chat | What you see |
| --- | --- |
| **Hermes Desktop / Webapp** (with extension on) | Live `InlineCanvas` inside the reply with auto-saved drafts, exports, and **Send changes to the chat**, plus the **Atlas** sidebar page. |
| **Hermes Desktop** (without extension) | A file card with an interactive preview of the canvas page. |
| **Atlas Web Portal, Atlas Desktop & API bots** | `::atlas{…}` becomes a sandboxed `iframe` that fits its height dynamically, follows light/dark theme changes, persists your session edits, and offers **Send changes**. See the [frame protocol](docs/ARCHITECTURE.md#o-canvas-enquadrado-por-outro-app). |
| **Web dashboard & `hermes atlas serve`** | The **Atlas** tab (or loopback app on `127.0.0.1:7331`): library, 77-block catalogue, and durable Runs API chat beside the full canvas editor. |
| **Terminal (CLI and TUI)** | A concise text summary. `/atlas show <id>` prints the entire canvas as Markdown. |
| **Telegram, WhatsApp, Discord & others** | A text summary. Ask *“send me the canvas”* and the agent attaches the self-contained HTML page, ready to open in mobile or desktop browsers. |

![The same canvas framed in a chat app's conversation, in the light theme](docs/screenshots/chat-frame-light.png)

### Working with a canvas

| | |
| --- | --- |
| ![Series chart with an interactive vertical crosshair and live readout bar](docs/screenshots/canvas-series.png) | ![A Gantt schedule with an interactive task progress slider and a personal note attached to the block](docs/screenshots/canvas-gantt-note.png) |
| **Series chart with live crosshair (`1.2.1`)**: hover or use the keyboard to inspect every dataset on a given date in the live readout bar, or toggle between chart and table views. | **Interactive Gantt & block notes**: click any task name or bar to adjust its progress (`0%`–`100%`) or mark it done, and pin personal notes (`state.note`) to any card. |
| ![Live block search filtering a multi-block canvas alongside a table with an added row](docs/screenshots/canvas-filter.png) | ![A table with an edited cell, an added row, totals and the block menu open](docs/screenshots/canvas-table.png) |
| **Accent-insensitive canvas search**: on canvases with four or more blocks, filter live across titles, notes, and data, or fold/unfold everything at once. | **Smart editable table**: double-click a cell (`Tab` and arrow keys navigate, `Escape` cancels), **+ New row**, chronological date columns without false sums, live totals, and block actions. |
| ![A risk matrix whose cards drag between quadrants](docs/screenshots/canvas-matrix.png) | ![A month calendar with events and one event open](docs/screenshots/canvas-calendar.png) |
| **Priority matrix**: drag cards across all four quadrants (or move them with the arrow keys). The agent reads where every card landed. | **Responsive calendar**: step through months and inspect cutover windows and milestones; on narrow screens it adapts into an agenda list. |

![Canvas changes summarised in the chat's message box](docs/screenshots/chat-frame-changes.png)
**Send changes to the chat**: across every interactive surface (Hermes Desktop, Atlas Portal, Atlas Desktop, and the Dashboard workspace), a readable summary of notes, progress, added rows, ticks, and choices is placed in your message box to review and send.

### Commands

In any conversation (dispatched immediately even while a run is active on Hermes `0.23+`):

```text
/atlas                                        library summary and recent canvases
/atlas list [text]                            accent-insensitive title search
/atlas show <id or title> [revision]          print the full canvas as Markdown
/atlas export <id or title> [html|md|json]    export and attach the file
```

In a terminal: `hermes atlas status`, `list`, `show`, `export`, `doctor [--live]`, `migrate`, and `serve`. The last command launches Atlas as a standalone loopback web app at `http://127.0.0.1:7331`, reading `API_SERVER_KEY` from the profile's `.env` (see [Development](docs/DEVELOPMENT.md#app-independente-como-serviço)).

![The Atlas tab in the Hermes web dashboard, in the dashboard's light theme, with a canvas open](docs/screenshots/dashboard-en.png)

![The Atlas page in Hermes Desktop, in the dark theme: discover, library, block catalogue and the canvas open beside it](docs/screenshots/desktop-atlas-page.png)

---

## Configure

```sh
hermes plugins config atlas-intelligent-ui
```

Every setting defaults to its recommended mode:

| Option | Default | What it does |
| --- | --- | --- |
| `reply_style` | `auto` | How canvases are delivered: `auto` adapts to the surface and turn client; `file` always attaches the interactive HTML page; `directive` always emits `::atlas{…}`; `text` replies in plain text only. |
| `context_hints` | `true` | Notifies the agent once per edit when you modify a canvas created in that session. |
| `resources_tool` | `true` | Enables `atlas_resources` (read-only host disk, RAM, swap, and load metrics). |
| `locale` | `auto` | Language for `/atlas`, `hermes atlas`, and exports: `auto` (follows Hermes/host), `pt-BR`, or `en`. |

Atlas's built-in chat (dashboard tab and standalone app) connects to the Hermes API server (`API_SERVER_ENABLED=true` and `API_SERVER_KEY` in `.env`; default `http://127.0.0.1:8642/v1`, or `/p/<profile>/v1` on named profiles). In-chat canvases, the library, and all tools work without it.

---

## Agent Tools

| Tool | Purpose |
| --- | --- |
| `atlas_components` | Lists all 77 block types, filters by category, searches bilingually with synonyms, or returns exact schemas + examples for up to 6 types at once. |
| `atlas_render` | Validates a new canvas (up to 32 blocks) with actionable field hints, stores revision `1`, and returns surface-aware presentation guidance. |
| `atlas_update` | Applies up to 40 atomic operations (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) while preserving live user drafts. |
| `atlas_get` | Reads a canvas (`full`, `outline`, or `text`) merged with the user's current state (ticks, edited cells, added rows, notes, task progress, and layout). |
| `atlas_list` | Accent-insensitive search across the active profile's canvas library. |
| `atlas_export` | Writes the canvas (including live user drafts) as interactive HTML, Markdown, or JSON and returns a `MEDIA:` attachment line. |
| `atlas_resources` | Read-only check of disk, available memory, swap, CPU count, and load averages on the Hermes host. |

---

## Your Data & Privacy

Everything stays locally inside `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/`: the SQLite WAL library (`atlas.db`, storing immutable revisions, drafts, and conversations) and the 60 most recent exports (`exports/`). Each Hermes profile is strictly isolated and readable only by your OS user. Nothing is sent to third parties.

---

## Documentation & Wiki

### Official GitHub Wiki
- **[English Guide (Complete Reference)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/English-Guide)** · **[Wiki Home (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)**
- **[Installation & Quick Start](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Instalacao-e-Primeiros-Passos)** · **[Surfaces: Hermes & Atlas UI](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Superficies-Hermes-e-Atlas-UI)**
- **[Complete 77-Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Catalogo-dos-77-Blocos)** · **[Interactivity, Round-Trip & Exports](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Interatividade-Ida-e-Volta-e-Exportacao)**
- **[Tools, Commands & Skill](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Ferramentas-Comandos-e-Skill)** · **[Configuration, Profiles & Diagnostics](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Configuracao-Perfis-e-Diagnostico)**
- **[Architecture & Frame Protocol](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Arquitetura-e-Protocolo-do-Quadro)** · **[Security & Privacy](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Seguranca-e-Privacidade)**
- **[Migration & Upgrades](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Migracao-e-Atualizacao)** · **[Development & Testing](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/Desenvolvimento-Testes-e-Contribuicao)**

### Repository Docs (in Portuguese)
- [Architecture](docs/ARCHITECTURE.md) · [Compatibility](docs/COMPATIBILITY.md) · [Tools](docs/TOOLS.md) · [Security](docs/SECURITY.md) · [Migration](docs/MIGRATION.md) · [Development](docs/DEVELOPMENT.md) · [Release history](CHANGELOG.md)

---

## Licence

[MIT](LICENSE) © 2026 sesantanajr. Hermes Agent is a Nous Research project; Atlas Intelligent UI is an unaffiliated community plugin.
