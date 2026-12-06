/**
 * The frame protocol (1.1.2): how an exported canvas page talks to the page that frames it.
 *
 * The Atlas portal shows a canvas in a sandboxed iframe (no shared origin, no cookies, no storage).
 * The two sides exchange plain messages with `postMessage`:
 *
 *   canvas → host  { source: "atlas-canvas", version: 1, type, ... }
 *     ready      { id, revision, title, atlas }   the page is drawn and listening
 *     height     { height }                       the height the page needs, to size the frame
 *     state      { canvas, changes }              what the person did (state, edits, order) and
 *                                                 a readable summary of it, to keep and to send
 *     action     { text }                         text for the chat composer (never sent by itself)
 *     fullscreen {}                               the person asked for a bigger view
 *
 *   host → canvas  { source: "atlas-host", version: 1, type, ... }
 *     hello      { theme?, state?, locale? }      theme of the host and the state it kept
 *     theme      { theme }                        the host switched between light and dark
 *     export     { format }                       png | pdf | csv | html | json
 *     reset      {}                               back to the canvas as the agent wrote it
 *
 * Only messages from the parent window are read, and a restored state can change only what the
 * person could change by hand (interaction state, block order, calculator values); the blocks'
 * content always comes from the page itself.
 */
import type { Block, Canvas, Interaction } from "../types";
import { analyticsKinds } from "../blocks/analytics";
import { blockTable, tableRows } from "../blocks/tabular";
import { t } from "../i18n";

export const PROTOCOL = 1;
export type HostMessage =
  | { type: "hello"; theme?: string; state?: unknown; locale?: string; hideTitle?: boolean }
  | { type: "theme"; theme?: string }
  | { type: "export"; format?: string }
  | { type: "reset" };

export function readHostMessage(data: unknown): HostMessage | null {
  if (!data || typeof data !== "object") return null;
  const message = data as { source?: unknown; version?: unknown; type?: unknown };
  if (message.source !== "atlas-host" || message.version !== PROTOCOL || typeof message.type !== "string") return null;
  if (!["hello", "theme", "export", "reset"].includes(message.type)) return null;
  return data as HostMessage;
}

export function canvasMessage(type: string, payload: Record<string, unknown> = {}) {
  return { source: "atlas-canvas", version: PROTOCOL, type, ...payload };
}

const isObject = (value: unknown): value is Record<string, unknown> =>
  !!value && typeof value === "object" && !Array.isArray(value);

/**
 * `original` with what a saved copy says the person did: their block order (when it names exactly
 * the same blocks), the interaction state of known blocks and calculator values within bounds.
 */
export function restoreCanvas(original: Canvas, saved: unknown): Canvas {
  if (!isObject(saved) || saved.id !== original.id || !Array.isArray(saved.blocks)) return original;
  const known = new Map(original.blocks.map((block) => [block.id, block]));
  const savedBlocks = saved.blocks.filter(isObject);
  const ids = savedBlocks.map((block) => block.id);
  const sameSet = ids.length === known.size && ids.every((id) => typeof id === "string" && known.has(id));
  const ordered = sameSet ? ids.map((id) => known.get(id as string)!) : original.blocks;
  const blocks = ordered.map((block): Block => {
    if (block.type !== "calculator") return block;
    const copy = savedBlocks.find((b) => b.id === block.id && b.type === "calculator");
    const inputs = Array.isArray(copy?.inputs) ? copy!.inputs : [];
    return {
      ...block,
      inputs: block.inputs.map((input, i) => {
        const value = isObject(inputs[i]) ? Number(inputs[i].value) : NaN;
        return Number.isFinite(value) && value >= input.min && value <= input.max ? { ...input, value } : input;
      }),
    };
  });
  const state: { [key: string]: Interaction } = {};
  if (isObject(saved.state))
    for (const [id, value] of Object.entries(saved.state))
      if (known.has(id) && isObject(value)) state[id] = value as Interaction;
  return { ...original, blocks, state: { ...original.state, ...state } };
}

