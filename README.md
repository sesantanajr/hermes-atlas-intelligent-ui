![Atlas Intelligent UI — Interactive canvases for Hermes Agent and Atlas UI](docs/hermes-atlas-cover.jpg)

# Atlas Intelligent UI

**Build and edit dashboards, tables, timelines and mini-apps inside Hermes. The agent can read your canvas edits and carry on from there.**

**🇺🇸 English** · **[🇧🇷 Ler em Português](README.pt-BR.md)** · **[📘 Wiki (English)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works)** · **[📖 Wiki (PT-BR)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki)** · **[80 blocks](skills/canvas/references/shapes.md)** · **[📋 Changelog](CHANGELOG.md)**

[![CI Checks](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/ci.yml)
[![Hermes 1.0.x](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/hermes-1.yml/badge.svg)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/actions/workflows/hermes-1.yml)
![Version](https://img.shields.io/badge/version-2.0.0-0b7a5c)
![Catalogue](https://img.shields.io/badge/catalogue-80%20blocks-0f766e)
[![Hermes Agent 1.0.0–1.0.8](https://img.shields.io/badge/Hermes%20Agent-1.0.0%20to%201.0.8-1f2937)](docs/COMPATIBILITY.md)
![Dependencies: none](https://img.shields.io/badge/dependencies-none%20%28Hermes%20core%29-555)
[![MIT Licence](https://img.shields.io/badge/licence-MIT-64748b)](LICENSE)

---

## Try Atlas 2.0

**[Download the interactive 80-block gallery](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/releases/download/v2.0.0/Atlas-2.0.0-Galeria.html)** · [Release 2.0.0 and downloads](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/releases/tag/v2.0.0)

Open the downloaded HTML in a browser. This Portuguese gallery works offline and exports JSON for the Atlas library.

Open **Atlas → Discover → Open template**. The sample covers eight weeks of fictional production data. Compare deliveries with targets, transpose the pivot table, adjust decision weights and tick a task. Save a revision, choose **Present** and navigate all seven blocks with the arrow keys.

- Select **Combine blocks**, then search by name or type. Selections keep their order across searches. Each canvas holds up to 32 blocks.
- Edit, duplicate or remove a block from its menu. The JSON editor validates changes before applying them. Use undo to recover earlier local edits.
- Group repeated entries with `pivot`, compare two measurements with `dumbbell` or rank alternatives with `scorecard`. Table exports respect your choices.
- Opening the latest revision in the library picks up the inline draft. If another window changed the draft, export your work as JSON before reopening the latest version.

All 80 types are available when Atlas is enabled. Hermes controls plugin and Desktop activation. See the [tested versions and limits](docs/COMPATIBILITY.md) and [block shapes](skills/canvas/references/shapes.md).

![Atlas 2.0 template and live chart in Portuguese](docs/screenshots/studio-2.png)

## What does Atlas Intelligent UI do?

In standard AI chats, complex answers collapse into walls of static prose, broken external poster URLs, or truncated tables. Whenever you tweak a number, tick off completed steps, reprioritise risks, or test a budget scenario, you have to re-explain your edits in text.

**Atlas Intelligent UI 2.0.0** offers 80 block types for compatible Hermes and Atlas chats. The agent selects blocks according to the request and presentation settings.

1. **Ask naturally** — *"Best 2026 movies released so far"*, *"Compare Claude vs GPT-5 vs Gemini"*, or *"Build a Q4 Microsoft 365 rollout dashboard with KPIs, weekly pace vs. target, wave schedule, department costs, and cutover risks"*.
2. **Block selection** — the plugin suggests a concise layout. Use `atlas_components(format="index")` to discover block names by category.
3. **Auto-resolved inline `2:3` posters & editorial cards** — the 4-stage artwork engine resolves real movie, series, album, and book covers (Wikimedia PT/EN + Apple iTunes BR/US + OpenLibrary + local SearXNG bridge + dead-URL healing) and inlines verified WebP/PNG `data:image/` thumbnails (`0` base64 tokens sent back to the LLM) so artwork renders crisp inside strict `sandbox` frames and offline HTML exports.
4. **Interact & sync back automatically** — double-click or `Tab` through table cells, append rows while totals recalculate live, slide Gantt task progress (`0%`–`100%`), pin personal notes to any block, drag cards across a 2×2 matrix, and inspect series charts with an interactive hover crosshair. Your edits persist in `live_state`, notify the agent on your next message via `pre_llm_call`, and merge cleanly across `atlas_update` (`patch_block`).

```mermaid
flowchart LR
  U["You ask in chat"] --> H["pre_llm_call Hook<br/>(Proactive Intent + Live Search + Draft Diffs)"]
  H --> A["Hermes Agent v1.0"]
  A -- "atlas_render / atlas_update (80 Blocks + 4-Stage Inline Posters)" --> C["Unclipped Interactive Canvas"]
  C -- "Edits, notes, table cells, progress & selections" --> S[("SQLite WAL Library + Live Draft")]
  S -- "Compact diff + atlas_get (0 base64 tokens)" --> H
```

---

## Changes in 1.7.0

Use `atlas_components(format="plan", q="sales dashboard")` for up to three field signatures, or pass up to six explicit names through `types`. The response omits examples. Existing discovery formats remain available. A heat map and a geographic map now lead to different suggestions.

Use `atlas_get(id=canvas_id, view="changes")` to inspect a draft against the latest saved revision. The response includes changed block IDs and a short summary. It leaves the change notification pending. If a successful save reports `refresh_required`, reopen the workspace before editing again. The revision has already been saved.

## Changes in 1.6.0

Charts, maps, study guides, workflows and research receive targeted suggestions. The agent can reuse verified results. Text mode and text-only channels keep their existing presentation. Posters share a 3.5 second budget so a slow image can be omitted while the content remains available.

## Features introduced in 1.4.0

![ChatGPT-grade 2026 movie curation in Atlas Intelligent UI v1.4.0 with 4-stage auto-resolved 2:3 posters, streaming badges, editorial highlights, bfi.org.uk +3 source badge, and an unclipped 15-row ranking table](docs/screenshots/curation-2026-showcase-en.png)

| What `v1.4.0` delivers | Technical architecture |
| --- | --- |
| **100% features enabled out of the box** | `proactive_visual_routing`, `auto_thumbnails`, `inline_thumbnails`, `context_hints`, `resources_tool`, and `reply_style: "auto"` are all **active by default** on every fresh or upgraded profile. |
| **Proactive Visual & Freshness Router (`< 0.15 ms`)** | `hermes_atlas/agent/intent.py` classifies curations/rankings, comparisons, plans/itineraries, KPI dashboards, calculators, and current-year freshness queries even before `atlas.db` exists (while staying silent on WhatsApp/Telegram, voice turns, and casual chat). |
| **4-Stage Universal Poster & Artwork Engine** | `hermes_atlas/agent/thumbnails.py` resolves and heals broken URLs via Wikimedia PT/EN (`pilicense=any`), Apple iTunes Search API (BR/US `600x600bb`), OpenLibrary Covers, and local SearXNG, converting verified images into compact WebP/PNG `data:image/` (`<= 96 KB` each). `Store` provides a dedicated `768 KB` inline-poster budget (keeping the strict `256 KB` cap on prose), while `compact.py` strips base64 to `[inline-poster]` (`0` wasted LLM tokens). |
| **Editorial `collection` & Compact Citation Pills** | `CollectionItem` supports `highlight` callout strips, `badge` pills (*Prime Video*, *Theatres · IMAX 70mm*), `*italic*`/`**bold**` inline emphasis, automatic leading-rank deduplication, eager poster rendering, and compact header source pills (`bfi.org.uk +3`). |
| **Whole, Unclipped 77 Blocks Across Hermes & Atlas** | Removed inner height clipping: tables render up to **30 rows completely whole** without inner scrollbars, framed hosts scale smoothly up to `16,000 px` (`2 MiB` frame revisions, `1 MiB` saved state, `loading="eager"`), and `desktop/plugin.js` stays at **`494 KB`** (below Hermes Desktop's `512 KiB` cap). |
| **Lossless Round-Trip & Multi-Profile Fleet Doctor** | `patch_block` updates fields or appends rows without full block regeneration; `hermes atlas doctor --live` runs **14 read-only checks**, including `profile fleet` and symlink/metadata drift detection so `hermes plugins update` works cleanly across every profile. |

![Real Hermes Desktop conversation showing an inline operational canvas, live series crosshair, and Send changes to the chat](docs/screenshots/desktop-conversation-en.png)

---

## Quick Install & Updating

The manifest requires Hermes Agent `0.21.0` or later. Integration tests cover `1.0.0` through `1.0.8`. The interfaces ship prebuilt and require no Node installation to run.

```sh
# Install directly from GitHub (or Hermes Plugin Catalog)
hermes plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# (Optional) Install on additional Hermes profiles — always use a real install per profile, never symlinks
hermes -p atlas-ai plugins install sesantanajr/hermes-atlas-intelligent-ui --enable

# Update from the configured source
hermes plugins update atlas-intelligent-ui
hermes -p atlas-ai plugins update atlas-intelligent-ui

# Run all 14 live health checks
hermes atlas doctor --live
```

- **Hermes Desktop & Webapp**: open **Capabilities → Plugins** and enable both switches on **Atlas Intelligent UI** (**Agent** + **Desktop**). Click **Rescan** if Desktop was open during CLI install/update.
- **Web Dashboard (`hermes dashboard`)**: reload the browser to see the **Atlas** tab.
- **Atlas Web Portal & Atlas Desktop (`::atlas{…}`)**: work automatically once enabled on the active profile — every `::atlas{…}` directive mounts an eager, auto-sized sandboxed canvas synced with light/dark themes and the message composer.
- **Multi-profile note**: Hermes refuses `hermes plugins update` on symlinked `plugins/` directories (`is a link to ..., outside the plugins directory`). Always keep real Git installs per profile; `hermes atlas doctor` flags any symlink or `.install-metadata.json` drift automatically ([Migration & Upgrade Guide](docs/MIGRATION.md)).

---

## Real Product Showcase Across Surfaces

### 1. Hermes Web Dashboard, Desktop Page & 80-Block Catalogue

One React codebase adapts natively to every host's theme tokens — light or dark, English or Portuguese — showing live connection status, recent chats, the saved library, and an interactive 80-block catalogue:

| Hermes Web Dashboard (light theme, English, `v1.4.0`) | Hermes Desktop `/atlas` Page (dark theme, `v1.4.0`) |
| --- | --- |
| ![Hermes Web Dashboard Atlas tab in English light theme](docs/screenshots/dashboard-en.png) | ![Hermes Desktop Atlas page in dark theme with live canvas](docs/screenshots/desktop-atlas-page.png) |

![Interactive 77-block catalogue alongside a live Cloud FinOps budget simulator](docs/screenshots/canvas-catalog.png)

### 2. Framed Chat Hosts & Desktop Windows (`::atlas{…}`)

In framed chat clients, `::atlas{…}` mounts a sandboxed `iframe` (`sandbox="allow-scripts allow-downloads"`, without `allow-same-origin`) that auto-sizes its full unclipped height up to `16,000 px`, follows light/dark themes, suppresses duplicate headings inside nested frames, and stages structured change summaries in the message box:

| Atlas Desktop Window (`Hermes 1.0.0` nested sandbox frame) | Web Chat Host (dark theme) |
| --- | --- |
| ![Desktop chat window framing a FinOps simulator and Waterfall chart](docs/screenshots/atlas-desktop-chat.png) | ![Web chat framing an operational canvas in dark theme](docs/screenshots/chat-frame-dark.png) |
| **Web Chat Host (light theme)** | **Round-trip: user edits summarised in the chat composer (`v1.4.0`)** |
| ![Web chat framing the canvas in light theme](docs/screenshots/chat-frame-light.png) | ![Detailed summary of canvas edits placed in the chat message box](docs/screenshots/chat-frame-changes.png) |

---

## Interactive Blocks in Action

| | |
| --- | --- |
| ![Series chart with vertical hover crosshair and live readout bar](docs/screenshots/canvas-series.png) | ![Gantt schedule with task progress at 85% and a pinned block note](docs/screenshots/canvas-gantt-note.png) |
| **Series chart with live crosshair (`series`)**: hover or use the keyboard to inspect every dataset on a date in the readout bar, or toggle to a data table. | **Interactive Gantt & block notes (`gantt` + `state.note`)**: click any task name or bar to slide progress (`0%`–`100%`) and pin personal notes to any block. |
| ![Accent-insensitive live block filter isolating the edited licensing table](docs/screenshots/canvas-filter.png) | ![Editable table with opaque elevated block menu, added row, and column totals](docs/screenshots/canvas-table.png) |
| **Accent-insensitive quick search**: on canvases with 4+ blocks, filter titles, notes, and cells live or fold/unfold everything at once. | **Smart editable table (`table`)**: renders up to 30 rows whole without clipping; edit cells (`Tab`/arrows), append rows, sort dates without false sums, and export CSV. |
| ![Monthly cloud budget planner, waterfall chart, and FinOps Kanban board](docs/screenshots/canvas-finops-apps.png) | ![Draggable 2x2 risk matrix across four quadrants](docs/screenshots/canvas-matrix.png) |
| **Declarative mini-apps (`budget_planner`, `waterfall`, `kanban`)**: simulate quantities against a spending cap, inspect cost breakdowns, and move sprint tasks across columns. | **2×2 Priority Matrix (`matrix`)**: drag risk or priority cards across quadrants (or use arrow keys); the agent reads where every item landed. |

![Monthly operational calendar with MX DNS cutover window selected](docs/screenshots/canvas-calendar.png)

---

## The 9 Categories & 80 Block Types

Blocks marked with `*` retain choices for the agent. See the [current catalogue reference](skills/canvas/references/shapes.md).

| Category | Count | Block types (`type`) |
| --- | :---: | --- |
| **Text & formatting** (`text`) | 9 | `text`, `heading`, `callout`, `quote`, `markdown`, `equation`, `badges`, `facts`, `article` |
| **Layout & organisation** (`layout`) | 7 | `tabs`, `accordion`, `cards`, `columns`, `carousel`, `steps_list`*, `table`* |
| **Forms** (`forms`) | 8 | `form`*, `short_answer`*, `long_answer`*, `number_input`*, `date_picker`*, `date_range`*, `single_choice`*, `multi_choice`* |
| **Interactive controls** (`controls`) | 10 | `checklist`*, `checklist_group`*, `flashcards`*, `toggle`*, `slider`*, `rating`*, `segmented`*, `poll`*, `quiz`*, `timer` |
| **Data visualisation** (`data`) | 21 | `metric`, `chart`, `series`, `donut`, `pie`, `scatter`, `bubble`, `radar`, `heatmap`, `histogram`, `waterfall`, `funnel`, `gauge`, `progress`, `sparkline`, `ranking`, `treemap`, `dashboard`, `pivot`*, `dumbbell`*, `scorecard`* |
| **Media & visual** (`media`) | 5 | `image`, `gallery`, `video`, `audio`, `diagram` |
| **Connected info** (`info`) | 10 | `map`, `places`, `route`, `product`*, `collection`*, `entity`, `bibliography`, `glossary`, `timeline`, `comparison` |
| **Apps & documents** (`apps`) | 6 | `document`*, `code`, `calculator`*, `kanban`*, `decision_tree`*, `budget_planner`* |
| **Planning** (`planning`) | 4 | `gantt`*, `calendar`, `matrix`*, `tree` |

### Sample declarative JSON (`atlas_render`)

```json
{
  "title": "Best 2026 Movies Released So Far",
  "sources": [{ "title": "Sight and Sound — BFI 2026", "url": "https://www.bfi.org.uk/sight-and-sound" }],
  "blocks": [
    {
      "type": "collection",
      "id": "picks",
      "title": "Top Must-Watch Releases",
      "items": [
        {
          "id": "odyssey",
          "title": "The Odyssey",
          "badge": "Theatres · IMAX 70mm",
          "score": 9.4,
          "description": "Directed by *Christopher Nolan* — Mythic voyage starring **Matt Damon** and **Zendaya**.",
          "highlight": "Standout: first feature shot 100% on next-generation quiet IMAX 70mm cameras.",
          "metadata": { "Director": "Christopher Nolan", "Genre": "Epic / Adventure", "Year": "2026" }
        }
      ]
    },
    {
      "type": "table",
      "id": "ranking",
      "title": "Full 2026 Leaderboard",
      "columns": ["#", "Film", "Director", "Critics", "Where to watch"],
      "rows": [["1", "The Odyssey", "Christopher Nolan", "94%", "Theatres · IMAX"]]
    }
  ]
}
```

---

## Agent Tools, Commands & Configuration

### The 7 tools in the `atlas` toolset

| Tool | Purpose |
| --- | --- |
| `atlas_components` | Lists all 80 blocks, filters by category, searches bilingually with synonyms, or returns compact `shape` signatures (~93% smaller than raw JSON Schema) + examples for up to 6 types. |
| `atlas_render` | Auto-enriches missing/broken `collection` & `entity` posters in 4 stages, normalises aliases, validates and stores revision `1` (up to 32 blocks), returning surface-aware delivery guidance. |
| `atlas_update` | Applies up to 40 atomic operations (`patch_block`, `add_block`, `replace_block`, `remove_block`, `move_block`, `set`, `set_sources`, `set_state`) while preserving live user drafts (`live_state`). |
| `atlas_get` | Reads a canvas (`full`, `outline`, or `text`) merged with the user's current state (stripping inline base64 posters to `[inline-poster]` so `0` tokens are wasted). |
| `atlas_list` | Accent-insensitive search across the active profile's canvas library. |
| `atlas_export` | Exports the canvas (including live drafts and inline posters) as `html`, `markdown`, or `json` and returns `MEDIA:<path>`. |
| `atlas_resources` | Read-only check of disk, available RAM, swap, CPU count, and load averages on the Hermes host. |

### All 7 configuration settings (100% enabled by default)

| Setting | Default | Values | Purpose |
| --- | :---: | --- | --- |
| `proactive_visual_routing` | `true` | `true` / `false` | Proactive `< 0.15 ms` visual & live-search intent hints in `pre_llm_call` on canvas-capable surfaces. |
| `auto_thumbnails` | `true` | `true` / `false` | 4-stage automatic poster/cover lookup and broken-URL healing for `collection` and `entity` blocks. |
| `inline_thumbnails` | `true` | `true` / `false` | Converts resolved thumbnails into compact WebP/PNG `data:image/` so strict `sandbox` frames and offline exports never show broken images. |
| `context_hints` | `true` | `true` / `false` | Notifies the agent once on the next turn after you modify a canvas in the session. |
| `resources_tool` | `true` | `true` / `false` | Exposes the read-only `atlas_resources` host diagnostics tool. |
| `reply_style` | `auto` | `auto`, `file`, `directive`, `text` | Automatically adapts canvas delivery to Desktop/Webapp, Atlas Web/Desktop, CLI, or messaging apps. |
| `locale` | `auto` | `auto`, `pt-BR`, `en` | Language for `/atlas`, `hermes atlas`, and exports (`auto` follows Hermes/host). |

### In-chat & terminal commands

```text
# In any conversation (dispatched immediately even during active runs on Hermes 0.23+ / 1.0)
/atlas                                        library summary and recent canvases
/atlas list [query]                           accent-insensitive title search
/atlas show <id or title> [revision]          print full Markdown
/atlas export <id or title> [html|md|json]    export and attach file

# In a terminal
hermes atlas status | list | show | export | doctor [--live] | migrate | serve
hermes plugins config atlas-intelligent-ui
```

---

## Disclosure

- **Network & telemetry:** Zero telemetry. Exported HTML (`viewer.html`) locks its inline script by SHA-256 Content-Security-Policy (`default-src 'none'`). When an agent calls `atlas_render` or `atlas_update` with `collection` or `entity` items and `auto_thumbnails` is enabled (default `true`; disable anytime with `auto_thumbnails: false`), the backend queries public Wikimedia, Apple iTunes Search, OpenLibrary Covers, or a configured local `SEARXNG_URL` to resolve missing or dead cover thumbnails and inlines verified JPEG/PNG/WebP bytes (`inline_thumbnails: true`) so clients make zero external image requests.
- **No self-updating code & no credential-file reads:** Never fetches executable code and never reads `.env` or `auth.json` files. Inside Hermes, settings and keys are read exclusively through `agent.secret_scope.get_secret` and Hermes's authenticated Desktop/Dashboard transports.
- **Stored data & writes:** Canvases, revisions (`256 KB` prose cap, up to `768 KB` with validated inline posters), live user drafts (`live_state`), and session bindings live per profile in SQLite (`WAL`) under `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/atlas.db`. `atlas_export` writes `.html`, `.md`, or `.json` files under `<HERMES_HOME>/plugin-data/atlas-intelligent-ui/exports/` (retaining the 60 most recent files).
- **Reads outside plugin data:** `atlas_resources` (disableable via `resources_tool: false`) reads local disk, memory, swap, CPU count, load averages, and uptime (`/proc/meminfo`, `/proc/stat`, `/proc/uptime`, `os.statvfs`). `hermes atlas doctor` reads `config.yaml` and sibling profile `plugin.yaml` / `.install-metadata.json` files strictly read-only.
- **Hermes surfaces & user-gated actions:** Registers 7 tools (`atlas_*`), 1 `pre_llm_call` hook (proactive visual/freshness routing + one-shot user-edit diffs), `/atlas`, `hermes atlas`, a Desktop renderer + `/atlas` route (`desktop/plugin.js`, `478 KiB`), a Web Dashboard tab + `/api/plugins/atlas-intelligent-ui/` routes, and an allowlisted in-process Gateway RPC handler (`plugin.atlas-intelligent-ui.http`). Canvas buttons and forms never execute code or auto-send chat messages — they stage plain text in your composer for review.
- **Optional standalone server:** Owner-run `hermes atlas serve` starts a loopback-only (`127.0.0.1`) FastAPI web app protected by a per-start 256-bit random access token.

---

## Complete Documentation (Bilingual Wiki EN & PT-BR)

| 🇺🇸 English Wiki | 🇧🇷 Wiki em Português | 📁 Repository Docs |
| --- | --- | --- |
| [Wiki Home (Bilingual)](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Início da Wiki](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki) | [Architecture (`ARCHITECTURE.md`)](docs/ARCHITECTURE.md) |
| [Overview & How It Works](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Overview-and-How-It-Works) | [Visão Geral e Como Funciona](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Visao-Geral-e-Como-Funciona) | [Compatibility (`COMPATIBILITY.md`)](docs/COMPATIBILITY.md) |
| [Installation & Quick Start](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Installation-and-Quick-Start) | [Instalação e Início Rápido](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Instalacao-e-Inicio-Rapido) | [Tools (`TOOLS.md`)](docs/TOOLS.md) |
| [Surfaces: Hermes & Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Surfaces-Hermes-and-Atlas) | [Superfícies: Hermes e Atlas](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Superficies-Hermes-e-Atlas) | [Security (`SECURITY.md`)](docs/SECURITY.md) |
| [Interactivity & Exports](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Interactivity-and-Exports) | [Interatividade e Exportação](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Interatividade-e-Exportacao) | [Migration & Upgrades (`MIGRATION.md`)](docs/MIGRATION.md) |
| [Complete 80-Block Catalogue](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-80-Block-Catalogue) | [Catálogo dos 80 Blocos](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Catalogo-dos-80-Blocos) | [Development (`DEVELOPMENT.md`)](docs/DEVELOPMENT.md) |
| [Tools, Commands & Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Tools-Commands-and-Configuration) | [Ferramentas, Comandos e Config](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Ferramentas-Comandos-e-Configuracao) | [Changelog (`CHANGELOG.md`)](CHANGELOG.md) |
| [Architecture, Security & Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/EN-Architecture-Security-and-Development) | [Arquitetura, Segurança e Dev](https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki/PT-Arquitetura-Seguranca-e-Desenvolvimento) | [MIT Licence (`LICENSE`)](LICENSE) |

---

**[MIT Licence](LICENSE)** © 2026 **sesantanajr** · Independent community project, not affiliated with Nous Research.
