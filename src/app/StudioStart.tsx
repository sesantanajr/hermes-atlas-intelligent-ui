import React, { useId, useState } from "react";
import { ArrowUpRight, Layers } from "lucide-react";
import { t } from "../i18n";
import type { Canvas } from "../types";

const series = [18, 24, 22, 32, 29, 40, 37, 48];
const goal = [20, 22, 24, 28, 30, 34, 38, 42];
const labels = series.map((_, i) => "S" + (i + 1));

export function studioSample(): Canvas {
  return {
    id: "demo-studio",
    schema_version: "1.0",
    title: t("Produção do estúdio"),
    description: t(
      "Exemplo com oito semanas de entregas. Ajuste as prioridades e registre os próximos passos.",
    ),
    blocks: [
      {
        id: "actual",
        type: "metric",
        title: t("Entregas na semana"),
        value: String(series.at(-1)),
        detail: t("6 acima da meta"),
      },
      {
        id: "cycle",
        type: "metric",
        title: t("Tempo por entrega"),
        value: "16 h",
        detail: t("4 h a menos que no ciclo anterior"),
      },
      {
        id: "trend",
        type: "series",
        kind: "area",
        title: t("Ritmo semanal"),
        labels,
        datasets: [
          { id: "delivered", label: t("Entregas"), values: series },
          { id: "target", label: t("Meta semanal"), values: goal },
        ],
      },
      {
        id: "flow",
        type: "dumbbell",
        title: t("Tempo por etapa"),
        unit: "h",
        before_label: t("Ciclo anterior"),
        after_label: t("Ciclo atual"),
        items: [
          { label: t("Pesquisa"), before: 6, after: 4 },
          { label: "Design", before: 9, after: 6 },
          { label: t("Revisão"), before: 5, after: 6 },
        ],
      },
      {
        id: "work",
        type: "pivot",
        title: t("Horas por equipe"),
        unit: "h",
        entries: [t("Pesquisa"), "Design", t("Revisão")].flatMap((row, i) =>
          labels.slice(4).map((column, j) => ({
            row,
            column,
            value: [
              [36, 40, 38, 50],
              [52, 58, 56, 64],
              [18, 26, 24, 38],
            ][i][j],
          })),
        ),
      },
      {
        id: "choice",
        type: "scorecard",
        title: t("Prioridade para o próximo ciclo"),
        criteria: [
          { label: t("Impacto"), weight: 8 },
          { label: t("Facilidade"), weight: 5 },
          { label: t("Alcance"), weight: 4 },
        ],
        options: [
          { label: t("Automatizar a revisão"), scores: [9, 5, 8] },
          { label: t("Criar modelos"), scores: [7, 9, 6] },
          { label: t("Ampliar a equipe"), scores: [8, 3, 9] },
        ],
      },
      {
        id: "next",
        type: "checklist",
        title: t("Próximos passos"),
        items: [
          t("Conferir o tempo de revisão"),
          t("Alinhar os pesos com a equipe"),
          t("Definir um responsável pela iniciativa"),
        ],
      },
    ],
  };
}

export function StudioStart({
  open,
  browse,
  disabled,
}: {
  open: (sample: Canvas) => void;
  browse: () => void;
  disabled: boolean;
}) {
  const [week, setWeek] = useState(7);
  const fill = useId().replace(/:/g, "");
  const x = (i: number) => 10 + i * 40,
    y = (v: number) => 124 - v * 2.25;
  const line = (values: number[]) => values.map((v, i) => (i ? "L" : "M") + x(i) + " " + y(v)).join(" ");
  return (
    <section className="at-start" aria-label={t("Exemplo interativo")}>
      <div>
        <span className="at-kicker">
          <Layers size={15} />
          {t("Modelo interativo")}
        </span>
        <h2>{t("Produção do estúdio")}</h2>
        <p>{t("Explore o ritmo de entregas, compare etapas e ajuste prioridades com dados de exemplo.")}</p>
        <div className="at-start-actions">
          <button className="btn primary" disabled={disabled} onClick={() => open(studioSample())}>
            {t("Abrir modelo")} <ArrowUpRight size={16} />
          </button>
          <button className="btn" disabled={disabled} onClick={browse}>
            {t("Combinar blocos")}
          </button>
        </div>
      </div>
      <div className="at-chart">
        <div aria-live="polite">
          <strong>{series[week]}</strong> {t("entregas")}{" "}
          <span>
            {t("Meta semanal")} · {goal[week]}
          </span>
        </div>
        <svg viewBox="0 0 300 134" aria-hidden="true">
          <defs>
            <linearGradient id={fill} x1="0" x2="0" y1="0" y2="1">
              <stop stopColor="currentColor" stopOpacity=".3" />
              <stop offset="1" stopColor="currentColor" stopOpacity=".01" />
            </linearGradient>
          </defs>
          {[20, 60, 100].map((v) => (
            <path key={v} d={"M10 " + v + "h280"} stroke="currentColor" opacity=".15" />
          ))}
          <path d={line(series) + " L290 124 H10Z"} fill={"url(#" + fill + ")"} />
          <path
            d={line(goal)}
            fill="none"
            stroke="var(--atlas-series-1)"
            strokeDasharray="4 4"
            strokeWidth="2"
          />
          <path
            d={line(series)}
            stroke="currentColor"
            fill="none"
            strokeWidth="3"
            strokeLinejoin="round"
            strokeLinecap="round"
          />
          <path d={"M" + x(week) + " " + y(series[week]) + "V124"} stroke="currentColor" opacity=".6" />
          {series.map((v, i) => (
            <circle
              key={i}
              cx={x(i)}
              cy={y(v)}
              r={i === week ? 5 : 2.5}
              fill="var(--surface)"
              strokeWidth="2.5"
              stroke="currentColor"
            />
          ))}
        </svg>
        <div className="at-weeks">
          {labels.map((label, i) => (
            <button
              key={label}
              aria-label={t("Semana {i}", { i: i + 1 })}
              aria-pressed={i === week}
              onClick={() => setWeek(i)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
