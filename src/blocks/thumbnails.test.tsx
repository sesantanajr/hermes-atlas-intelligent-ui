// @vitest-environment jsdom
import React from "react";
import { afterEach, expect, it } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { Canvas } from "./Canvas";
import { ILLUSTRATION_THEMES, ThumbnailArt, inferThumbnailTheme } from "./thumbnails";
import type { Canvas as CanvasData } from "../types";

afterEach(cleanup);

it("renders all 16 vector thumbnail themes and infers semantic PT-BR and EN themes", () => {
  for (const theme of ILLUSTRATION_THEMES) {
    const { container, unmount } = render(
      <ThumbnailArt theme={theme} title={`Tema ${theme}`} />,
    );
    const svg = container.querySelector("svg.atlas-thumb-svg");
    expect(svg).not.toBeNull();
    expect(svg?.getAttribute("data-theme")).toBe(theme);
    unmount();
  }

  expect(
    inferThumbnailTheme({
      title: "Hereditário",
      description: "Terror psicológico e suspense sombrio",
    }),
  ).toBe("horror");
  expect(
    inferThumbnailTheme({
      title: "Microsoft 365 & Azure",
      description: "Infraestrutura cloud e servidores",
    }),
  ).toBe("cloud");
  expect(
    inferThumbnailTheme({
      title: "Intune & Defender",
      description: "Segurança Zero Trust e compliance",
    }),
  ).toBe("security");
  expect(
    inferThumbnailTheme({
      title: "FinOps Q4",
      description: "Orçamento, custos e investimento",
    }),
  ).toBe("finance");
  expect(
    inferThumbnailTheme({
      title: "Duna Parte Dois",
      description: "Ficção científica espacial",
    }),
  ).toBe("scifi");
});

it("renders automatic vector posters on collection, entity, and product blocks and supports 1-click bulk HTTPS thumbnails without leaking permission", () => {
  const make = (secondUrl: string): CanvasData => ({
    schema_version: "1.0",
    id: "thumb-suite",
    title: "Curadoria Visual",
    description: "",
    blocks: [
      {
        type: "collection",
        id: "movies",
        title: "Filmes",
        items: [
          {
            id: "m1",
            title: "Oppenheimer",
            description: "Cinema histórico",
            illustration: "cinema",
            image_url: "https://example.org/oppenheimer.jpg",
          },
          {
            id: "m2",
            title: "Nosferatu",
            description: "Terror gótico",
            image_url: secondUrl,
          },
        ],
      },
      {
        type: "entity",
        id: "director",
        title: "Direção",
        name: "Christopher Nolan",
        category: "Cinema",
        summary: "Diretor e roteirista.",
      },
      {
        type: "product",
        id: "box",
        title: "Edição 4K",
        description: "Blu-ray de colecionador",
        currency: "BRL",
        variants: [{ id: "v1", label: "Steelbook", price_cents: 14900 }],
      },
    ],
  });

  const { container, rerender } = render(
    <Canvas canvas={make("https://example.org/nosferatu.jpg")} />,
  );

  // Before clicking, zero external <img> requests are fired, while rich SVG thumbnails render everywhere.
  expect(container.querySelectorAll("img").length).toBe(0);
  expect(container.querySelectorAll("svg.atlas-thumb-svg").length).toBe(4);
  expect(container.querySelector(".ae-entity-thumb svg.atlas-thumb-svg")).not.toBeNull();
  expect(container.querySelector(".atlas-product-thumb svg.atlas-thumb-svg")).not.toBeNull();

  // 1-click bulk load approves only the current two HTTPS URLs.
  fireEvent.click(
    screen.getByRole("button", { name: "Carregar miniaturas (2)" }),
  );
  expect(container.querySelectorAll("img").length).toBe(2);

  // Replacing the second item's URL must require explicit consent for the new URL.
  rerender(<Canvas canvas={make("https://untrusted.example/new-poster.jpg")} />);
  expect(container.querySelectorAll("img").length).toBe(1);
  expect(
    screen.getByRole("button", { name: "Carregar miniaturas (1)" }),
  ).toBeTruthy();
});
