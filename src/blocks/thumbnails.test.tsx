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

it("auto-renders trusted Wikimedia/TMDB posters immediately in vertical stacked editorial list layout and toggles to grid", () => {
  const canvas: CanvasData = {
    schema_version: "1.0",
    id: "editorial-movies",
    title: "Melhores filmes de 2026",
    description: "",
    blocks: [
      {
        type: "collection",
        id: "top",
        title: "Seleção",
        items: [
          {
            id: "odyssey",
            title: "A Odisseia",
            description: "Jornada épica dirigida por Christopher Nolan.",
            image_url: "https://upload.wikimedia.org/wikipedia/pt/6/6d/A_Odisseia.webp",
            metadata: {
              Gênero: "Fantasia, aventura e épico histórico",
              "Onde assistir": "Apple TV e Prime Video",
            },
          },
          {
            id: "hail-mary",
            title: "Devoradores de Estrelas",
            description: "Missão espacial para salvar a humanidade.",
            image_url: "https://image.tmdb.org/t/p/w500/hail-mary.jpg",
            metadata: {
              Gênero: "Ficção científica e aventura",
              "Onde assistir": "Cinemas",
            },
          },
        ],
      },
      {
        type: "entity",
        id: "nolan",
        title: "Diretor",
        name: "Christopher Nolan",
        category: "Cineasta",
        summary: "Diretor britânico.",
        image_url: "https://thumb.wikimedia.org/wikipedia/commons/9/95/Nolan.jpg",
      },
    ],
  };

  const { container } = render(<Canvas canvas={canvas} />);

  // Zero clicks required: all 3 trusted-CDN posters/photos render immediately with no-referrer.
  const imgs = container.querySelectorAll("img");
  expect(imgs.length).toBe(3);
  expect(imgs[0]?.getAttribute("referrerpolicy")).toBe("no-referrer");
  expect(screen.queryByText(/Carregar miniaturas/)).toBeNull();

  // Default layout is clean vertical stacked list ("list") with lifted subtitle and inline metadata.
  expect(
    container.querySelector('.collection-cards[data-layout="list"]'),
  ).not.toBeNull();
  expect(
    container.querySelector(".collection-subtitle")?.textContent,
  ).toBe("Fantasia, aventura e épico histórico");
  expect(
    container.querySelector(".collection-fact dt")?.textContent,
  ).toBe("Onde assistir:");

  // Idle list mode hides the bottom selection footer until an item is checked.
  expect(screen.queryByText("Selecione até 4 itens")).toBeNull();

  // User can switch to horizontal grid and back to list.
  fireEvent.click(screen.getByRole("button", { name: "Ver em grade" }));
  expect(
    container.querySelector('.collection-cards[data-layout="grid"]'),
  ).not.toBeNull();
  expect(screen.getByText("Selecione até 4 itens")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Ver em lista" }));
  expect(
    container.querySelector('.collection-cards[data-layout="list"]'),
  ).not.toBeNull();
});

it("renders server-inlined raster data:image/ posters inside sandboxed frames while rejecting svg data URIs", () => {
  const validPng =
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC";
  const svgData = "data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=";
  const canvas: CanvasData = {
    schema_version: "1.0",
    id: "inline-posters",
    title: "Top filmes",
    description: "",
    blocks: [
      {
        type: "collection",
        id: "list",
        title: "Top filmes",
        items: [
          {
            id: "one",
            title: "Caminhos do Crime",
            image_url: validPng,
            metadata: { Gênero: "Suspense", Original: "Crime 101" },
            source: { title: "Rotten Tomatoes", url: "https://rottentomatoes.com/m/crime_101" },
          },
          {
            id: "two",
            title: "Bloqueado SVG",
            image_url: svgData,
          },
        ],
      },
    ],
  };

  const { container } = render(<Canvas canvas={canvas} />);
  const imgs = container.querySelectorAll("img");
  expect(imgs.length).toBe(1);
  expect(imgs[0]?.getAttribute("src")).toBe(validPng);
  expect(container.querySelector(".collection-subtitle")?.textContent).toBe(
    "Suspense · Crime 101",
  );
  expect(container.querySelector("h4 a.collection-title-link")?.textContent).toBe(
    "Caminhos do Crime",
  );
});

