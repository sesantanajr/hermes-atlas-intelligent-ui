<div align="center">

![Atlas Intelligent UI — Interactive canvases for Hermes Agent and Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Turn AI replies into live dashboards, editable tables, schedules, and interactive mini-apps — with automatic round-trip sync of everything you change back to the agent.**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.2.1-0b7a5c)
![Catalogue](https://img.shields.io/badge/catalogue-77%20blocks-0f766e)
![Hermes Agent](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%20v0.23.6-1f2937)
![Atlas UI](https://img.shields.io/badge/Atlas%20UI-Desktop%20%26%20Web-1d4ed8)
[![Wiki](https://img.shields.io/badge/docs-Wiki%20EN%20%2F%20PT-2563eb)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)
![MIT Licence](https://img.shields.io/badge/licence-MIT-64748b)

**[🇧🇷 Ler em Português](README.md)** · **🇺🇸 English** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[🧩 77 Blocks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue)** · **[📋 Changelog](CHANGELOG.md)**

</div>

---

## What does Atlas Intelligent UI do?

In standard AI chats, complex answers become long walls of static text. Whenever you want to tweak a number, tick off completed steps, reprioritise risks, or test a budget scenario, you have to re-explain your changes in prose.

**Atlas Intelligent UI** upgrades **[Hermes Agent](https://github.com/NousResearch/hermes-agent)** and the **Atlas ecosystem (Web Portal + Atlas Desktop)** with a **declarative, bidirectional visual canvas layer**:

1. **Ask naturally** — *"Build a Q4 Microsoft 365 rollout dashboard with KPIs, weekly pace vs. target, wave schedule, department costs, and cutover risks"* or *"Create a cloud FinOps budget simulator and a sprint Kanban board"*.
2. **Receive a live, validated canvas** — assembled from **77 block types** validated against strict Pydantic/JSON schemas (zero model-written HTML or JavaScript), rendered directly inside the reply.
3. **Interact right on the canvas** — double-click or `Tab` through table cells, append rows while totals recalculate live, slide Gantt task progress (`0%`–`100%`), pin personal notes to any block, drag cards across a 2×2 matrix, filter blocks accent-insensitively, and inspect series charts with an interactive hover crosshair.
4. **Your edits flow back to the agent** — changes are saved as a live draft (`live_state`); on your next message Hermes notifies the model automatically (`pre_llm_call`), `atlas_get` reads your exact state, and `atlas_update` updates the canvas without overwriting your work. Or click **Send changes to the chat** to place a clean summary straight into your message composer (never sent without your review).

```mermaid
flowchart LR
  U["👤 You ask in chat"] --> A["🤖 Hermes Agent / Atlas Bot"]
  A -- "atlas_render / atlas_update<br/>(Validated JSON · 77 blocks)" --> C["📊 Live Interactive Canvas"]
  C -- "Edits, notes, table cells,<br/>progress & selections" --> S[("💾 SQLite WAL Library<br/>+ Live Draft")]
  S -- "pre_llm_call + atlas_get<br/>(next turn)" --> A
```

![Real Hermes Desktop conversation showing an inline operational canvas, live series crosshair, and Send changes to the chat](docs/screenshots/desktop-conversation-en.png)

---

## Why version `1.2.1` stands out

| Capability | What it delivers |
| --- | --- |
| **77 blocks in 9 categories** | Charts (`series`, `waterfall`, `funnel`, `heatmap`, `radar`, `donut`…), editable tables, forms, checklists, maps, routes, Kanban, Gantt, calendar, 2×2 matrix, org trees, calculator, quiz, flashcards, and budget planner. |
| **Lossless human ↔ agent round-trip** | `live_state()` preserves unsaved user drafts across `atlas_update` and `atlas_export`; `session_key` links survive Hermes `v0.23.6` session compression; plain-language summaries cover all **21 interactive block types**. |
| **Native across Hermes & Atlas** | Compact Hermes Desktop/Webapp extension (`467 KB`, below the `512 KB` legacy loader cap), sandboxed live frame (`::atlas{…}`) in the **Atlas Web Portal** and **Atlas Desktop** (including specialist bots via `/v1/runs` and `/v1/chat/completions`), Web Dashboard tab (`360 KB`), and loopback app (`hermes atlas serve`). |
| **6 offline export formats** | High-DPI **PNG**, paginated A4 **PDF** with smart whitespace page breaks, Excel-ready **CSV** (UTF-8 BOM + formula neutralisation), single-file **interactive HTML** (`~570 KB`), **Markdown**, and **JSON**. |
| **Fast, safe & zero dependencies** | ~19 ms plugin import; zero extra Node or Python packages to install; custom GFM renderer (`SafeMarkdown`) with raw HTML stripped; SHA-256 `script-src` CSP with zero network calls in exported HTML. |

---

## Quick Install

Requires **Hermes Agent `0.21.0+`** (**`0.23.6+`** recommended for multi-profile Desktop/Webapp RPC and immediate `/atlas` dispatch). All UI bundles ship pre-built in the repository.

```sh
# Install and enable on the default profile
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Optional) Install on additional Hermes profiles (e.g. atlas-ai, atlas-code, atlas-docs)
hermes -p atlas-ai plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# Run all 13 live health checks
hermes atlas doctor --live
```

- **Hermes Desktop & Webapp**: open **Capabilities → Plugins** and enable both switches on **Atlas Intelligent UI** (**Agent** + **Desktop**). Click **Rescan** if Desktop was already open during CLI installation.
- **Atlas Web Portal & Atlas Desktop**: work automatically once the plugin is enabled on the bot's profile — every `::atlas{…}` directive renders a live sandboxed canvas synced with the host theme and composer.
- **Web Dashboard (`hermes dashboard`)**: reload the browser to see the **Atlas** tab.
- **Explicit toolset lists**: if your `config.yaml` defines `platform_toolsets`, include `atlas` (`hermes tools enable atlas --platform cli`).

> Upgrading from `1.0` (`hermes-atlas`)? Reinstall once and run `hermes atlas migrate` — your library and settings come along automatically ([Migration Guide](docs/MIGRATION.md)).

---

## Real Product Showcase Across Surfaces

### 1. Hermes Web Dashboard, Desktop Page & 77-Block Catalogue
One React codebase adapts natively to every host's theme tokens — light or dark — showing live connection status, recent chats, the saved library, and an interactive 77-block catalogue:

| Hermes Web Dashboard (light theme, English) | Hermes Desktop `/atlas` Page (dark theme) |
| --- | --- |
| ![Hermes Web Dashboard Atlas tab in English light theme](docs/screenshots/dashboard-en.png) | ![Hermes Desktop Atlas page in dark theme with live canvas](docs/screenshots/desktop-atlas-page.png) |

![Interactive 77-block catalogue alongside a live Cloud FinOps budget simulator](docs/screenshots/canvas-catalog.png)

### 2. Atlas Desktop & Atlas Web Portal (`::atlas{…}`)
In Atlas chat clients, `::atlas{…}` mounts a sandboxed `iframe` that auto-sizes its height, follows light/dark themes, suppresses duplicate headings inside Atlas Desktop's nested frame, and places structured change summaries into the message box:

| Atlas Desktop (nested sandbox frame, single clean title) | Atlas Web Portal (dark theme) |
| --- | --- |
| ![Real Atlas Desktop window framing a FinOps simulator and Waterfall chart](docs/screenshots/atlas-desktop-chat.png) | ![Atlas Web Portal chat framing an operational canvas in dark theme](docs/screenshots/chat-frame-dark.png) |
| **Atlas Web Portal (light theme)** | **Round-trip: user edits summarised in the chat composer** |
| ![Atlas Web Portal chat framing the canvas in light theme](docs/screenshots/chat-frame-light.png) | ![Detailed summary of canvas edits placed in the chat message box](docs/screenshots/chat-frame-changes.png) |

---

## Interactive Blocks in Action

| | |
| --- | --- |
| ![Series chart with vertical hover crosshair and live readout bar](docs/screenshots/canvas-series.png) | ![Gantt schedule with task progress at 85% and a pinned block note](docs/screenshots/canvas-gantt-note.png) |
| **Series chart with live crosshair (`series`)**: hover or use the keyboard to inspect every dataset on a date in the readout bar, or toggle to a data table. | **Interactive Gantt & block notes (`gantt` + `state.note`)**: click any task name or bar to slide progress (`0%`–`100%`) and pin personal notes to any block. |
| ![Accent-insensitive live block filter isolating the edited licensing table](docs/screenshots/canvas-filter.png) | ![Editable table with opaque elevated block menu, added row, and column totals](docs/screenshots/canvas-table.png) |
| **Accent-insensitive quick search**: on canvases with 4+ blocks, filter titles, notes, and cells live or fold/unfold everything at once. | **Smart editable table (`table`)**: edit cells (`Tab` and arrows navigate, `Escape` cancels), add rows, sort chronological dates without false sums, and export CSV. |
| ![Monthly cloud budget planner, waterfall chart, and FinOps Kanban board](docs/screenshots/canvas-finops-apps.png) | ![Draggable 2x2 risk matrix across four quadrants](docs/screenshots/canvas-matrix.png) |
| **Declarative mini-apps (`budget_planner`, `waterfall`, `kanban`)**: simulate quantities against a spending cap, inspect cost breakdowns, and move sprint tasks across columns. | **2×2 Priority Matrix (`matrix`)**: drag risk or priority cards across quadrants (or use arrow keys); the agent reads where every item landed. |

![Monthly operational calendar with MX DNS cutover window selected](docs/screenshots/canvas-calendar.png)

---

## The 9 Categories & 77 Block Types

The **21 blocks marked with `*`** carry full bidirectional user state read by `atlas_get` and summarised automatically in plain language. Browse schemas and examples in the **[English 77-Block Catalogue Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue)**.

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

<details>
<summary><b>View sample declarative JSON sent by the agent (<code>atlas_render</code>)</b></summary>

```json
{
  "title": "Cloud Operations & Microsoft 365 Rollout — Q4",
  "description": "Executive tracking across corporate mailboxes, weekly throughput, and licensing.",
  "blocks": [
    { "type": "metric", "id": "boxes", "title": "Migrated mailboxes", "value": "384 of 420", "detail": "91.4% complete" },
    { "type": "metric", "id": "spend", "title": "Monthly spend", "value": "$8,420", "detail": "−11.8% vs. legacy" },
    {
      "type": "series",
      "id": "pace",
      "title": "Weekly pace vs. Target",
      "kind": "line",
      "x_axis": "date",
      "unit": "mailboxes",
      "labels": ["2026-11-23", "2026-11-30", "2026-12-06", "2026-12-13"],
      "datasets": [
        { "id": "actual", "label": "Migrated mailboxes", "values": [234, 318, 384, 420] },
        { "id": "target", "label": "Cumulative target", "values": [210, 300, 370, 420] }
      ]
    }
  ]
}
```
</details>

---

## Agent Tools, Commands & Configuration

### The 7 tools in the `atlas` toolset

| Tool | Purpose |
| --- | --- |
| `atlas_components` | Lists all 77 blocks, filters by category, searches bilingually with synonyms, or returns exact schemas + examples for up to 6 types. |
| `atlas_render` | Validates and stores revision `1` of a canvas (up to 32 blocks), returning surface-aware presentation guidance. |
| `atlas_update` | Applies up to 40 atomic operations (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) while preserving live user drafts. |
| `atlas_get` | Reads a canvas (`full`, `outline`, or `text`) merged with the user's current state. |
| `atlas_list` | Accent-insensitive search across the active profile's canvas library. |
| `atlas_export` | Exports the canvas (including live drafts) as `html`, `markdown`, or `json` and returns `MEDIA:<path>`. |
| `atlas_resources` | Read-only check of disk, available RAM, swap, CPU count, and load averages on the Hermes host. |

### In-chat & terminal commands

```text
# In any conversation (dispatched immediately even during active runs on Hermes 0.23+)
/atlas                                        library summary and recent canvases
/atlas list [query]                           accent-insensitive title search
/atlas show <id or title> [revision]          print full Markdown
/atlas export <id or title> [html|md|json]    export and attach file

# In a terminal
hermes atlas status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui    # options: reply_style, context_hints, resources_tool, locale
```

### Local data & privacy
Every profile keeps its own isolated SQLite `WAL` database in `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db` and `exports/` (60 most recent files). Zero telemetry or external requests.

---

## Complete Documentation (Bilingual Wiki EN & PT-BR)

| 🇺🇸 English Wiki | 🇧🇷 Wiki em Português | 📁 Repository Docs |
| --- | --- | --- |
| [Wiki Home (Bilingual)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Início da Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Architecture (`ARCHITECTURE.md`)](docs/ARCHITECTURE.md) |
| [Overview & How It Works](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works) | [Visão Geral e Como Funciona](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Visao-Geral-e-Como-Funciona) | [Compatibility (`COMPATIBILITY.md`)](docs/COMPATIBILITY.md) |
| [Installation & Quick Start](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Installation-and-Quick-Start) | [Instalação e Início Rápido](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Instalacao-e-Inicio-Rapido) | [Tools (`TOOLS.md`)](docs/TOOLS.md) |
| [Surfaces: Hermes & Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Surfaces-Hermes-and-Atlas) | [Superfícies: Hermes e Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Superficies-Hermes-e-Atlas) | [Security (`SECURITY.md`)](docs/SECURITY.md) |
| [Interactivity & Exports](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Interactivity-and-Exports) | [Interatividade e Exportação](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Interatividade-e-Exportacao) | [Migration (`MIGRATION.md`)](docs/MIGRATION.md) |
| [Complete 77-Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue) | [Catálogo dos 77 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-77-Blocos) | [Development (`DEVELOPMENT.md`)](docs/DEVELOPMENT.md) |
| [Tools, Commands & Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Tools-Commands-and-Configuration) | [Ferramentas, Comandos e Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Ferramentas-Comandos-e-Configuracao) | [Changelog (`CHANGELOG.md`)](CHANGELOG.md) |
| [Architecture, Security & Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Architecture-Security-and-Development) | [Arquitetura, Segurança e Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Arquitetura-Seguranca-e-Desenvolvimento) | [MIT Licence (`LICENSE`)](LICENSE) |

---

<div align="center">

**[MIT Licence](LICENSE)** © 2026 **sesantanajr** · Hermes Agent is a Nous Research project; Atlas Intelligent UI is an independent community plugin.

</div>
