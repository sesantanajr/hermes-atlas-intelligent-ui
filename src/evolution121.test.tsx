// @vitest-environment jsdom
import React, { useState } from "react";
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { useWorkspace, type WorkspaceSnapshot } from "./app/useWorkspace";
import { CanvasPane } from "./app/CanvasPane";
import { Canvas } from "./blocks/Canvas";
import { SafeMarkdown } from "./blocks/SafeMarkdown";
import { blockTable, columnTotals, parseNumber, parseSortableDate } from "./blocks/tabular";
import type { Api } from "./host/client";
import { describeChanges, readHostMessage, summarizeCanvas } from "./host/embed";
import { sayHello } from "./host/hello";
import { setLocale } from "./i18n";
import type { Canvas as CanvasData } from "./types";

afterEach(() => {
  cleanup();
  setLocale("pt-BR");
});

describe("1.2.1 deep evolution — tabular, dates, SafeMarkdown, embed, workspace & blocks", () => {
  it("parseNumber rejects dates, times, phones and labels while columnTotals ignores date columns", () => {
    expect(parseNumber("2026-12-06", "pt-BR")).toBeNull();
    expect(parseNumber("15/03/2026", "pt-BR")).toBeNull();
    expect(parseNumber("14:30", "pt-BR")).toBeNull();
    expect(parseNumber("(11) 98765-4321", "pt-BR")).toBeNull();
    expect(parseNumber("Fase 2", "pt-BR")).toBeNull();
    expect(parseNumber("R$ -50,25", "pt-BR")).toBe(-50.25);
    expect(parseNumber("(R$ 300,00)", "pt-BR")).toBe(-300);

    const rows = [
      ["Entrega A", "15/03/2026", "R$ 100,00"],
      ["Entrega B", "02/12/2026", "R$ 250,00"],
    ];
    const totals = columnTotals(rows, 3, "pt-BR");
    expect(totals[0]).toBeNull();
    expect(totals[1]).toBeNull(); // BR dates are NOT summed!
    expect(totals[2]).toEqual({ kind: "sum", value: 350, prefix: "R$ ", suffix: "" });

    expect(parseSortableDate("15/03/2026")!).toBeLessThan(parseSortableDate("02/12/2026")!);
    expect(parseSortableDate("2026-03-15")!).toBeLessThan(parseSortableDate("2026-12-02")!);
  });

  it("TableView sorts BR dates chronologically, keeps blank cells last, and Escape cancels without blur commit", () => {
    function Harness() {
      const [doc, setDoc] = useState<CanvasData>({
        schema_version: "1.0",
        id: "t1",
        title: "Datas",
        description: "",
        blocks: [
          {
            type: "table",
            id: "tb",
            title: "Entregas",
            columns: ["Item", "Data"],
            rows: [
              ["Dezembro", "02/12/2026"],
              ["Vazio", ""],
              ["Março", "15/03/2026"],
            ],
          },
        ],
      });
      return <Canvas canvas={doc} onChange={setDoc} />;
    }
    const view = render(<Harness />);
    fireEvent.click(screen.getByRole("button", { name: /Data/ }));
    const bodyRows = Array.from(view.container.querySelectorAll("tbody tr")).map((tr) =>
      tr.querySelector("td")?.textContent,
    );
    expect(bodyRows).toEqual(["Março", "Dezembro", "Vazio"]);

    // Double-click to edit, type, then press Escape: must NOT commit the typed text on blur.
    const cell = screen.getByText("Março").closest("td")!;
    fireEvent.doubleClick(cell);
    const input = screen.getByRole("textbox", { name: "Editar Item" });
    fireEvent.change(input, { target: { value: "Modificado" } });
    fireEvent.keyDown(input, { key: "Escape" });
    fireEvent.blur(input);
    expect(screen.queryByText("Modificado")).toBeNull();
    expect(screen.getByText("Março")).toBeTruthy();
  });

  it("SafeMarkdown preserves angle brackets inside inline code spans while stripping raw HTML in prose", () => {
    const view = render(
      <SafeMarkdown>{"Tipo `Array<string>` e `<Button />`, mas sem <script>evil()</script>."}</SafeMarkdown>,
    );
    const codes = Array.from(view.container.querySelectorAll("code")).map((n) => n.textContent);
    expect(codes).toEqual(["Array<string>", "<Button />"]);
    expect(view.container.querySelector("script")).toBeNull();
    expect(view.container.textContent).toContain("mas sem evil().");
  });

  it("describeChanges covers rich interactive blocks and ignores view-only adjustments", () => {
    const base: CanvasData = {
      schema_version: "1.0",
      id: "c-rich",
      title: "Interativo",
      description: "",
      blocks: [
        {
          type: "budget_planner",
          id: "bp",
          title: "Orçamento",
          currency: "BRL",
          limit_cents: 50000,
          items: [{ id: "hotel", label: "Hotel", price_cents: 15000, quantity: 1 }],
        },
        {
          type: "quiz",
          id: "qz",
          title: "Pergunta",
          question: "2+2?",
          options: [
            { id: "a", label: "3" },
            { id: "b", label: "4" },
          ],
          answer_id: "b",
          explanation: "Soma.",
        },
        {
          type: "document",
          id: "doc",
          title: "Texto",
          body: "Original",
        },
        {
          type: "pie",
          id: "pi",
          title: "Pizza",
          items: [
            { label: "A", value: 60 },
            { label: "B", value: 40 },
          ],
        },
      ],
    };

    // View-only change on analytics (`view: "table"`) produces no agent-facing change lines.
    const browsed: CanvasData = { ...base, state: { pi: { values: { view: "table" } } } };
    expect(describeChanges(base, browsed)).toEqual([]);

    const edited: CanvasData = {
      ...base,
      state: {
        bp: { values: { hotel: "3" } },
        qz: { values: { choice: "b", answer: "b" } },
        doc: { values: { draft: "Novo texto revisado" } },
      },
    };
    expect(describeChanges(base, edited)).toEqual([
      "Em “Orçamento”, ajustei o orçamento: Hotel × 3.",
      "Em “Pergunta”, respondi: 4.",
      "Editei o documento “Texto” (19 caracteres).",
    ]);
    expect(summarizeCanvas(edited)).toContain("Novo texto revisado");
  });

  it("useWorkspace persists locale changes to /workspace", async () => {
    vi.useFakeTimers();
    const puts: unknown[] = [];
    const api = (async (_path: string, body?: unknown) => {
      puts.push(body);
      return { ...(body as object), workspace_token: "tok-2" };
    }) as unknown as Api;

    let hook!: ReturnType<typeof useWorkspace>;
    function Probe() {
      hook = useWorkspace(api);
      return <span>{hook.workspace.locale ?? "auto"}</span>;
    }
    render(<Probe />);
    act(() => {
      hook.hydrate("scope-1", {
        chat_id: null,
        canvas: null,
        revision: 0,
        theme: "system",
        locale: "auto",
        workspace_token: "tok-1",
      } as WorkspaceSnapshot);
    });
    act(() => {
      hook.setWorkspace((w) => ({ ...w, locale: "en" }));
    });
    await act(async () => {
      vi.advanceTimersByTime(250);
    });
    vi.useRealTimers();
    expect(puts).toHaveLength(1);
    expect(puts[0]).toMatchObject({ locale: "en", expected_workspace_token: "tok-1" });
  });

  it("sayHello announces once per Api instance so profile switches register the new profile too", async () => {
    const callsA: string[] = [];
    const callsB: string[] = [];
    const apiA = (async (p: string) => {
      callsA.push(p);
      return { locale: "auto" };
    }) as unknown as Api;
    const apiB = (async (p: string) => {
      callsB.push(p);
      return { locale: "auto" };
    }) as unknown as Api;

    sayHello(apiA, "desktop");
    sayHello(apiA, "desktop");
    sayHello(apiB, "desktop");
    await waitFor(() => expect(callsA).toEqual(["/clients/desktop"]));
    await waitFor(() => expect(callsB).toEqual(["/clients/desktop"]));
  });

  it("SeriesView shows live hover readout, bundled WAV audio renders offline, and blockTable expands collection score", () => {
    const view = render(
      <Canvas
        canvas={{
          schema_version: "1.0",
          id: "s-wav",
          title: "Multimídia",
          description: "",
          blocks: [
            {
              type: "series",
              id: "sr",
              title: "Receita",
              unit: "R$",
              kind: "line",
              x_axis: "date",
              labels: ["2026-01-01", "2026-02-01"],
              datasets: [{ id: "d1", label: "Vendas", values: [100, 250] }],
            },
            {
              type: "audio",
              id: "au",
              title: "Sinal sonoro",
              src: "atlas:tone",
              transcript: "Tom 440 Hz",
            },
          ],
        }}
      />,
    );
    const svg = view.container.querySelector(".series-plot svg")!;
    fireEvent.pointerMove(svg, { clientX: 400 });
    expect(view.container.querySelector(".series-readout")?.textContent).toContain("Vendas");
    fireEvent.pointerLeave(svg);
    expect(view.container.querySelector(".series-readout")).toBeNull();

    const audio = view.container.querySelector("audio")!;
    expect(audio.getAttribute("src")?.startsWith("data:audio/wav;base64,")).toBe(true);

    setLocale("en");
    const colTable = blockTable({
      type: "collection",
      id: "col",
      title: "Items",
      items: [{ id: "1", title: "A", score: 92 }],
    });
    expect(colTable?.columns[2]).toBe("Score");
  });

  it("CanvasPane offers Enviar alterações ao chat when edited and readHostMessage supports hideTitle", () => {
    expect(
      readHostMessage({ source: "atlas-host", version: 1, type: "hello", theme: "dark", hideTitle: true }),
    ).toMatchObject({ type: "hello", hideTitle: true });

    const base: CanvasData = {
      schema_version: "1.0",
      id: "cp-1",
      title: "Operação Cloud",
      description: "",
      blocks: [
        {
          type: "checklist",
          id: "ck",
          title: "Validação",
          items: ["Configurar SPF e DMARC"],
        },
      ],
    };
    const edited: CanvasData = { ...base, state: { ck: { checked: [0] } } };
    const sent: string[] = [];
    render(
      <CanvasPane
        api={vi.fn()}
        canvas={edited}
        baseCanvas={base}
        revision={1}
        versions={[]}
        saving={false}
        compact={false}
        expanded={false}
        setExpanded={() => {}}
        canUndo={true}
        canRedo={false}
        undo={() => {}}
        redo={() => {}}
        change={() => {}}
        action={(t) => sent.push(t)}
        save={() => {}}
        close={() => {}}
        remove={() => {}}
        exportAs={() => {}}
        openVersion={() => {}}
        copy={() => {}}
        htmlExport={true}
      />,
    );
    fireEvent.click(screen.getByText("Enviar alterações ao chat"));
    expect(sent).toHaveLength(1);
    expect(sent[0]).toContain("Configurar SPF e DMARC");
  });
});
