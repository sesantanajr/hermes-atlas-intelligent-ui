import { intlLocale, t } from "../i18n";

type Base = { id: string; title: string };
type Quantity = { unit?: string };
export type Amount = { label: string; value: number };
export type Reading = { label: string; value: number | null };
export type Coordinate = { label: string; x: number; y: number };
export type SizedCoordinate = Coordinate & { size: number };
export type RadarAxis = Amount & { max: number };
export type DashboardPeriod = {
  id: string;
  label: string;
  metrics: (Reading & Quantity)[];
  breakdown: Amount[];
};
type ItemPlot = Quantity & { items: Amount[] };
type PointPlot = { x_label: string; y_label: string };
type Shapes = {
  pie: ItemPlot;
  donut: ItemPlot;
  treemap: ItemPlot;
  funnel: ItemPlot;
  ranking: ItemPlot;
  waterfall: ItemPlot & { start?: number };
  scatter: PointPlot & { points: Coordinate[] };
  bubble: PointPlot & { points: SizedCoordinate[] };
  radar: { axes: RadarAxis[] };
  heatmap: Quantity & {
    rows: string[];
    columns: string[];
    values: (number | null)[][];
  };
  pivot: Quantity & { entries: { row: string; column: string; value: number }[] };
  dumbbell: Quantity & { before_label: string; after_label: string; items: { label: string; before: number; after: number }[] };
  scorecard: { criteria: { label: string; weight?: number }[]; options: { label: string; scores: number[] }[] };
  histogram: Quantity & { samples: (number | null)[]; bins?: number };
  gauge: Quantity & { min?: number; max?: number; value: number };
  progress: Quantity & { completed: number; total: number };
  sparkline: Quantity & { points: Reading[] };
  dashboard: Quantity & { periods: DashboardPeriod[]; breakdown_label: string };
};
export type AnalyticsKind = keyof Shapes;
export type AnalyticsBlock<K extends AnalyticsKind = AnalyticsKind> = {
  [T in K]: Base & { type: T } & Shapes[T];
}[K];

// The formatters follow the interface language: built on first use and
// rebuilt after a switch.
let formats:
  | { locale: string; exact: Intl.NumberFormat; percentage: Intl.NumberFormat }
  | undefined;
function numberFormats() {
  const locale = intlLocale();
  if (formats?.locale !== locale)
    formats = {
      locale,
      exact: new Intl.NumberFormat(locale, { maximumSignificantDigits: 15 }),
      percentage: new Intl.NumberFormat(locale, {
        style: "percent",
        maximumFractionDigits: 1,
      }),
    };
  return formats;
}
export const percent = (fraction: number) =>
  numberFormats().percentage.format(fraction);
export const fmt = (value: number | null, unit = "") =>
  value === null
    ? t("Sem dado")
    : [numberFormats().exact.format(value), unit].filter(Boolean).join(" ");
export const totalOf = (items: Amount[]) =>
  items.reduce((sum, item) => sum + item.value, 0);
export const ranked = (items: Amount[]) =>
  [...items].sort((a, b) => b.value - a.value);