function label(block: Block) {
  return `“${block.title}”`;
}

/** What only changes the view (a filter, a sort, the task or month on screen, folded branches):
 *  worth keeping for the person, not worth a message to the agent. */
const VIEW_KEYS = ["query", "sort_column", "sort_reverse", "series_view", "active_item", "collection_sort", "hidden_series"];
const VIEW_VALUES = new Set<string>([
  "gantt",
  "calendar",
  "tree",
  "gallery",
  "map",
  "places",
  "glossary",
  "code",
  "carousel",
  "accordion",
  "timer",
  ...analyticsKinds,
]);
function meaningful(block: Block, state: Interaction): Record<string, unknown> {
  const out: Record<string, unknown> = { ...state };
  for (const key of VIEW_KEYS) delete out[key];
  if (VIEW_VALUES.has(block.type)) delete out.values;
  for (const [key, value] of Object.entries(out)) if (value === undefined) delete out[key];
  return out;
}

function readJsonIds(raw: string | undefined): string[] {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.filter((x): x is string => typeof x === "string") : [];
  } catch {
    return [];
  }
}

/**
 * What the person changed, in a few readable lines, for the message they can send to the agent.
 * Unknown kinds of change fall back to "changed the block".
 */
export function describeChanges(original: Canvas, current: Canvas): string[] {
  const lines: string[] = [];
  const before = new Map(original.blocks.map((block) => [block.id, block]));
  const orderBefore = original.blocks.map((block) => block.id).join("|");
  const orderNow = current.blocks.map((block) => block.id).join("|");
  if (orderBefore !== orderNow)
    lines.push(t("Reorganizei os blocos: {order}.", { order: current.blocks.map((block) => block.title).join(" → ") }));
  for (const block of current.blocks) {
    const now: Interaction = current.state?.[block.id] ?? {};
    const was: Interaction = original.state?.[block.id] ?? {};
    if (JSON.stringify(now) === JSON.stringify(was) && JSON.stringify(block) === JSON.stringify(before.get(block.id)))
      continue;
    const name = label(block);
    if (now.collapsed !== was.collapsed && now.collapsed) lines.push(t("Recolhi o bloco {block}.", { block: name }));
    if (now.width !== was.width && now.width && now.width !== "auto")
      lines.push(
        now.width === "half"
          ? t("Deixei o bloco {block} em meia largura.", { block: name })
          : t("Deixei o bloco {block} em largura total.", { block: name }),
      );
    if ((now.note ?? "") !== (was.note ?? "")) {
      lines.push(
        now.note
          ? t("Anotei em {block}: “{note}”.", { block: name, note: now.note })
          : t("Removi a nota de {block}.", { block: name }),
      );
    }
    if (block.type === "checklist" && JSON.stringify(now.checked ?? []) !== JSON.stringify(was.checked ?? [])) {
      const done = (now.checked ?? []).map((i) => block.items[i]).filter(Boolean);
      lines.push(
        done.length
          ? t("Em {block}, marquei: {items}.", { block: name, items: done.join("; ") })
          : t("Em {block}, desmarquei todos os itens.", { block: name }),
      );
      continue;
    }
    if (
      block.type === "table" &&
      (JSON.stringify(now.cells ?? {}) !== JSON.stringify(was.cells ?? {}) ||
        JSON.stringify(now.added_rows ?? []) !== JSON.stringify(was.added_rows ?? []))
    ) {
      const edits = Object.entries(now.cells ?? {}).map(([key, value]) => {
        const [row, column] = key.split(":").map(Number);
        return t("linha {row}, {column}: “{value}”", {
          row: row + 1,
          column: block.columns[column] ?? column + 1,
          value,
        });
      });
      const added = (now.added_rows ?? []).map((row) =>
        t("nova linha ({values})", { values: row.map((v, i) => `${block.columns[i] ?? i + 1}: “${v}”`).join(", ") }),
      );
      const allEdits = [...edits, ...added];
      lines.push(
        allEdits.length
          ? t("Editei a tabela {block}: {edits}.", { block: name, edits: allEdits.join("; ") })
          : t("Restaurei a tabela {block} ao original.", { block: name }),
      );
      continue;
    }
    if (block.type === "gantt" && JSON.stringify(now.progress ?? {}) !== JSON.stringify(was.progress ?? {})) {
      const updates = Object.entries(now.progress ?? {}).map(([id, pct]) => {
        const task = block.tasks.find((item) => item.id === id)?.label ?? id;
        return `${task}: ${pct}%`;
      });
      lines.push(
        updates.length
          ? t("Em {block}, atualizei o progresso: {updates}.", { block: name, updates: updates.join("; ") })
          : t("Em {block}, restaurei o progresso original.", { block: name }),
      );
      continue;
    }
    if (block.type === "form" && JSON.stringify(now.fields ?? {}) !== JSON.stringify(was.fields ?? {})) {
      const answers = Object.entries(now.fields ?? {})
        .filter(([, value]) => String(value).trim())
        .map(([id, value]) => `${block.fields.find((f) => f.id === id)?.label ?? id}: ${value}`);
      lines.push(t("Preenchi o formulário {block}: {answers}.", { block: name, answers: answers.join("; ") || "—" }));
      continue;
    }
    if ((block.type === "kanban" || block.type === "matrix") && JSON.stringify(now.values ?? {}) !== JSON.stringify(was.values ?? {})) {
      const moves = Object.entries(now.values ?? {}).map(([id, target]) => {
        if (block.type === "kanban") {
          const task = block.tasks.find((item) => item.id === id)?.label ?? id;
          return `${task} → ${block.columns.find((c) => c.id === target)?.label ?? target}`;
        }
        const item = block.items.find((entry) => entry.id === id)?.label ?? id;
        return `${item} → ${block.quadrants.find((q) => q.id === target)?.label ?? target}`;
      });
      lines.push(t("Em {block}, movi: {moves}.", { block: name, moves: moves.join("; ") || "—" }));
      continue;
    }
    if (block.type === "comparison" && now.selected !== was.selected && now.selected != null) {
      lines.push(t("Em {block}, escolhi {option}.", { block: name, option: block.options[now.selected]?.name ?? "" }));
      continue;
    }
    if (block.type === "collection" && JSON.stringify(now.selected_ids ?? []) !== JSON.stringify(was.selected_ids ?? [])) {
      const picked = (now.selected_ids ?? [])
        .map((id) => block.items.find((item) => item.id === id)?.title ?? id)
        .filter(Boolean);
      lines.push(
        picked.length
          ? t("Em {block}, escolhi {option}.", { block: name, option: picked.join("; ") })
          : t("Em {block}, desmarquei todos os itens.", { block: name }),
      );
      continue;
    }
    if (block.type === "flashcards" && JSON.stringify(now.known_ids ?? []) !== JSON.stringify(was.known_ids ?? [])) {
      const known = (now.known_ids ?? [])
        .map((id) => block.items.find((card) => card.id === id)?.question ?? id)
        .filter(Boolean);
      lines.push(
        known.length
          ? t("Em {block}, marquei: {items}.", { block: name, items: known.join("; ") })
          : t("Em {block}, desmarquei todos os itens.", { block: name }),
      );
      continue;
    }
    if (block.type === "calculator") {
      const old = before.get(block.id);
      if (old && old.type === "calculator" && JSON.stringify(old.inputs) !== JSON.stringify(block.inputs)) {
        lines.push(
          t("Ajustei a simulação {block}: {values}.", {
            block: name,
            values: block.inputs.map((input) => `${input.label} = ${input.value}`).join("; "),
          }),
        );
        continue;
      }
    }
    if (JSON.stringify(now.values ?? {}) !== JSON.stringify(was.values ?? {}) && !VIEW_VALUES.has(block.type)) {
      const nv = now.values ?? {};
      if (block.type === "checklist_group") {
        const chosen = new Set(readJsonIds(nv.selected));
        const tasks = block.groups
          .flatMap((g) => g.tasks)
          .filter((task) => chosen.has(task.id))
          .map((task) => task.label);
        lines.push(
          tasks.length
            ? t("Em {block}, marquei: {items}.", { block: name, items: tasks.join("; ") })
            : t("Em {block}, desmarquei todos os itens.", { block: name }),
        );
        continue;
      }
      if (block.type === "steps_list") {
        const done = block.steps.filter((step) => nv[step.id] === "1").map((step) => step.title);
        lines.push(
          done.length
            ? t("Em {block}, marquei: {items}.", { block: name, items: done.join("; ") })
            : t("Em {block}, desmarquei todos os itens.", { block: name }),
        );
        continue;
      }
      if (block.type === "multi_choice") {
        const chosen = new Set(readJsonIds(nv.selected));
        const labels = block.options.filter((o) => chosen.has(o.id)).map((o) => o.label);
        lines.push(
          labels.length
            ? t("Em {block}, escolhi {option}.", { block: name, option: labels.join("; ") })
            : t("Em {block}, desmarquei todos os itens.", { block: name }),
        );
        continue;
      }
      if (block.type === "single_choice" || block.type === "segmented" || block.type === "poll") {
        const id = nv.vote ?? nv.value ?? nv.choice;
        const opt = block.options.find((o) => o.id === id)?.label ?? id;
        if (opt) {
          lines.push(t("Em {block}, escolhi {option}.", { block: name, option: opt }));
          continue;
        }
      }
      if (block.type === "product" && nv.variant) {
        const variant = block.variants.find((v) => v.id === nv.variant)?.label ?? nv.variant;
        lines.push(t("Em {block}, escolhi {option}.", { block: name, option: variant }));
        continue;
      }
      if (block.type === "decision_tree" && nv.path) {
        const byId = new Map(block.nodes.map((n) => [n.id, n.label]));
        const trail = nv.path
          .split(",")
          .map((id) => byId.get(id) ?? id)
          .join(" → ");
        lines.push(t("Em {block}, escolhi {option}.", { block: name, option: trail }));
        continue;
      }
      if (block.type === "budget_planner") {
        const items = block.items
          .filter((item) => Object.hasOwn(nv, item.id))
          .map((item) => `${item.label} × ${nv[item.id]}`);
        if (items.length) {
          lines.push(t("Em {block}, ajustei o orçamento: {items}.", { block: name, items: items.join("; ") }));
          continue;
        }
      }
      if (block.type === "document" && nv.draft !== undefined) {
        lines.push(t("Editei o documento {block} ({n} caracteres).", { block: name, n: Array.from(nv.draft).length }));
        continue;
      }
      if (block.type === "quiz") {
        const id = nv.answer ?? nv.choice;
        const opt = block.options.find((o) => o.id === id)?.label ?? id;
        if (opt) {
          lines.push(t("Em {block}, respondi: {answer}.", { block: name, answer: opt }));
          continue;
        }
      }
      if (
        block.type === "short_answer" ||
        block.type === "long_answer" ||
        block.type === "number_input" ||
        block.type === "slider" ||
        block.type === "date_picker"
      ) {
        const unit = "unit" in block && block.unit ? ` ${block.unit}` : "";
        const val = (nv.value ?? "").trim();
        if (val) {
          lines.push(t("Em {block}, respondi: {answer}.", { block: name, answer: cleanText(val, 100) + unit }));
          continue;
        }
      }
      if (block.type === "date_range" && (nv.start || nv.end)) {
        lines.push(t("Em {block}, respondi: {answer}.", { block: name, answer: `${nv.start || "—"} → ${nv.end || "—"}` }));
        continue;
      }
      if (block.type === "rating" && nv.value) {
        lines.push(t("Em {block}, respondi: {answer}.", { block: name, answer: `${nv.value}/${block.stars ?? 5} ★` }));
        continue;
      }
      if (block.type === "toggle" && nv.value) {
        lines.push(
          t("Em {block}, respondi: {answer}.", { block: name, answer: nv.value === "true" ? t("sim") : t("não") }),
        );
        continue;
      }
    }
    const rest = (state: Interaction) => ({ ...meaningful(block, state), width: undefined, collapsed: undefined, note: undefined });
    if (JSON.stringify(rest(now)) !== JSON.stringify(rest(was))) lines.push(t("Mexi no bloco {block}.", { block: name }));
  }
  return lines;
}

