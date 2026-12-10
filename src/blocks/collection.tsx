import React, { useEffect, useRef, useState } from "react";
import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  Columns3,
  Image as ImageIcon,
  LayoutGrid,
  List as ListIcon,
  MessageSquarePlus,
} from "lucide-react";
import type { Block, CollectionItem, Interaction } from "../types";
import "./collection.css";
import cinema from "./cinema.webp";
import { CanvasLink } from "./CanvasLink";
import {
  ThumbnailArt,
  inferThumbnailTheme,
  isSafeInlineDataImage,
  isTrustedThumbnailHost,
} from "./thumbnails";
import { formatNumber, intlLocale, t } from "../i18n";

type CollectionBlock = Extract<Block, { type: "collection" }>;
type Props = {
  block: CollectionBlock;
  state: Interaction;
  change: (patch: Partial<Interaction>) => void;
  onAction?: (text: string) => void;
};

const SUBTITLE_KEYS = new Set([
  "genero",
  "genre",
  "categoria",
  "category",
  "tipo",
  "type",
  "subtitulo",
  "subtitle",
]);
const HELPER_TITLE_KEYS = new Set(["original", "titulo original", "original title"]);

function foldKey(key: string): string {
  return key
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLowerCase();
}

function splitMetadata(
  metadata?: Record<string, string>,
  itemTitle = "",
): {
  subtitle: string | null;
  rest: [string, string][];
} {
  const entries = Object.entries(metadata ?? {});
  let subtitle: string | null = null;
  let originalTitle: string | null = null;
  const rest: [string, string][] = [];
  const foldedItemTitle = foldKey(itemTitle);
  for (const [k, v] of entries) {
    const fk = foldKey(k);
    if (subtitle === null && SUBTITLE_KEYS.has(fk) && v.trim()) {
      subtitle = v.trim();
    } else if (HELPER_TITLE_KEYS.has(fk) && v.trim()) {
      if (foldKey(v) !== foldedItemTitle && !foldedItemTitle.includes(foldKey(v))) {
        originalTitle = v.trim();
      }
    } else {
      rest.push([k, v]);
    }
  }
  if (originalTitle) {
    subtitle = subtitle ? `${subtitle} · ${originalTitle}` : originalTitle;
  }
  return { subtitle, rest };
}

function externalUrl(value: string | null | undefined, image = false) {
  if (!value || (image && value.startsWith("data:"))) return null;
  try {
    const url = new URL(value);
    if (url.username || url.password) return null;
    if (url.protocol === "https:" || (!image && url.protocol === "http:"))
      return url;
  } catch {
    // Imported historical records can contain incomplete links.
  }
  return null;
}

const PHOTO_SIZES = new Set(["coast", "orbit", "rain", "dining"]);

