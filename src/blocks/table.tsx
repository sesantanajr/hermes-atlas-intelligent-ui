/**
 * The table block (1.1.2, expanded in 1.2.0): filter, sort by any column, edit cells in place
 * (with Tab / Shift+Tab navigation), append or remove rows (`added_rows`), totals for numeric
 * columns and the rows as CSV.
 *
 * Edits never change the block the agent wrote: original cell edits live in `cells` (keyed by
 * original row and column) and appended rows live in `added_rows`, so sorting and filtering keep
 * working, the person can restore the original, and the agent sees every change.
 */
import React, { useContext, useRef, useState } from "react";
import { Download, Plus, RotateCcw, Search, X } from "lucide-react";
import type { Block, Interaction } from "../types";
import { formatNumber, getLocale, intlLocale, t } from "../i18n";
import { PreviewContext } from "./CanvasLink";
import { columnTotals, parseNumber, parseSortableDate, tableRows, type TableRowEntry, toCsv } from "./tabular";
import { downloadTextFile, safeName } from "./exporters";

type TableBlock = Extract<Block, { type: "table" }>;

const foldAccents = (value: string) =>
  value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

export function TableView({
  block,
  state,
  set,
}: {
  block: TableBlock;
  state: Interaction;
  set: (patch: Partial<Interaction>) => void;
}) {
  const preview = useContext(PreviewContext);
  const [editing, setEditing] = useState<{ row: number; column: number; value: string } | null>(null);
  const skipBlur = useRef(false);
  const query = state.query || "";
  const needle = foldAccents(query);
  const cells = state.cells ?? {};
  const addedRows = state.added_rows ?? [];
  const locale = getLocale();
  const all = tableRows(block, state);
  const visible = all
    .filter((row) => !needle || row.cells.some((c) => foldAccents(c).includes(needle)))
    .sort((a, b) => {
      if (state.sort_column == null || state.sort_column >= block.columns.length) return 0;
      const ca = String(a.cells[state.sort_column] ?? "").trim();
      const cb = String(b.cells[state.sort_column] ?? "").trim();
      if (!ca && !cb) return 0;
      if (!ca) return 1;
      if (!cb) return -1;
      return (state.sort_reverse ? -1 : 1) * compare(ca, cb, locale);
    });
  const totals = columnTotals(visible.map((row) => row.cells), block.columns.length, locale);
  const numeric = totals.map((total) => total !== null);
  const anyTotal = numeric.some(Boolean) && visible.length > 1;
  const totalChanges = Object.keys(cells).length + addedRows.length;

  const writeCell = (target: TableRowEntry | undefined, rowIndex: number, column: number, rawValue: string) => {
    const clean = rawValue.slice(0, 2000);
    if (target?.added && target.addedIndex !== undefined) {
      const nextAdded = addedRows.map((r, idx) =>
        idx === target.addedIndex ? block.columns.map((_, c) => (c === column ? clean : (r[c] ?? ""))) : r,
      );
      set({ added_rows: nextAdded });
      return nextAdded;
    }
    const key = `${rowIndex}:${column}`;
    const original = block.rows[rowIndex]?.[column] ?? "";
    const next = { ...cells };
    if (clean === original) delete next[key];
    else next[key] = clean;
    set({ cells: next });
    return undefined;
  };

  const commit = (moveDelta?: number) => {
    if (!editing) return;
    const target = all.find((r) => r.index === editing.row);
    const nextAdded = writeCell(target, editing.row, editing.column, editing.value);
    if (!moveDelta) {
      setEditing(null);
      return;
    }
    const pos = visible.findIndex((r) => r.index === editing.row);
    if (pos < 0) {
      setEditing(null);
      return;
    }
    const flat = pos * block.columns.length + editing.column + moveDelta;
    if (flat < 0 || flat >= visible.length * block.columns.length) {
      setEditing(null);
      return;
    }
    const nextRow = visible[Math.floor(flat / block.columns.length)];
    const nextCol = flat % block.columns.length;
    const nextValue =
      nextRow.added && nextAdded && nextRow.addedIndex !== undefined
        ? (nextAdded[nextRow.addedIndex]?.[nextCol] ?? "")
        : nextRow.index === editing.row && nextCol === editing.column
          ? editing.value
          : (nextRow.cells[nextCol] ?? "");
    setEditing({ row: nextRow.index, column: nextCol, value: nextValue });
  };

  const addRow = () => {
    if (preview || addedRows.length >= 50) return;
    const blank = block.columns.map(() => "");
    const nextAdded = [...addedRows, blank];
    const newRowIndex = block.rows.length + addedRows.length;
    set({ added_rows: nextAdded, ...(query ? { query: "" } : {}) });
    setEditing({ row: newRowIndex, column: 0, value: "" });
  };

  const removeAddedRow = (addedIndex: number) => {
    const nextAdded = addedRows.filter((_, idx) => idx !== addedIndex);
    setEditing(null);
    set({ added_rows: nextAdded });
  };

  const csv = () =>
    downloadTextFile(
      `${safeName(block.title, "tabela")}.csv`,
      toCsv({ columns: block.columns, rows: visible.map((row) => row.cells) }, locale === "en" ? "," : ";"),
      "text/csv;charset=utf-8",
    );
  return (
    <>
      <div className="table-bar">
        <label className="table-search">
          <Search size={16} />
          <input
            aria-label={t("Filtrar {title}", { title: block.title })}
            placeholder={t("Filtrar linhas...")}
            maxLength={300}
            value={query}
            onChange={(e) => set({ query: e.target.value.slice(0, 300) })}
          />
        </label>
        <span className="chip" aria-live="polite">
          {query
            ? t("{n} de {total} linhas", { n: visible.length, total: all.length })
            : t("{n} linhas", { n: all.length })}
        </span>
        {!preview && addedRows.length < 50 && (
          <button className="btn small ghost" onClick={addRow} title={t("Adicionar linha à tabela")}>
            <Plus size={14} /> {t("Nova linha")}
          </button>
        )}
        {totalChanges > 0 && !preview && (
          <button className="btn small ghost" onClick={() => set({ cells: {}, added_rows: [] })}>
            <RotateCcw size={14} /> {t("Restaurar original ({n})", { n: totalChanges })}
          </button>
        )}
        <button className="btn small ghost" onClick={csv} disabled={preview} title={t("Baixar dados (CSV)")}>
          <Download size={14} /> CSV
        </button>
      </div>
      <div className={`table-scroll${all.length > 30 ? " tall" : ""}`}>
        <table>
          <thead>
            <tr>
              {block.columns.map((c, i) => (
                <th
                  key={i}
                  className={numeric[i] ? "numeric" : ""}
                  aria-sort={
                    state.sort_column === i ? (state.sort_reverse ? "descending" : "ascending") : "none"
                  }
                >
                  <button
                    onClick={() =>
                      set({
                        sort_column: i,
                        sort_reverse: state.sort_column === i ? !state.sort_reverse : false,
                      })
                    }
                  >
                    {c} {state.sort_column === i ? (state.sort_reverse ? "↓" : "↑") : ""}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {visible.map((row) => (
              <tr key={row.index} className={row.added ? "added-row" : undefined}>
                {row.cells.map((value, column) => {
                  const key = `${row.index}:${column}`;
                  const changed = row.added ? true : key in cells;
                  const isEditing = editing?.row === row.index && editing.column === column;
                  return (
                    <td
                      key={column}
                      className={[
                        numeric[column] ? "numeric" : "",
                        changed ? "edited" : "",
                        preview ? "" : "editable",
                      ]
                        .filter(Boolean)
                        .join(" ")}
                      title={
                        row.added
                          ? t("Linha adicionada por você")
                          : changed
                            ? t("Editado. Original: {text}", { text: block.rows[row.index]?.[column] || "—" })
                            : preview
                              ? undefined
                              : t("Clique duas vezes para editar")
                      }
                      tabIndex={preview ? undefined : 0}
                      onDoubleClick={() => !preview && setEditing({ row: row.index, column, value })}
                      onKeyDown={(event) => {
                        if (preview || isEditing) return;
                        if (event.key === "Enter" || event.key === "F2") {
                          event.preventDefault();
                          setEditing({ row: row.index, column, value });
                        }
                      }}
                    >
                      {isEditing ? (
                        <input
                          className="cell-input"
                          autoFocus
                          aria-label={t("Editar {column}", { column: block.columns[column] })}
                          value={editing.value}
                          onChange={(e) => setEditing({ ...editing, value: e.target.value })}
                          onBlur={() => {
                            if (skipBlur.current) {
                              skipBlur.current = false;
                              return;
                            }
                            commit();
                          }}
                          onKeyDown={(event) => {
                            if (event.key === "Enter") {
                              event.preventDefault();
                              skipBlur.current = true;
                              commit();
                            } else if (event.key === "Tab") {
                              event.preventDefault();
                              skipBlur.current = true;
                              commit(event.shiftKey ? -1 : 1);
                            } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
                              event.preventDefault();
                              skipBlur.current = true;
                              commit(event.key === "ArrowDown" ? block.columns.length : -block.columns.length);
                            } else if (event.key === "Escape") {
                              event.preventDefault();
                              skipBlur.current = true;
                              setEditing(null);
                            }
                          }}
                        />
                      ) : (
                        <>
                          {value}
                          {row.added && column === block.columns.length - 1 && !preview && row.addedIndex !== undefined && (
                            <button
                              type="button"
                              className="row-remove"
                              data-export-skip
                              aria-label={t("Remover linha adicionada")}
                              title={t("Remover linha adicionada")}
                              onClick={(e) => {
                                e.stopPropagation();
                                removeAddedRow(row.addedIndex!);
                              }}
                            >
                              <X size={13} />
                            </button>
                          )}
                        </>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
          {anyTotal && (
            <tfoot>
              <tr>
                {totals.map((total, column) => (
                  <td key={column} className={total ? "numeric" : ""}>
                    {total ? (
                      <>
                        <small>{total.kind === "sum" ? t("Soma") : t("Média")}</small>
                        {total.prefix}
                        {formatNumber(total.value, 2)}
                        {total.suffix}
                      </>
                    ) : column === numeric.indexOf(false) ? (
                      t("Total ({n} linhas)", { n: visible.length })
                    ) : (
                      ""
                    )}
                  </td>
                ))}
              </tr>
            </tfoot>
          )}
        </table>
      </div>
      {!preview && (
        <p className="table-note">
          {t("Clique duas vezes numa célula para editar (Tab avança). As edições e linhas ficam no canvas e o Atlas consegue lê-las.")}
        </p>
      )}
    </>
  );
}

/** Numbers by value, dates chronologically, anything else alphabetically with digits read as numbers. */
function compare(a: string, b: string, locale: string) {
  const x = parseNumber(a, locale),
    y = parseNumber(b, locale);
  if (x !== null && y !== null) return x - y;
  const dx = parseSortableDate(a),
    dy = parseSortableDate(b);
  if (dx !== null && dy !== null) return dx - dy;
  return a.localeCompare(b, intlLocale(), { numeric: true });
}
