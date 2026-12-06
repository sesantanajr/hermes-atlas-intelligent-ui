import React from "react";

export type SafeMarkdownProps = {
  children: string;
  renderLink?: (href: string | undefined, children: React.ReactNode) => React.ReactNode;
  renderImage?: (alt: string, src: string) => React.ReactNode;
};

type Align = "left" | "center" | "right" | undefined;

const TABLE_DELIM = /^\s*\|?\s*:?-{1,}:?(?:\s*\|\s*:?-{1,}:?)+\s*\|?\s*$/;
const HR_LINE = /^\s*(?:-\s*){3,}$|^\s*(?:\*\s*){3,}$|^\s*(?:_\s*){3,}$/;
const FENCE_OPEN = /^\s*(`{3,}|~{3,})\s*([\w+-]*)\s*$/;
const ATX_HEADING = /^\s{0,3}(#{1,6})\s+(.*?)(?:\s+#+\s*)?$/;
const UL_ITEM = /^(\s*)([-*+])\s+(.*)$/;
const OL_ITEM = /^(\s*)(\d+)[.)]\s+(.*)$/;
const TASK_BOX = /^\[([ xX])\]\s+(.*)$/;
const HTML_TAG = /<\/?[A-Za-z!][^>\n]*>/g;

function splitTableRow(line: string): string[] {
  const trimmed = line.trim().replace(/^\|/, "").replace(/\|$/, "");
  const cells: string[] = [];
  let current = "";
  for (let i = 0; i < trimmed.length; i++) {
    if (trimmed[i] === "\\" && i + 1 < trimmed.length && trimmed[i + 1] === "|") {
      current += "|";
      i++;
    } else if (trimmed[i] === "|") {
      cells.push(current.trim());
      current = "";
    } else {
      current += trimmed[i];
    }
  }
  cells.push(current.trim());
  return cells;
}

function parseAlignments(delim: string): Align[] {
  return splitTableRow(delim).map((cell) => {
    const left = cell.startsWith(":");
    const right = cell.endsWith(":");
    if (left && right) return "center";
    if (right) return "right";
    if (left) return "left";
    return undefined;
  });
}

function safeHref(raw: string | undefined): string | undefined {
  if (!raw) return undefined;
  try {
    const parsed = new URL(raw);
    if ((parsed.protocol === "http:" || parsed.protocol === "https:" || parsed.protocol === "mailto:") && !parsed.username && !parsed.password) {
      return parsed.href;
    }
  } catch {
    return undefined;
  }
  return undefined;
}

function defaultLink(href: string | undefined, children: React.ReactNode): React.ReactNode {
  const clean = safeHref(href);
  return clean ? (
    <a href={clean} target="_blank" rel="noreferrer">
      {children}
    </a>
  ) : (
    <span>{children}</span>
  );
}

/**
 * Parse `[label](href "optional title")` or `![alt](src)` starting at `start` (where `text[start]`
 * is `[` or `!`). Returns `[label, url, nextIndex]` or `null`.
 */
function readBracketLink(text: string, start: number): [string, string, number] | null {
  const bang = text[start] === "!";
  const open = bang ? start + 1 : start;
  if (text[open] !== "[") return null;
  let depth = 1;
  let i = open + 1;
  let label = "";
  while (i < text.length && depth > 0) {
    if (text[i] === "\\" && i + 1 < text.length) {
      label += text.slice(i, i + 2);
      i += 2;
      continue;
    }
    if (text[i] === "[") depth++;
    else if (text[i] === "]") {
      depth--;
      if (depth === 0) break;
    }
    label += text[i];
    i++;
  }
  if (depth !== 0 || text[i + 1] !== "(") return null;
  let j = i + 2;
  while (j < text.length && /\s/.test(text[j])) j++;
  let url = "";
  if (text[j] === "<") {
    j++;
    while (j < text.length && text[j] !== ">") url += text[j++];
    if (text[j] === ">") j++;
  } else {
    let parens = 0;
    while (j < text.length && !/\s/.test(text[j])) {
      if (text[j] === "(") parens++;
      else if (text[j] === ")") {
        if (parens === 0) break;
        parens--;
      }
      url += text[j++];
    }
  }
  // Optional title inside quotes before closing `)`.
  while (j < text.length && text[j] !== ")") j++;
  if (text[j] !== ")") return null;
  return [label, url.trim(), j + 1];
}

function renderInlines(
  source: string,
  linkFn: (href: string | undefined, children: React.ReactNode) => React.ReactNode,
  imageFn: (alt: string, src: string) => React.ReactNode,
  keyPrefix = "i",
): React.ReactNode[] {
  const text = source;
  const nodes: React.ReactNode[] = [];
  let plain = "";
  let i = 0;
  let seq = 0;
  const flush = () => {
    if (plain) {
      const cleaned = plain.replace(HTML_TAG, "");
      if (cleaned) nodes.push(cleaned);
      plain = "";
    }
  };
  while (i < text.length) {
    const ch = text[i];
    if (ch === "\\" && i + 1 < text.length && /[\\`*_{}[\]()#+\-.!|~<>]/.test(text[i + 1])) {
      plain += text[i + 1];
      i += 2;
      continue;
    }
    // Code span: one or more backticks.
    if (ch === "`") {
      let ticks = 0;
      while (text[i + ticks] === "`") ticks++;
      const fence = "`".repeat(ticks);
      const end = text.indexOf(fence, i + ticks);
      if (end !== -1) {
        flush();
        const raw = text.slice(i + ticks, end);
        const trimmed = raw.length >= 2 && raw.startsWith(" ") && raw.endsWith(" ") && raw.trim() ? raw.slice(1, -1) : raw;
        nodes.push(<code key={`${keyPrefix}-${seq++}`}>{trimmed}</code>);
        i = end + ticks;
        continue;
      }
      plain += fence;
      i += ticks;
      continue;
    }
    // Image `![alt](src)` — never emits `<img>` so untrusted URLs are never fetched automatically.
    if (ch === "!" && text[i + 1] === "[") {
      const parsed = readBracketLink(text, i);
      if (parsed) {
        flush();
        const [alt, src, next] = parsed;
        nodes.push(<React.Fragment key={`${keyPrefix}-${seq++}`}>{imageFn(alt.replace(HTML_TAG, ""), src)}</React.Fragment>);
        i = next;
        continue;
      }
    }
    // Link `[label](href)`.
    if (ch === "[") {
      const parsed = readBracketLink(text, i);
      if (parsed) {
        flush();
        const [label, href, next] = parsed;
        const inner = renderInlines(label, linkFn, imageFn, `${keyPrefix}-${seq}`);
        nodes.push(<React.Fragment key={`${keyPrefix}-${seq++}`}>{linkFn(href, inner)}</React.Fragment>);
        i = next;
        continue;
      }
    }
    // Bare GFM URL `https://...` or `http://...`.
    if ((ch === "h" || ch === "H") && /^https?:\/\/\S+/i.test(text.slice(i)) && (i === 0 || /[\s([<]/.test(text[i - 1]))) {
      const match = /^https?:\/\/[^\s<>()]+(?:\([^\s<>()]*\)[^\s<>()]*)*/i.exec(text.slice(i));
      if (match) {
        let url = match[0];
        while (/[.,;:!?]$/.test(url)) url = url.slice(0, -1);
        flush();
        nodes.push(<React.Fragment key={`${keyPrefix}-${seq++}`}>{linkFn(url, url)}</React.Fragment>);
        i += url.length;
        continue;
      }
    }
    // Strikethrough `~~...~~`.
    if (ch === "~" && text[i + 1] === "~") {
      const end = text.indexOf("~~", i + 2);
      if (end > i + 2) {
        flush();
        nodes.push(
          <del key={`${keyPrefix}-${seq++}`}>
            {renderInlines(text.slice(i + 2, end), linkFn, imageFn, `${keyPrefix}-${seq}`)}
          </del>,
        );
        i = end + 2;
        continue;
      }
    }
    // Strong + emphasis `***...***` or strong `**...**` / `__...__`.
    if ((ch === "*" && text[i + 1] === "*") || (ch === "_" && text[i + 1] === "_")) {
      const triple = ch === "*" && text[i + 2] === "*";
      const marker = triple ? "***" : ch + ch;
      const end = text.indexOf(marker, i + marker.length);
      if (end > i + marker.length) {
        flush();
        const inner = renderInlines(text.slice(i + marker.length, end), linkFn, imageFn, `${keyPrefix}-${seq}`);
        nodes.push(
          triple ? (
            <strong key={`${keyPrefix}-${seq++}`}>
              <em>{inner}</em>
            </strong>
          ) : (
            <strong key={`${keyPrefix}-${seq++}`}>{inner}</strong>
          ),
        );
        i = end + marker.length;
        continue;
      }
    }
    // Emphasis `*...*` or `_..._` (underscores require non-word boundary).
    if (ch === "*" || (ch === "_" && (i === 0 || !/\w/.test(text[i - 1])))) {
      if (text[i + 1] && !/\s/.test(text[i + 1])) {
        let end = i + 1;
        while (end < text.length) {
          if (text[end] === "\\") {
            end += 2;
            continue;
          }
          if (
            text[end] === ch &&
            !/\s/.test(text[end - 1]) &&
            (ch === "*" || end + 1 >= text.length || !/\w/.test(text[end + 1]))
          ) {
            break;
          }
          end++;
        }
        if (end < text.length && text[end] === ch) {
          flush();
          nodes.push(
            <em key={`${keyPrefix}-${seq++}`}>
              {renderInlines(text.slice(i + 1, end), linkFn, imageFn, `${keyPrefix}-${seq}`)}
            </em>,
          );
          i = end + 1;
          continue;
        }
      }
    }
    // Hard line break (`  \n` or `\\\n` inside a paragraph).
    if (ch === "\n") {
      if (plain.endsWith("  ") || plain.endsWith("\\")) {
        plain = plain.replace(/(?: {2,}|\\)$/, "");
        flush();
        nodes.push(<br key={`${keyPrefix}-${seq++}`} />);
      } else {
        plain += "\n";
      }
      i++;
      continue;
    }
    plain += ch;
    i++;
  }
  flush();
  return nodes;
}