const LEADING_RANK_RE = /^\s*(?:#?\d{1,3}\s*(?:[.º°)\-:]|ª)\s+)/;

function cleanRankedTitle(title: string, stripRank: boolean): string {
  if (!stripRank) return title;
  const cleaned = title.replace(LEADING_RANK_RE, "").trim();
  return cleaned || title;
}

function renderInlineEmphasis(text: string): React.ReactNode {
  if (!text.includes("*")) return text;
  const tokens = text.split(/(\*\*[^*\n]+\*\*|\*[^*\n]+\*)/g);
  if (tokens.length === 1) return text;
  return tokens.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return <strong key={idx}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
      return <em key={idx}>{part.slice(1, -1)}</em>;
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

// Inline raster data:image/ posters (server-verified) and trusted static media CDNs load
// automatically with zero clicks. Unknown third-party origins still require explicit click consent.
function Cover({
  item,
  index,
  bulkApproved,
}: {
  item: CollectionItem;
  index: number;
  bulkApproved: boolean;
}) {
  const [status, setStatus] = useState<"placeholder" | "loaded" | "error">(
    "placeholder",
  );
  const inlineSrc = isSafeInlineDataImage(item.image_url) ? item.image_url : null;
  const url = inlineSrc ? null : externalUrl(item.image_url, true);
  const trusted = !!url && isTrustedThumbnailHost(url.hostname);
  const resolvedSrc =
    status !== "error"
      ? inlineSrc ?? (url && (trusted || status === "loaded" || bulkApproved) ? url.href : null)
      : null;
  if (resolvedSrc) {
    return (
      <div className="collection-cover" data-has-img="true">
        <img
          src={resolvedSrc}
          alt=""
          referrerPolicy="no-referrer"
          loading={inlineSrc ? "eager" : "lazy"}
          decoding={inlineSrc ? "sync" : "async"}
          onError={() => setStatus("error")}
        />
      </div>
    );
  }
  const usePhotoSlice =
    !!item.illustration && PHOTO_SIZES.has(item.illustration);
  const coverStyle = usePhotoSlice
    ? ({ ["--cover-image" as string]: `url("${cinema}")` } as React.CSSProperties)
    : undefined;
  const artTheme = inferThumbnailTheme(item, index);
  return (
    <div
      className="collection-cover"
      data-illustration={usePhotoSlice ? item.illustration || undefined : undefined}
      style={coverStyle}
    >
      {!usePhotoSlice && <ThumbnailArt theme={artTheme} title={item.title} />}
      {url && !trusted && (
        <button
          type="button"
          className="collection-image-trigger"
          title={url.hostname}
          aria-label={t("Carregar imagem de {title} em {host}", {
            title: item.title,
            host: url.hostname,
          })}
          onClick={() => setStatus("loaded")}
        >
          <ImageIcon size={14} />
          {status === "error"
            ? t("Tentar imagem novamente")
            : t("Carregar imagem")}
        </button>
      )}
    </div>
  );
}

function ItemSource({ item }: { item: CollectionItem }) {
  const url = externalUrl(item.source?.url);
  return url && item.source ? (
    <CanvasLink
      className="collection-source"
      href={url.href}
      target="_blank"
      rel="noreferrer noopener"
    >
      {item.source.title}
      <ArrowUpRight size={13} aria-hidden="true" />
    </CanvasLink>
  ) : null;
}

const scoreText = (item: CollectionItem) =>
  item.score == null ? "—" : `${formatNumber(item.score, 1)}/100`;
const scoreHeading = () => t("Nota{as_score}", { as_score: "" });

function ComparisonTable({ items }: { items: CollectionItem[] }) {
  const labels = new Set(
    items.flatMap((item) => Object.keys(item.metadata ?? {})),
  );
  return (
    <div
      className="collection-matrix"
      role="region"
      aria-label={t("Comparação lado a lado")}
      tabIndex={0}
    >
      <table>
        <caption>{t("Comparação dos itens selecionados")}</caption>
        <thead>
          <tr>
            <th scope="col">{t("Critério")}</th>
            {items.map((item) => (
              <th key={item.id} scope="col">
                {cleanRankedTitle(item.title, true)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.some((item) => !!item.description) && (
            <tr>
              <th scope="row">{t("Descrição")}</th>
              {items.map((item) => (
                <td key={item.id}>{item.description ? renderInlineEmphasis(item.description) : "—"}</td>
              ))}
            </tr>
          )}
          {items.some((item) => item.score != null) && (
            <tr>
              <th scope="row">{scoreHeading()}</th>
              {items.map((item) => (
                <td key={item.id}>{scoreText(item)}</td>
              ))}
            </tr>
          )}
          {[...labels].map((label) => (
            <tr key={label}>
              <th scope="row">{label}</th>
              {items.map((item) => (
                <td key={item.id}>
                  {item.metadata &&
                  Object.prototype.hasOwnProperty.call(item.metadata, label)
                    ? item.metadata[label]
                    : "—"}
                </td>
              ))}
            </tr>
          ))}
          {items.some((item) => item.source) && (
            <tr>
              <th scope="row">{t("Fonte")}</th>
              {items.map((item) => (
                <td key={item.id}>
                  {item.source ? <ItemSource item={item} /> : "—"}
                </td>
              ))}
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

export function CollectionView({ block, state, change, onAction }: Props) {
  const [comparing, setComparing] = useState(false);
  const [layout, setLayout] = useState<"list" | "grid">("list");
  const [approvedUrls, setApprovedUrls] = useState<Record<string, true>>({});
  const rail = useRef<HTMLDivElement>(null);
  const [railEdges, setRailEdges] = useState({ left: false, right: false });
  const selectedIds = state.selected_ids ?? [];
  const selected = selectedIds.flatMap((id) =>
    block.items.filter((item) => item.id === id),
  );
  const untrustedUrls = block.items
    .map((item) => externalUrl(item.image_url, true))
    .filter((u): u is URL => !!u && !isTrustedThumbnailHost(u.hostname))
    .map((u) => u.href);
  const pendingUrls = untrustedUrls.filter((u) => !approvedUrls[u]);
  const sort = state.collection_sort ?? "original";
  const sorted = [...block.items];
  if (sort === "score")
    sorted.sort((a, b) => (b.score ?? -1) - (a.score ?? -1));
  if (sort === "title")
    sorted.sort((a, b) =>
      a.title.localeCompare(b.title, intlLocale(), { numeric: true }),
    );
  const compareOpen = comparing && selected.length > 1;
  useEffect(() => {
    const element = rail.current;
    if (!element || layout !== "grid") {
      setRailEdges((prev) => (prev.left || prev.right ? { left: false, right: false } : prev));
      return;
    }
    const update = () => {
      const left = element.scrollLeft > 2;
      const right =
        element.scrollWidth - element.clientWidth - element.scrollLeft > 2;
      setRailEdges((previous) =>
        previous.left === left && previous.right === right
          ? previous
          : { left, right },
      );
    };
    update();
    const observer =
      typeof ResizeObserver === "undefined" ? null : new ResizeObserver(update);
    observer?.observe(element);
    element.addEventListener("scroll", update, { passive: true });
    return () => {
      observer?.disconnect();
      element.removeEventListener("scroll", update);
    };
  }, [compareOpen, block.items.length, layout]);
  const scrollRail = (direction: number) => {
    const element = rail.current;
    if (element)
      element.scrollBy({
        left: direction * Math.max(1, element.clientWidth * 0.85),
      });
  };
  const count = selected.length;
  const toggle = (id: string) =>
    change({
      selected_ids: selectedIds.includes(id)
        ? selectedIds.filter((entry) => entry !== id)
        : [...selectedIds, id],
    });
  const draft = () => {
    const names = selected
      .map((item) => `• ${cleanRankedTitle(item.title, true)} [${item.id}]`)
      .join("\n");
    const request = t("Analise minha seleção em “{title}”.", {
      title: block.title,
    });
    const focus =
      count > 1
        ? t("Compare as alternativas e explique as diferenças mais relevantes.")
        : t("Explique os pontos fortes e as limitações deste item.");
    onAction?.(`${request} ${focus}\n\n${names}`);
  };
  return (
    <div className="collection-view" data-layout={layout}>
      {(block.items.length > 1 || pendingUrls.length > 0 || compareOpen) && (
        <div className="collection-tools">
          {!compareOpen && block.items.length > 1 && (
            <label>
              {t("Ordenar")}
              <select
                value={sort}
                onChange={(event) =>
                  change({
                    collection_sort: event.target
                      .value as Interaction["collection_sort"],
                  })
                }
              >
                <option value="original">{t("Ordem original")}</option>
                {block.items.some((item) => item.score != null) && (
                  <option value="score">{t("Maior nota")}</option>
                )}
                <option value="title">{t("Título (A–Z)")}</option>
              </select>
            </label>
          )}
          {!compareOpen && pendingUrls.length > 0 && (
            <button
              type="button"
              onClick={() =>
                setApprovedUrls((prev) => {
                  const next = { ...prev };
                  for (const u of pendingUrls) next[u] = true;
                  return next;
                })
              }
            >
              <ImageIcon size={15} />
              {t("Carregar miniaturas ({n})", { n: pendingUrls.length })}
            </button>
          )}
          {block.items.length > 1 && (
            <button
              type="button"
              disabled={count < 2}
              aria-pressed={compareOpen}
              onClick={() => setComparing(!compareOpen)}
            >
              <Columns3 size={15} />
              {compareOpen ? t("Voltar aos cartões") : t("Comparar selecionados")}
            </button>
          )}
          {!compareOpen && block.items.length > 1 && (
            <button
              type="button"
              className="collection-layout-btn"
              aria-label={layout === "list" ? t("Ver em grade") : t("Ver em lista")}
              title={layout === "list" ? t("Ver em grade") : t("Ver em lista")}
              onClick={() => setLayout(layout === "list" ? "grid" : "list")}
            >
              {layout === "list" ? <LayoutGrid size={15} /> : <ListIcon size={15} />}
            </button>
          )}
        </div>
      )}
      {!compareOpen && layout === "grid" && (railEdges.left || railEdges.right) && (
        <div className="collection-pagination">
          <span>
            {block.items.length === 1
              ? t("{n} item", { n: block.items.length })
              : t("{n} itens", { n: block.items.length })}
          </span>
          <div>
            <button
              type="button"
              aria-label={t("Itens anteriores")}
              disabled={!railEdges.left}
              onClick={() => scrollRail(-1)}
            >
              <ChevronLeft size={17} />
            </button>
            <button
              type="button"
              aria-label={t("Próximos itens")}
              disabled={!railEdges.right}
              onClick={() => scrollRail(1)}
            >
              <ChevronRight size={17} />
            </button>
          </div>
        </div>
      )}
      {compareOpen ? (
        <ComparisonTable items={selected} />
      ) : (
        <div
          ref={rail}
          className="collection-cards"
          data-layout={layout}
          role="region"
          aria-label={t("Itens de {title}", { title: block.title })}
          tabIndex={0}
        >
          {sorted.map((item, visibleIndex) => {
            const isSelected = selectedIds.includes(item.id);
            const itemIndex = block.items.indexOf(item);
            const itemHref = externalUrl(item.image_url, true)?.href;
            const sourceUrl = externalUrl(item.source?.url);
            const showRank = layout === "list" && block.items.length > 1;
            const displayTitle = cleanRankedTitle(item.title, showRank);
            const badgeText = item.badge?.trim() || "";
            const highlightText = item.highlight?.trim() || "";
            const { subtitle, rest } =
              layout === "list"
                ? splitMetadata(item.metadata, displayTitle)
                : { subtitle: null, rest: Object.entries(item.metadata ?? {}) };
            const pickControl = (
              <label className="collection-pick">
                <input
                  type="checkbox"
                  aria-label={t("Selecionar {title}", {
                    title: displayTitle,
                  })}
                  checked={isSelected}
                  disabled={!isSelected && count >= 4}
                  onChange={() => toggle(item.id)}
                />
                {isSelected ? t("Selecionado") : t("Selecionar")}
              </label>
            );
            return (
              <article
                key={item.id}
                className="collection-card"
                data-layout={layout}
                data-selected={isSelected}
                data-tone={(itemIndex >= 0 ? itemIndex : visibleIndex) % 4}
              >
                <Cover
                  key={item.image_url || item.id}
                  item={item}
                  index={itemIndex >= 0 ? itemIndex : visibleIndex}
                  bulkApproved={!!(itemHref && approvedUrls[itemHref])}
                />
                <div className="collection-card-body">
                  <div className="collection-head-row">
                    <div className="collection-title-wrap">
                      {showRank && (
                        <span className="collection-rank" aria-hidden="true">
                          {visibleIndex + 1}.
                        </span>
                      )}
                      <h4>
                        {layout === "list" && sourceUrl ? (
                          <CanvasLink
                            className="collection-title-link"
                            href={sourceUrl.href}
                            target="_blank"
                            rel="noreferrer noopener"
                            title={item.source?.title || sourceUrl.hostname}
                          >
                            {displayTitle}
                          </CanvasLink>
                        ) : (
                          displayTitle
                        )}
                      </h4>
                    </div>
                    <div className="collection-head-meta">
                      {badgeText && (
                        <span className="collection-badge">{badgeText}</span>
                      )}
                      {item.score != null && (
                        <span className="collection-score">
                          {t("Nota {score}", { score: scoreText(item) })}
                        </span>
                      )}
                      {layout === "list" && pickControl}
                    </div>
                  </div>
                  {subtitle && <div className="collection-subtitle">{subtitle}</div>}
                  {item.description && (
                    <p className="collection-desc">
                      {renderInlineEmphasis(item.description)}
                    </p>
                  )}
                  {highlightText && (
                    <p className="collection-highlight">
                      {renderInlineEmphasis(highlightText)}
                    </p>
                  )}
                  {rest.length > 0 && (
                    <dl className="collection-facts">
                      {rest.map(([label, value]) => (
                        <div key={label} className="collection-fact">
                          <dt>{layout === "list" ? `${label}:` : label}</dt>
                          <dd>{value}</dd>
                        </div>
                      ))}
                    </dl>
                  )}
                  {layout === "grid" && (
                    <div className="collection-row-actions">
                      <ItemSource item={item} />
                      {pickControl}
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
      {(count > 0 || layout === "grid") && (
        <div className="collection-footer">
          <span role="status">
            {count
              ? t("{n} de 4 selecionados", { n: count })
              : t("Selecione até 4 itens")}
          </span>
          {onAction && (
            <button
              className="primary"
              type="button"
              disabled={!count}
              onClick={draft}
            >
              <MessageSquarePlus size={15} /> {t("Usar seleção no chat")}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