export function histogram(samples: (number | null)[], count: number) {
  const values = samples.filter((n): n is number => n !== null);
  if (!values.length) return [];
  const min = Math.min(...values),
    max = Math.max(...values);
  if (min === max)
    return [{ low: min, high: max, count: values.length, inclusive: true }];
  const edge = (i: number) =>
    i === count ? max : min + (i / count) * (max - min);
  const bins = Array.from({ length: count }, (_, i) => ({
    low: edge(i),
    high: edge(i + 1),
    count: 0,
    inclusive: i === count - 1,
  }));
  // Search the actual floating-point boundaries so table labels and membership agree.
  for (const n of values) {
    const bucket = bins.find((bin) => n < bin.high || bin.inclusive)!;
    bucket.count++;
  }
  return bins;
}
export function bucketLabel(bin: ReturnType<typeof histogram>[number]) {
  if (bin.low === bin.high) return fmt(bin.low);
  return (
    "[" + fmt(bin.low) + " … " + fmt(bin.high) + (bin.inclusive ? "]" : ")")
  );
}
export function waterfall(start: number, items: Amount[]) {
  let running = start;
  const steps = items.map(({ label, value }) => {
    const previous = running;
    running += value;
    return { label, from: previous, to: running, value, change: true };
  });
  return [
    { label: t("Inicial"), from: 0, to: start, value: start, change: false },
    ...steps,
    {
      label: t("Final"),
      from: 0,
      to: running,
      value: running,
      change: false,
    },
  ];
}
export type Tile = Amount & { x: number; y: number; w: number; h: number };
export function treemap(items: Amount[], width = 480, height = 200): Tile[] {
  const portions = ranked(items.filter((p) => p.value > 0));
  const split = (
    group: Amount[],
    x: number,
    y: number,
    w: number,
    h: number,
  ): Tile[] => {
    if (!group.length) return [];
    if (group.length === 1) return [{ ...group[0], x, y, w, h }];
    const sum = totalOf(group);
    let amount = group[0].value,
      cut = 1;
    while (
      cut < group.length - 1 &&
      Math.abs(amount + group[cut].value - sum / 2) < Math.abs(amount - sum / 2)
    ) {
      amount += group[cut++].value;
    }
    const fraction = amount / sum;
    const first = group.slice(0, cut),
      second = group.slice(cut);
    if (w >= h)
      return [
        ...split(first, x, y, w * fraction, h),
        ...split(second, x + w * fraction, y, w * (1 - fraction), h),
      ];
    return [
      ...split(first, x, y, w, h * fraction),
      ...split(second, x, y + h * fraction, w, h * (1 - fraction)),
    ];
  };
  return split(portions, 0, 0, width, height);
}

