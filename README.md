![Atlas Intelligent UI — Interactive canvases for Hermes Agent and Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Turn AI replies into live dashboards, editable tables, schedules, and interactive mini-apps — with automatic round-trip sync of everything you change back to the agent.**

**🇺🇸 English** · **[🇧🇷 Ler em Português](README.pt-BR.md)** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[🧩 77 Blocks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue)** · **[📋 Changelog](CHANGELOG.md)**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.3.0-0b7a5c)
![Catalogue](https://img.shields.io/badge/catalogue-77%20blocks-0f766e)
[![Hermes Agent >= 0.21.0](https://img.shields.io/badge/Hermes%20Agent-%E2%89%A5%200.21%20%C2%B7%20v0.23.6-1f2937)](https://github.com/NousResearch/hermes-agent)
![Hermes install scan: safe](https://img.shields.io/badge/Hermes%20install%20scan-safe-2ea44f)
![Dependencies: none](https://img.shields.io/badge/dependencies-none%20%28Hermes%20core%29-555)
[![MIT Licence](https://img.shields.io/badge/licence-MIT-64748b)](LICENSE)

---

## What does Atlas Intelligent UI do?

In standard AI chats, complex answers become long walls of static text. Whenever you want to tweak a number, tick off completed steps, reprioritise risks, or test a budget scenario, you have to re-explain your changes in prose.

**Atlas Intelligent UI** (`atlas-intelligent-ui`) upgrades **[Hermes Agent](https://github.com/NousResearch/hermes-agent)** and the **Atlas ecosystem (Web Portal + Atlas Desktop)** with a **declarative, bidirectional visual canvas layer**:

1. **Ask naturally** — *"Build a Q4 Microsoft 365 rollout dashboard with KPIs, weekly pace vs. target, wave schedule, department costs, and cutover risks"* or *"Create a cloud FinOps budget simulator and a sprint Kanban board"*.
2. **Receive a live, validated canvas** — assembled from **77 block types** validated against strict Pydantic/JSON schemas (zero model-written HTML or JavaScript), rendered directly inside the reply.
3. **Interact right on the canvas** — double-click or `Tab` through table cells, append rows while totals recalculate live, slide Gantt task progress (`0%`–`100%`), pin personal notes to any block, drag cards across a 2×2 matrix, filter blocks accent-insensitively, and inspect series charts with an interactive hover crosshair.
4. **Your edits flow back to the agent** — changes are saved as a live draft (`live_state`); on your next message Hermes notifies the model automatically with a concise diff (`pre_llm_call`), `atlas_ui_get` reads only the blocks you need in compact JSON, and `atlas_ui_update` (`patch_block` / `replace_block`) evolves the canvas without overwriting your work. Or click **Send changes to the chat** to place a clean summary straight into your message composer (never sent without your review).

```mermaid
flowchart LR
  U["You ask in chat"] --> A["Hermes Agent"]
  A -- "atlas_ui_render / atlas_ui_update (Validated JSON · 77 blocks)" --> C["Live Interactive Canvas"]
  C -- "Edits, notes, table cells, progress & selections" --> S[("SQLite WAL Library + Live Draft")]
  S -- "pre_llm_call diff + atlas_ui_get (next turn)" --> A
```

![Real Hermes Desktop conversation showing an inline operational canvas, live series crosshair, and Send changes to the chat](docs/screenshots/desktop-conversation-en.png)

---

## Why version `1.3.0` stands out

| Capability | What it delivers |
| --- | --- |
| **77 blocks in 9 categories** | Charts (`series`, `waterfall`, `funnel`, `heatmap`, `radar`, `donut`…), editable tables, forms, checklists, maps, routes, Kanban, Gantt, calendar, 2×2 matrix, org trees, calculator, quiz, flashcards, and budget planner. |
| **Isolated namespace & hardened standalone (`1.3.0`)** | Dedicated `atlas_ui_*` tools (`atlas_ui` toolset), `hermes atlas-ui` CLI, `/atlas-ui` command, and `/atlas-ui` route coexist cleanly with other plugins; standalone `hermes atlas-ui serve` requires a random per-start access token (`HttpOnly` cookie or `X-Atlas-Token` header) on every API call. |
| **Token-efficient & cache-safe (`1.2.2–1.3.0`)** | Byte-stable chat `instructions` preserve provider prompt caching; saved canvases send compact pointers + bounded diffs once (deduplicating follow-up turns and ignoring view-only clicks); `atlas_ui_components` returns 93%-smaller compact shapes; `pre_llm_call` delivers inline diffs without duplicating user text; `patch_block` edits blocks without full regeneration; compact tool schemas (~1.2k tokens) and `SKILL.md` (~1.8k tokens). |
| **Lossless human ↔ agent round-trip** | `live_state()` preserves unsaved user drafts across `atlas_ui_update` and `atlas_ui_export`; `session_key` links survive Hermes `v0.23.6` session compression; plain-language summaries cover all **21 interactive block types**. |
| **Native across Hermes & Atlas** | Compact Hermes Desktop/Webapp extension (`473 KB`, below the `512 KB` legacy loader cap), sandboxed live frame (`::atlas{…}`) in external framed chat hosts, Web Dashboard tab (`366 KB`), and optional loopback app (`hermes atlas-ui serve`). |
| **6 offline export formats** | High-DPI **PNG**, paginated A4 **PDF** with smart whitespace page breaks, Excel-ready **CSV** (UTF-8 BOM + formula neutralisation), single-file **interactive HTML** (`~571 KB`), **Markdown**, and **JSON**. |
| **Fast, safe & zero dependencies** | Zero extra Node or Python packages to install; custom GFM renderer (`SafeMarkdown`) with raw HTML stripped; SHA-256 `script-src` CSP with zero network calls in exported HTML. |

---

## Quick Install

Requires **Hermes Agent `0.21.0+`** (**`0.23.6+`** recommended for multi-profile Desktop/Webapp RPC and immediate `/atlas-ui` dispatch). All UI bundles ship pre-built in the repository.

```sh
# Install from the Hermes Plugin Catalog (once listed) or directly from GitHub
hermes plugins install atlas-intelligent-ui --enable
# or: hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Optional) Install on additional Hermes profiles
hermes -p work plugins install atlas-intelligent-ui --enable

# Run all 13 live health checks
hermes atlas-ui doctor --live
```

- **Hermes Desktop & Webapp**: open **Capabilities → Plugins** and enable both switches on **Atlas Intelligent UI** (**Agent** + **Desktop**). Click **Rescan** if Desktop was already open during CLI installation.
- **Web Dashboard (`hermes dashboard`)**: reload the browser to see the **Atlas** tab.
- **Framed chat hosts (`::atlas{…}`)**: work automatically once the plugin is enabled on the profile — every `::atlas{…}` directive renders a live sandboxed canvas synced with the host theme and composer.
- **Explicit toolset lists**: if your `config.yaml` defines `platform_toolsets`, include `atlas` (`hermes tools enable atlas --platform cli`).

> Upgrading from `1.0` (`hermes-atlas`)? Reinstall once and run `hermes atlas-ui migrate` — your library and settings come along automatically ([Migration Guide](docs/MIGRATION.md)).

---

## Real Product Showcase Across Surfaces

### 1. Hermes Web Dashboard, Desktop Page & 77-Block Catalogue

One React codebase adapts natively to every host's theme tokens — light or dark, English or Portuguese — showing live connection status, recent chats, the saved library, and an interactive 77-block catalogue:

| Hermes Web Dashboard (light theme, English) | Hermes Desktop `/atlas-ui` Page (dark theme) |
| --- | --- |
| ![Hermes Web Dashboard Atlas tab in English light theme](docs/screenshots/dashboard-en.png) | ![Hermes Desktop Atlas page in dark theme with live canvas](docs/screenshots/desktop-atlas-page.png) |

![Interactive 77-block catalogue alongside a live Cloud FinOps budget simulator](docs/screenshots/canvas-catalog.png)

### 2. Framed Chat Hosts & Desktop Windows (`::atlas{…}`)

In framed chat clients, `::atlas{…}` mounts a sandboxed `iframe` (`sandbox="allow-scripts allow-downloads"`, without `allow-same-origin`) that auto-sizes its height, follows light/dark themes, suppresses duplicate headings inside nested frames, and stages structured change summaries in the message box:

| Desktop Chat Window (nested sandbox frame) | Web Chat Host (dark theme) |
| --- | --- |
| ![Desktop chat window framing a FinOps simulator and Waterfall chart](docs/screenshots/atlas-desktop-chat.png) | ![Web chat framing an operational canvas in dark theme](docs/screenshots/chat-frame-dark.png) |
| **Web Chat Host (light theme)** | **Round-trip: user edits summarised in the chat composer** |
| ![Web chat framing the canvas in light theme](docs/screenshots/chat-frame-light.png) | ![Detailed summary of canvas edits placed in the chat message box](docs/screenshots/chat-frame-changes.png) |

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

The **21 blocks marked with `*`** carry full bidirectional user state read by `atlas_ui_get` and summarised automatically in plain language. Browse schemas and examples in the **[English 77-Block Catalogue Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-77-Block-Catalogue)**.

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

### Sample declarative JSON (`atlas_ui_render`)

```json
{
  "title": "Cloud Operations & Microsoft 365 Rollout — Q4",
  "description": "Executive tracking across corporate mailboxes, weekly throughput, and licensing.",
  "blocks": [
    { "type": "metric", "id": "boxes", "title": "Migrated mailboxes", "value": "384 of 420", "detail": "91.4% complete" },
    { "type": "metric", "id": "spend", "title": "Monthly spend", "value": "$8,420", "detail": "-11.8% vs. legacy" },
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

---

## Agent Tools, Commands & Configuration

### The 7 tools in the `atlas_ui` toolset

| Tool | Purpose |
| --- | --- |
| `atlas_ui_components` | Lists all 77 blocks, filters by category, searches bilingually with synonyms, or returns exact schemas + examples for up to 6 types. |
| `atlas_ui_render` | Validates and stores revision `1` of a canvas (up to 32 blocks), returning surface-aware presentation guidance. |
| `atlas_ui_update` | Applies up to 40 atomic operations (`add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) while preserving live user drafts. |
| `atlas_ui_get` | Reads a canvas (`full`, `outline`, or `text`) merged with the user's current state. |
| `atlas_ui_list` | Accent-insensitive search across the active profile's canvas library. |
| `atlas_ui_export` | Exports the canvas (including live drafts) as `html`, `markdown`, or `json` and returns `MEDIA:<path>`. |
| `atlas_ui_resources` | Read-only check of disk, available RAM, swap, CPU count, and load averages on the Hermes host. |

### In-chat & terminal commands

```text
# In any conversation (dispatched immediately even during active runs on Hermes 0.23+)
/atlas-ui                                        library summary and recent canvases
/atlas-ui list [query]                           accent-insensitive title search
/atlas-ui show <id or title> [revision]          print full Markdown
/atlas-ui export <id or title> [html|md|json]    export and attach file

# In a terminal
hermes atlas-ui status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui    # options: reply_style, context_hints, resources_tool, locale
```

---

## Disclosure

- **Network & telemetry:** No telemetry and no network calls to third-party services. Exported HTML locks its inline script by SHA-256 Content-Security-Policy (`default-src 'none'`) and only loads HTTPS images or media explicitly cited by a canvas block.
- **No self-updating code & no credential-file reads:** Never fetches code from GitHub and never reads `.env` or `auth.json` files. Inside Hermes, settings and keys are read exclusively through `agent.secret_scope.get_secret` and Hermes's own authenticated Desktop/Dashboard transports.
- **Stored data & writes:** Canvases, revisions, live user drafts (`live_state`), and session bindings live per profile in SQLite (`WAL`) under `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db` (copying a legacy `plugin-data/hermes-atlas/atlas.db` read-only once on migration if present). `atlas_ui_export` writes `.html`, `.md`, or `.json` files under `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/exports/` (keeping the 60 most recent files) or to the explicit destination passed to `hermes atlas-ui export`.
- **Reads outside plugin data:** `atlas_ui_resources` (enabled by default; disable with `resources_tool: false`) reads local machine disk, memory, swap, CPU count, load averages, and uptime (`/proc/meminfo`, `/proc/stat`, `/proc/uptime`, `os.statvfs`) when an agent calls it. `hermes atlas-ui doctor` reads `config.yaml` read-only (`load_config_readonly`) to report disabled toolsets or stale plugin lists without creating or writing to the database.
- **Hermes surfaces & user-gated actions:** Registers 7 tools (`atlas_ui_*`), 1 `pre_llm_call` hook (appends a short one-shot note on the next turn in the same session after you edit a canvas, when `context_hints` is enabled), `/atlas-ui`, `hermes atlas-ui`, a Desktop chat renderer + `/atlas-ui` route (`desktop/plugin.js`, within `@hermes/plugin-sdk`), a Web Dashboard tab + `/api/plugins/atlas-intelligent-ui/` routes, and an in-process Gateway RPC handler (`plugin.atlas-intelligent-ui.http`, allowlisted to its own API paths). Canvas buttons and forms never execute code or send chat messages on their own — they stage plain text in your composer for you to review and send. Note: `hermes atlas-ui` uses the `atlas-ui` CLI subcommand (independent of the unrelated `atlas` community plugin).
- **Optional standalone server:** Owner-run `hermes atlas-ui serve` starts an optional loopback-only (`127.0.0.1`) FastAPI web app that proxies chat turns to the local Hermes API server (`127.0.0.1:8642`).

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

**[MIT Licence](LICENSE)** © 2026 **sesantanajr** · Independent community project, not affiliated with Nous Research.


**Compatibility:** use the `atlas_ui` toolset and `atlas-ui` commands alongside the unrelated pursuit-tracker `atlas`. See [namespace migration](docs/MIGRATION.md#namespace-isolation-next-release). Existing canvas data and `::atlas{…}` references are preserved.
