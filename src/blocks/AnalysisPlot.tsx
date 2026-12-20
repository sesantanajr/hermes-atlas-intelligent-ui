import React from "react";
import { t } from "../i18n";
import {
  fmt,
  pivotGrid,
  sortedPairs,
  scoreOptions,
  type AnalyticsBlock,
  type TableData,
} from "./analyticsData";
import "./analysis-plot.css";

type Controls = {
  values: Record<string, string>;
  set: (name: string, value: string) => void;
};

export function AnalysisControls({ block, values, set }: Controls & { block: AnalyticsBlock }) {
  if (block.type === "pivot")
    return (
      <>
        <label>
          {t("Cálculo")}{" "}
          <select value={values.aggregate ?? "sum"} onChange={(e) => set("aggregate", e.target.value)}>
            <option value="sum">{t("Soma")}</option>
            <option value="mean">{t("Média")}</option>
            <option value="count">{t("Contagem")}</option>
          </select>
        </label>
        <button
          type="button"
          aria-pressed={values.axes === "inverse"}
          onClick={() => set("axes", values.axes === "inverse" ? "normal" : "inverse")}
        >
          {t("Inverter eixos")}
        </button>
      </>
    );
  if (block.type === "dumbbell")
    return (
      <label>
        {t("Ordenar variação")}{" "}
        <select value={values.order ?? "original"} onChange={(e) => set("order", e.target.value)}>
          <option value="original">{t("Ordem original")}</option>
          <option value="gain">{t("Maior aumento")}</option>
          <option value="loss">{t("Maior queda")}</option>
        </select>
      </label>
    );
  return null;
}

export function AnalysisPlot({
  block,
  values,
  set,
  data,
}: Controls & {
  block: AnalyticsBlock<"pivot" | "dumbbell" | "scorecard">;
  data: TableData;
}) {
  if (block.type === "pivot") {
    const { rows } = pivotGrid(block, values);
    const limit = Math.max(...rows.flatMap((r) => r.cells.map((n) => Math.abs(n ?? 0)))) || 1;
    return (
      <div className="ana-table-wrap at-pivot-wrap">
        <table className="at-pivot" aria-label={block.title}>
          <thead>
            <tr>
              {data.columns.map((c, i) => (
                <th scope="col" key={i}>
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.label}>
                <th scope="row">{r.label}</th>
                {r.cells.map((n, j) => (
                  <td
                    key={j}
                    data-column={data.columns[j + 1]}
                    style={{
                      background:
                        n == null
                          ? undefined
                          : "color-mix(in srgb,var(--atlas-series-" +
                            (n < 0 ? 4 : 1) +
                            ") " +
                            (5 + (Math.abs(n) / limit) * 26) +
                            "%,transparent)",
                    }}
                  >
                    {data.rows[i][j + 1]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }
  if (block.type === "dumbbell") {
    const all = block.items.flatMap((p) => [p.before, p.after]);
    const min = Math.min(...all),
      max = Math.max(...all);
    const pos = (n: number) => (max === min ? 50 : (100 * (n - min)) / (max - min));
    return (
      <div className="at-pairs">
        <div className="at-key">
          <span>{block.before_label}</span>
          <span>{block.after_label}</span>
        </div>
        {sortedPairs(block, values).map(({ label, before, after, delta }) => (
          <div key={label}>
            <div className="at-line">
              <b>{label}</b>
              <span>
                {fmt(before)} → {fmt(after, block.unit)}
              </span>
              <strong>
                {delta > 0 ? "+" : ""}
                {fmt(delta)}
              </strong>
            </div>
            <div className="at-track" aria-hidden="true">
              <div
                style={{
                  left: pos(Math.min(before, after)) + "%",
                  width: Math.abs(pos(before) - pos(after)) + "%",
                }}
              />
              <i style={{ left: pos(before) + "%" }} />
              <i style={{ left: pos(after) + "%" }} />
            </div>
          </div>
        ))}
      </div>
    );
  }
  const { options, weights } = scoreOptions(block, values);
  return (
    <div className="at-scores">
      <div className="at-weight">
        <b>{t("Ajuste os pesos de 0 a 10")}</b>
        {block.criteria.map((criterion, i) => (
          <label key={criterion.label}>
            {criterion.label}
            <input
              type="range"
              aria-label={criterion.label}
              min="0"
              max="10"
              step="1"
              value={weights[i]}
              onChange={(e) => set("w" + i, e.target.value)}
            />
            <b>{weights[i]}</b>
          </label>
        ))}
      </div>
      <div aria-live="polite" aria-atomic="true">
        {options[0].score == null
          ? t("Escolha ao menos um peso positivo.")
          : options.map(({ label, score }, i) => (
              <div key={label} className="at-rank">
                <div className="at-line">
                  <b>{label}</b>
                  <strong>{data.rows[i].at(-1)} / 10</strong>
                </div>
                <div>
                  <i
                    style={{
                      width: (score ?? 0) * 10 + "%",
                      background: score === options[0].score ? "var(--green)" : "var(--atlas-series-1)",
                    }}
                  />
                </div>
              </div>
            ))}
      </div>
    </div>
  );
}