/** The message the person can send: a header naming the canvas, then the changes. */
export function changesMessage(canvas: Canvas, lines: string[]) {
  if (!lines.length) return "";
  return `${t("Atualizei o canvas “{title}”:", { title: canvas.title })}\n${lines.map((line) => `- ${line}`).join("\n")}`;
}

function sliceCodePoints(text: string, limit: number): string {
  const chars = Array.from(text);
  return chars.length > limit ? chars.slice(0, limit - 1).join("").trimEnd() + "…" : text;
}

function cleanText(value: unknown, limit = 140): string {
  const plain = String(value ?? "").replace(/\s+/g, " ").trim();
  return sliceCodePoints(plain, limit);
}

/**
 * Concise plain-text summary of a canvas (<= 960 chars) for accessible text-alternative panels in
 * framing chat apps (such as the Atlas portal's "Alternativa em texto").
 */
export function summarizeCanvas(canvas: Canvas): string {
  const parts: string[] = [];
  if (canvas.description?.trim()) parts.push(cleanText(canvas.description, 220));
  for (const block of canvas.blocks) {
    const state: Interaction = canvas.state?.[block.id] ?? {};
    let piece = block.title;
    if (block.type === "metric") {
      piece = `${block.title}: ${block.value}${block.detail ? ` (${cleanText(block.detail, 60)})` : ""}`;
    } else if (block.type === "checklist") {
      const done = (state.checked ?? []).length;
      const sample = block.items.slice(0, 4).map((item) => cleanText(item, 40)).join(", ");
      piece = `${block.title} (${done}/${block.items.length})${sample ? `: ${sample}` : ""}`;
    } else if (block.type === "table") {
      const rows = tableRows(block, state);
      const sample = rows
        .slice(0, 2)
        .map((row) => row.cells.slice(0, 4).map((c) => cleanText(c, 32)).join(" / "))
        .join("; ");
      piece = `${block.title} (${rows.length}): ${sample || block.columns.join(", ")}`;
    } else if (block.type === "gantt") {
      const sample = block.tasks
        .slice(0, 4)
        .map((task) => `${cleanText(task.label, 36)} ${state.progress?.[task.id] ?? task.progress ?? 0}%`)
        .join(", ");
      piece = `${block.title}: ${sample}`;
    } else {
      const record = block as Record<string, unknown>;
      const prose =
        block.type === "document"
          ? (state.values?.draft ?? block.body)
          : (record.text ?? record.body ?? record.quote ?? record.summary);
      if (typeof prose === "string" && prose.trim()) {
        piece = `${block.title}: ${cleanText(prose, 110)}`;
      } else {
        const tabular = blockTable(block, state);
        if (tabular && tabular.rows.length) {
          const sample = tabular.rows
            .slice(0, 2)
            .map((row) => row.slice(0, 3).map((c) => cleanText(c, 32)).join(": "))
            .join("; ");
          piece = `${block.title}: ${sample}`;
        }
      }
    }
    if (state.note?.trim()) {
      piece += ` [${t("Nota: {note}", { note: cleanText(state.note, 80) })}]`;
    }
    parts.push(piece);
  }
  const joined = parts.filter(Boolean).join(" · ");
  return sliceCodePoints(joined, 960);
}
