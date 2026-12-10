// @vitest-environment jsdom
import React, { useState } from "react";
import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { Canvas } from "./Canvas";
import { examples } from "./examples";
import type { Canvas as CanvasData } from "../types";

afterEach(cleanup);

it("compares stable item ids after sorting and prepares a draft containing only the selection", () => {
  const onAction = vi.fn();
  function Harness() {
    const [canvas, setCanvas] = useState(
      examples.find((item) => item.id === "demo-screening")!,
    );
    return <Canvas canvas={canvas} onChange={setCanvas} onAction={onAction} />;
  }
  render(<Harness />);
  fireEvent.click(screen.getByLabelText("Selecionar Maré de Papel"));
  fireEvent.change(screen.getByRole("combobox", { name: "Ordenar" }), {
    target: { value: "score" },
  });
  expect(
    within(screen.getAllByRole("article")[0]).getByRole("heading").textContent,
  ).toBe("Última Órbita");
  expect(
    (screen.getByLabelText("Selecionar Maré de Papel") as HTMLInputElement)
      .checked,
  ).toBe(true);
  fireEvent.click(screen.getByLabelText("Selecionar Última Órbita"));
  fireEvent.click(
    screen.getByRole("button", { name: "Comparar selecionados" }),
  );
  const table = screen.getByRole("table", {
    name: "Comparação dos itens selecionados",
  });
  expect(
    within(table)
      .getAllByRole("columnheader")
      .map((cell) => cell.textContent),
  ).toEqual(["Critério", "Maré de Papel", "Última Órbita"]);
  expect(within(table).getByRole("cell", { name: "114 min" })).toBeTruthy();
  expect(onAction).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "Usar seleção no chat" }));
  expect(onAction.mock.calls[0][0]).toContain("Maré de Papel [mare]");
  expect(onAction.mock.calls[0][0]).not.toContain("Mapa da Chuva");
});

it("does not request images on load or carry permission to another image after updating the canvas", () => {
  const make = (url: string): CanvasData => ({
    schema_version: "1.0",
    id: "sample",
    title: "Coleção",
    description: "",
    blocks: [
      {
        type: "collection",
        id: "set",
        title: "Opções",
        items: [{ id: "one", title: "Item", image_url: url }],
      },
    ],
  });
  const { container, rerender } = render(
    <Canvas canvas={make("https://example.org/poster.jpg")} />,
  );
  expect(container.querySelector("img")).toBeNull();
  fireEvent.click(
    screen.getByRole("button", {
      name: "Carregar imagem de Item em example.org",
    }),
  );
  expect(container.querySelector("img")?.getAttribute("referrerpolicy")).toBe(
    "no-referrer",
  );
  rerender(<Canvas canvas={make("https://example.net/other.jpg")} />);
  expect(container.querySelector("img")).toBeNull();
});

it("renders ChatGPT-grade multi-block curation whole without inner table scroll, strips duplicate ranks, formats emphasis, and shows highlight, badge & source pill", () => {
  const rows = Array.from({ length: 15 }, (_, idx) => [
    `${idx + 1}º`,
    `Filme ${idx + 1}`,
    "Ficção científica",
    "Prime Video",
  ]);
  const curation: CanvasData = {
    schema_version: "1.0",
    id: "filmes-2026",
    title: "Melhores lançados em 2026",
    description: "Ranking consolidado e vitrine editorial.",
    blocks: [
      {
        type: "table",
        id: "rank-15",
        title: "Top 15 de 2026",
        columns: ["#", "Filme", "Gênero", "Onde encontrar"],
        rows,
      },
      {
        type: "collection",
        id: "recomendados",
        title: "Os cinco que mais recomendo",
        items: [
          {
            id: "odisseia",
            title: "1. A Odisseia",
            badge: "Cinemas / VOD",
            description: "Épico de Christopher Nolan sobre o retorno de *Odisseu* após a guerra.",
            highlight: "**Destaque:** nove indicações ao Globo de Ouro 2027.",
            metadata: { Gênero: "Épico / Aventura", "Título original": "The Odyssey" },
            score: 94,
          },
          {
            id: "hail-mary",
            title: "2º Devoradores de Estrelas",
            badge: "Prime Video",
            description: "Excelente para quem gosta de *Interestelar* e *Perdido em Marte*.",
            highlight: "Ficção científica emocionante e bem-humorada.",
            metadata: { Gênero: "Ficção científica" },
            score: 95,
          },
        ],
      },
    ],
    sources: [
      { title: "BFI Sight and Sound", url: "https://www.bfi.org.uk/2026-films" },
      { title: "Rotten Tomatoes", url: "https://editorial.rottentomatoes.com/guide/best-2026/" },
      { title: "IMDb", url: "https://www.imdb.com/chart/moviemeter/" },
    ],
  };

  const { container } = render(<Canvas canvas={curation} />);

  // 15-row ranking table renders 100% whole (no `.tall` inner scroll container).
  const tableScroll = container.querySelector(".table-scroll");
  expect(tableScroll).not.toBeNull();
  expect(tableScroll?.classList.contains("tall")).toBe(false);

  // Duplicate rank prefixes ("1. ", "2º ") are stripped cleanly when list rank is shown.
  const headings = [...container.querySelectorAll(".collection-card h4")].map((h) => h.textContent);
  expect(headings).toEqual(["A Odisseia", "Devoradores de Estrelas"]);

  // Badges, italic/bold emphasis, and highlights render cleanly.
  const badges = [...container.querySelectorAll(".collection-badge")].map((b) => b.textContent);
  expect(badges).toEqual(["Cinemas / VOD", "Prime Video"]);
  const highlights = [...container.querySelectorAll(".collection-highlight")];
  expect(highlights).toHaveLength(2);
  expect(highlights[0]?.querySelector("strong")?.textContent).toBe("Destaque:");
  expect(container.querySelectorAll(".collection-desc em").length).toBeGreaterThanOrEqual(2);

  // Compact domain source pill renders ("bfi.org.uk +2").
  expect(container.querySelector(".canvas-sources-pill")?.textContent).toBe("bfi.org.uk +2");
});