export type TableData = { columns: string[]; rows: string[][] };
type Values = Record<string, string>;
export function pivotGrid(block: AnalyticsBlock<"pivot">, values: Values) {
  const transpose = values.axes === "inverse";
  const byRow = new Map<string, Map<string, { count: number; sum: number }>>();
  const columns = new Set<string>();
  for (const entry of block.entries) {
    const row = transpose ? entry.column : entry.row;
    const col = transpose ? entry.row : entry.column;
    columns.add(col);
    if (!byRow.has(row)) byRow.set(row, new Map());
    const group = byRow.get(row)!;
    const cell = group.get(col) ?? { count: 0, sum: 0 };
    cell.sum += entry.value;
    cell.count++;
    group.set(col, cell);
  }
  const mode = values.aggregate ?? "sum";
  const rows = [...byRow].map(([label, group]) => ({
    label,
    cells: [...columns].map((c) => {
      const cell = group.get(c);
      if (!cell) return null;
      return mode === "mean" ? cell.sum / cell.count : mode === "count" ? cell.count : cell.sum;
    }),
  }));
  return { columns: [...columns], rows, mode };
}
export function sortedPairs(block: AnalyticsBlock<"dumbbell">, values: Values) {
  const pairs = block.items.map((p) => ({ ...p, delta: p.after - p.before }));
  if (values.order === "gain" || values.order === "loss")
    pairs.sort((a, b) => (values.order === "gain" ? b.delta - a.delta : a.delta - b.delta));
  return pairs;
}
export function scoreOptions(block: AnalyticsBlock<"scorecard">, values: Values) {
  const weights = block.criteria.map((c, i) => Number(values["w" + i] ?? c.weight ?? 5));
  const total = weights.reduce((a, b) => a + b, 0);
  const options = block.options.map((o) => ({
    ...o,
    score: total ? o.scores.reduce((sum, n, i) => sum + n * weights[i], 0) / total : null,
  }));
  return { weights, options: options.sort((a, b) => (b.score ?? 0) - (a.score ?? 0)) };
}
export function dataFor(block: AnalyticsBlock, periodId?: string, values: Values = {}): TableData {
  const unit = "unit" in block ? block.unit : "";
  const val = (n: number | null) => fmt(n, unit);
  switch (block.type) {
    case "donut":
    case "pie":
    case "treemap": {
      const total = totalOf(block.items);
      return {
        columns: [t("Categoria"), t("Valor"), t("Participação")],
        rows: block.items.map((p) => [
          p.label,
          val(p.value),
          total > 0 ? percent(p.value / total) : "—",
        ]),
      };
    }
    case "ranking": {
      const sorted = ranked(block.items);
      return {
        columns: [t("Posição"), t("Item"), t("Valor")],
        rows: sorted.map((p) => [
          String(sorted.findIndex((q) => q.value === p.value) + 1),
          p.label,
          val(p.value),
        ]),
      };
    }
    case "funnel":
      return {
        columns: [t("Etapa"), t("Volume"), t("Conversão da etapa anterior")],
        rows: block.items.map((p, i) => [
          p.label,
          val(p.value),
          i && block.items[i - 1].value
            ? percent(p.value / block.items[i - 1].value)
            : "—",
        ]),
      };
    case "waterfall":
      return {
        columns: [t("Etapa"), t("Variação"), t("Saldo")],
        rows: waterfall(block.start ?? 0, block.items).map((p) => [
          p.label,
          p.change ? val(p.value) : "—",
          val(p.to),
        ]),
      };
    case "scatter":
      return {
        columns: [t("Ponto"), block.x_label, block.y_label],
        rows: block.points.map((p) => [p.label, fmt(p.x), fmt(p.y)]),
      };
    case "bubble":
      return {
        columns: [t("Ponto"), block.x_label, block.y_label, t("Tamanho")],
        rows: block.points.map((p) => [
          p.label,
          fmt(p.x),
          fmt(p.y),
          fmt(p.size),
        ]),
      };
    case "radar":
      return {
        columns: [t("Eixo"), t("Valor"), t("Máximo"), t("Atingimento")],
        rows: block.axes.map((a) => [
          a.label,
          fmt(a.value),
          fmt(a.max),
          percent(a.value / a.max),
        ]),
      };
    case "heatmap":
      return {
        columns: [t("Linha"), ...block.columns],
        rows: block.rows.map((row, i) => [row, ...block.values[i].map(val)]),
      };
    case "pivot": {
      const { columns, rows, mode } = pivotGrid(block, values);
      return {
        columns: [mode === "mean" ? t("Média") : mode === "count" ? t("Contagem") : t("Soma"), ...columns],
        rows: rows.map((r) => [r.label, ...r.cells.map((c) => c === null ? "—" : mode === "count" ? fmt(c) : val(c))]),
      };
    }
    case "dumbbell":
      return {
        columns: [t("Categoria"), block.before_label, block.after_label, t("Variação")],
        rows: sortedPairs(block, values).map((p) => [p.label, val(p.before), val(p.after), val(p.delta)]),
      };
    case "scorecard": {
      const { weights, options } = scoreOptions(block, values);
      return {
        columns: [t("Opção"), ...block.criteria.map((c, i) => c.label + " ×" + weights[i]), t("Nota ponderada")],
        rows: options.map((o) => [o.label, ...o.scores.map((s) => fmt(s)), o.score === null ? "—" : fmt(+o.score.toFixed(2))]),
      };
    }
    case "histogram":
      return {
        columns: [
          unit ? t("Faixa ({unit})", { unit }) : t("Faixa"),
          t("Observações"),
        ],
        rows: [
          ...histogram(block.samples, block.bins ?? 8).map((b) => [
            bucketLabel(b),
            String(b.count),
          ]),
          [
            t("Sem dado"),
            String(block.samples.filter((n) => n === null).length),
          ],
        ],
      };
    case "gauge":
      return {
        columns: [t("Medida"), t("Valor")],
        rows: [
          [t("Mínimo"), val(block.min ?? 0)],
          [t("Atual"), val(block.value)],
          [t("Máximo"), val(block.max ?? 100)],
        ],
      };
    case "progress":
      return {
        columns: [t("Medida"), t("Valor")],
        rows: [
          [t("Concluído"), val(block.completed)],
          [t("Restante"), val(block.total - block.completed)],
          [t("Meta"), val(block.total)],
        ],
      };
    case "sparkline":
      return {
        columns: [t("Período"), t("Valor")],
        rows: block.points.map((p) => [p.label, val(p.value)]),
      };
    case "dashboard": {
      const period =
        block.periods.find((p) => p.id === periodId) ?? block.periods[0];
      return {
        columns: [t("Grupo"), t("Indicador"), t("Valor")],
        rows: [
          ...period.metrics.map((m) => [
            t("Indicadores"),
            m.label,
            fmt(m.value, m.unit),
          ]),
          ...period.breakdown.map((m) => [
            block.breakdown_label,
            m.label,
            val(m.value),
          ]),
        ],
      };
    }
  }
}
