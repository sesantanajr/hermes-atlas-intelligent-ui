// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render } from "@testing-library/react";
import { duplicateBlock, removeBlock } from "../app/CanvasStudio";
import { studioSample } from "../app/StudioStart";
import { BlockCatalog } from "./BlockCatalog";
import { dataFor, pivotGrid, scoreOptions, sortedPairs, type AnalyticsBlock } from "./analyticsData";
import { blockTable } from "./tabular";
import type { Block } from "../types";

afterEach(cleanup);

describe("Studio", () => {
  it("clones a block with its interactions and removes only its own state", () => {
    const sample = studioSample();
    const source = sample.blocks.find((b) => b.id === "next")!;
    const canvas = { ...sample, state: { next: { checked: [1] } } };
    const copy = duplicateBlock(canvas, source, "second");
    expect(copy.blocks.at(-1)?.id).toBe("second");
    copy.state!.second.checked!.push(2);
    expect(canvas.state.next.checked).toEqual([1]);
    expect(removeBlock(copy, copy.blocks.at(-1)!)).toEqual(canvas);
    const last = { ...canvas, blocks: [source] };
    expect(removeBlock(last, source)).toBe(last);
    const full = { ...canvas, blocks: Array(32).fill(source) };
    expect(duplicateBlock(full, source, "overflow")).toBe(full);
  });

  it("keeps selection order across searches and enforces the remaining slots", () => {
    const onCombine = vi.fn();
    const { getByRole, container } = render(
      <BlockCatalog disabled={false} onAdd={vi.fn()} onCombine={onCombine} remaining={2} />,
    );
    const filter = (value: string) => {
      fireEvent.change(getByRole("searchbox"), { target: { value } });
      return container.querySelector<HTMLButtonElement>(".at-select")!;
    };
    expect(container.querySelectorAll(".at-select")).toHaveLength(80);
    fireEvent.click(filter("scorecard"));
    fireEvent.click(filter("pivot"));
    expect(filter("dumbbell").disabled).toBe(true);
    fireEvent.click(container.querySelector(".at-batch .primary")!);
    expect(onCombine.mock.calls[0][0].map((b: Block) => b.type)).toEqual(["scorecard", "pivot"]);
    expect(container.querySelector(".at-batch")).toBeNull();
  });
});

describe("Analytics and tabular exports", () => {
  const pivot: AnalyticsBlock<"pivot"> = {
    id: "time",
    type: "pivot",
    title: "Time",
    unit: "h",
    entries: [
      { row: "A", column: "X", value: -1 },
      { row: "A", column: "X", value: 5 },
      { row: "B", column: "Y", value: 0 },
    ],
  };
  it("differentiates empty cells from zero and handles duplicate coordinates", () => {
    const { rows } = pivotGrid(pivot, {});
    expect(rows.map((r) => r.cells)).toEqual([
      [4, null],
      [null, 0],
    ]);
    const values = { aggregate: "mean", axes: "inverse" };
    expect(pivotGrid(pivot, values).rows[0]).toEqual({ label: "X", cells: [2, null] });
    expect(blockTable(pivot, { values })).toEqual(dataFor(pivot, undefined, values));
    expect(dataFor(pivot, undefined, { aggregate: "count" }).rows[0]).toEqual(["A", "2", "—"]);
  });

  it("uses signed change, preserving order in the underlying dataset", () => {
    const pair: AnalyticsBlock<"dumbbell"> = {
      id: "pair",
      type: "dumbbell",
      title: "Before and after",
      before_label: "Jan",
      after_label: "Feb",
      items: [
        { label: "A", before: 9, after: 1 },
        { label: "B", before: 7, after: 9 },
      ],
    };
    expect(sortedPairs(pair, { order: "gain" }).map((p) => p.delta)).toEqual([2, -8]);
    expect(sortedPairs(pair, { order: "loss" })[0].label).toBe("A");
    expect(blockTable(pair, { values: { order: "gain" } })?.rows[0][0]).toBe("B");
    expect(pair.items[0].label).toBe("A");
  });

  it("recomputes weighted rankings and never fabricates a score for zero weights", () => {
    const decision: AnalyticsBlock<"scorecard"> = {
      id: "decision",
      type: "scorecard",
      title: "Options",
      criteria: [{ label: "Time" }, { label: "Cost" }],
      options: [
        { label: "A", scores: [2, 8] },
        { label: "B", scores: [9, 1] },
      ],
    };
    const values = { w0: "0", w1: "10" };
    expect(scoreOptions(decision, values).options[0].score).toBe(8);
    expect(scoreOptions(decision, { w0: "1", w1: "0" }).options[0].label).toBe("B");
    expect(scoreOptions(decision, { w0: "0", w1: "0" }).options.every((o) => o.score === null)).toBe(true);
    expect(blockTable(decision, { values })).toEqual(dataFor(decision, undefined, values));
  });
});