function isTableStart(lines: string[], index: number): boolean {
  if (index + 1 >= lines.length) return false;
  return lines[index].includes("|") && TABLE_DELIM.test(lines[index + 1]);
}

function isBlockStarter(lines: string[], index: number): boolean {
  const line = lines[index];
  if (!line.trim()) return true;
  if (FENCE_OPEN.test(line) || ATX_HEADING.test(line) || HR_LINE.test(line)) return true;
  if (/^\s*>\s?/.test(line) || UL_ITEM.test(line) || OL_ITEM.test(line)) return true;
  return isTableStart(lines, index);
}

function renderBlocks(
  raw: string,
  linkFn: (href: string | undefined, children: React.ReactNode) => React.ReactNode,
  imageFn: (alt: string, src: string) => React.ReactNode,
  prefix = "b",
): React.ReactNode[] {
  const lines = raw.replace(/\r\n?/g, "\n").split("\n");
  const out: React.ReactNode[] = [];
  let i = 0;
  let seq = 0;

  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) {
      i++;
      continue;
    }

    // Fenced code block.
    const fence = FENCE_OPEN.exec(line);
    if (fence) {
      const marker = fence[1][0];
      const minLen = fence[1].length;
      const lang = fence[2];
      const closeRe = new RegExp(`^\\s*${marker}{${minLen},}\\s*$`);
      i++;
      const body: string[] = [];
      while (i < lines.length && !closeRe.test(lines[i])) body.push(lines[i++]);
      if (i < lines.length) i++;
      out.push(
        <pre key={`${prefix}-${seq++}`}>
          <code className={lang ? `language-${lang}` : undefined}>{body.join("\n")}</code>
        </pre>,
      );
      continue;
    }

    // ATX heading.
    const heading = ATX_HEADING.exec(line);
    if (heading) {
      const level = heading[1].length as 1 | 2 | 3 | 4 | 5 | 6;
      const Tag = `h${level}` as const;
      out.push(
        <Tag key={`${prefix}-${seq++}`}>{renderInlines(heading[2].trim(), linkFn, imageFn, `${prefix}-${seq}`)}</Tag>,
      );
      i++;
      continue;
    }

    // Horizontal rule.
    if (HR_LINE.test(line)) {
      out.push(<hr key={`${prefix}-${seq++}`} />);
      i++;
      continue;
    }

    // GFM pipe table.
    if (isTableStart(lines, i)) {
      const headers = splitTableRow(lines[i]);
      const aligns = parseAlignments(lines[i + 1]);
      i += 2;
      const rows: string[][] = [];
      while (i < lines.length && lines[i].trim() && lines[i].includes("|") && !FENCE_OPEN.test(lines[i])) {
        rows.push(splitTableRow(lines[i++]));
      }
      out.push(
        <table key={`${prefix}-${seq++}`}>
          <thead>
            <tr>
              {headers.map((cell, col) => (
                <th key={col} style={aligns[col] ? { textAlign: aligns[col] } : undefined}>
                  {renderInlines(cell, linkFn, imageFn, `${prefix}-${seq}-h${col}`)}
                </th>
              ))}
            </tr>
          </thead>
          {rows.length > 0 && (
            <tbody>
              {rows.map((row, r) => (
                <tr key={r}>
                  {headers.map((_, col) => (
                    <td key={col} style={aligns[col] ? { textAlign: aligns[col] } : undefined}>
                      {renderInlines(row[col] ?? "", linkFn, imageFn, `${prefix}-${seq}-r${r}c${col}`)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          )}
        </table>,
      );
      continue;
    }

    // Blockquote.
    if (/^\s*>\s?/.test(line)) {
      const quoteLines: string[] = [];
      while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
        quoteLines.push(lines[i++].replace(/^\s*>\s?/, ""));
      }
      out.push(
        <blockquote key={`${prefix}-${seq++}`}>
          {renderBlocks(quoteLines.join("\n"), linkFn, imageFn, `${prefix}-${seq}-q`)}
        </blockquote>,
      );
      continue;
    }

    // Unordered or ordered list (with optional GFM task boxes).
    const ul = UL_ITEM.exec(line);
    const ol = !ul ? OL_ITEM.exec(line) : null;
    if (ul || ol) {
      const ordered = !!ol;
      const startNum = ol ? Number(ol[2]) : 1;
      const baseIndent = (ul ? ul[1] : ol![1]).length;
      const items: { content: string[]; task?: boolean }[] = [];
      while (i < lines.length) {
        const l = lines[i];
        if (!l.trim()) {
          if (i + 1 < lines.length) {
            const nextUl = UL_ITEM.exec(lines[i + 1]);
            const nextOl = OL_ITEM.exec(lines[i + 1]);
            if ((ordered && nextOl && nextOl[1].length >= baseIndent) || (!ordered && nextUl && nextUl[1].length >= baseIndent)) {
              i++;
              continue;
            }
          }
          break;
        }
        const m = ordered ? OL_ITEM.exec(l) : UL_ITEM.exec(l);
        if (m && m[1].length === baseIndent) {
          const textPart = m[3];
          const task = TASK_BOX.exec(textPart);
          items.push(
            task
              ? { content: [task[2]], task: task[1].toLowerCase() === "x" }
              : { content: [textPart] },
          );
          i++;
        } else if (items.length && /^\s{2,}/.test(l)) {
          items[items.length - 1].content.push(l.slice(Math.min(baseIndent + 2, l.search(/\S/))));
          i++;
        } else {
          break;
        }
      }
      const ListTag = ordered ? "ol" : "ul";
      const listProps = ordered && startNum !== 1 ? { start: startNum } : undefined;
      out.push(
        <ListTag key={`${prefix}-${seq++}`} {...listProps}>
          {items.map((item, idx) => {
            const firstLine = item.content[0] ?? "";
            const rest = item.content.slice(1).join("\n");
            return (
              <li key={idx}>
                {item.task !== undefined && <input type="checkbox" checked={item.task} disabled readOnly />}{" "}
                {renderInlines(firstLine, linkFn, imageFn, `${prefix}-${seq}-li${idx}`)}
                {rest && renderBlocks(rest, linkFn, imageFn, `${prefix}-${seq}-sub${idx}`)}
              </li>
            );
          })}
        </ListTag>,
      );
      continue;
    }

    // Setext heading (`===` or `---` right under a single text line).
    if (i + 1 < lines.length && /^\s*(?:=+|-+)\s*$/.test(lines[i + 1]) && !TABLE_DELIM.test(lines[i + 1])) {
      const Tag = lines[i + 1].trim().startsWith("=") ? "h1" : "h2";
      out.push(
        <Tag key={`${prefix}-${seq++}`}>{renderInlines(line.trim(), linkFn, imageFn, `${prefix}-${seq}`)}</Tag>,
      );
      i += 2;
      continue;
    }

    // Paragraph.
    const para: string[] = [line];
    i++;
    while (i < lines.length && !isBlockStarter(lines, i)) {
      para.push(lines[i++]);
    }
    const rendered = renderInlines(para.join("\n"), linkFn, imageFn, `${prefix}-${seq}`);
    if (rendered.some((node) => typeof node !== "string" || node.trim() !== "")) {
      out.push(<p key={`${prefix}-${seq++}`}>{rendered}</p>);
    }
  }
  return out;
}

/**
 * Lightweight, deterministic GitHub Flavored Markdown renderer.
 * Raw HTML is stripped and remote images become inert text placeholders, so untrusted text can
 * neither execute markup nor trigger automatic network fetches.
 */
export const SafeMarkdown = React.memo(function SafeMarkdown({
  children,
  renderLink = defaultLink,
  renderImage = (alt) => <span>{alt}</span>,
}: SafeMarkdownProps) {
  return <>{renderBlocks(children || "", renderLink, renderImage)}</>;
});
