// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { App } from "./App";
import { compactCanvasForPrompt, describeChanges } from "../host/embed";
import { setLocale } from "../i18n";
import type { Canvas, Transport } from "../types";

afterEach(() => {
  cleanup();
  sessionStorage.clear();
  setLocale("pt-BR");
  vi.restoreAllMocks();
});

describe("Atlas Intelligent UI v1.2.3 evolution", () => {
  it("shows cache-hit percentage and breakdown tooltip on assistant message usage", async () => {
    window.matchMedia = vi.fn().mockReturnValue({ matches: false });
    const transport: Transport = async (path) => {
      if (path === "/status") return { scope: "s1", connected: true, features: {} };
      if (path === "/workspace")
        return { chat_id: "chat-1", canvas: null, revision: 0, theme: "light" };
      if (path.startsWith("/conversations/chat-1"))
        return {
          id: "chat-1",
          title: "Teste de cache",
          messages: [
            {
              id: "m1",
              role: "assistant",
              content: "Resumo pronto.",
              created: "2026-12-07T12:00:00Z",
              usage: {
                total_tokens: 12500,
                input_tokens: 12000,
                output_tokens: 500,
                cache_read_tokens: 10560,
                cache_write_tokens: 200,
              },
            },
          ],
        };
      return [];
    };

    await act(async () => {
      render(<App transport={transport} />);
    });

    const badge = screen.getByText(/88% cache/);
    expect(badge.textContent).toContain("tokens");
    expect(badge.getAttribute("title")).toContain("Leitura de cache");
    expect(badge.getAttribute("title")).toContain("Escrita de cache");
  });

  it("deletes conversations via Desktop-safe inline confirmation without window.confirm", async () => {
    window.matchMedia = vi.fn().mockReturnValue({ matches: false });
    const confirmSpy = vi.spyOn(window, "confirm");
    const calls: string[] = [];
    const transport: Transport = async (path, init) => {
      calls.push(`${init?.method ?? "GET"} ${path}`);
      if (path === "/status") return { scope: "s1", connected: true, features: {} };
      if (path === "/workspace")
        return { chat_id: "chat-del", canvas: null, revision: 0, theme: "light" };
      if (path === "/conversations/chat-del" && init?.method === "DELETE") return { deleted: true };
      if (path === "/conversations/chat-del")
        return { id: "chat-del", title: "Apagar esta", messages: [] };
      return [];
    };

    await act(async () => {
      render(<App transport={transport} />);
    });

    fireEvent.click(screen.getByRole("button", { name: "Excluir conversa" }));
    expect(confirmSpy).not.toHaveBeenCalled();
    expect(screen.getByRole("alertdialog", { name: "Confirmar ação" })).toBeTruthy();

    await act(async () => {
      fireEvent.click(screen.getByRole("button", { name: "Excluir" }));
    });
    expect(calls).toContain("DELETE /conversations/chat-del");
  });

  it("bounds describeChanges output and compacts unsaved canvas prompt JSON", () => {
    const original: Canvas = {
      schema_version: "1.0",
      id: "c-bound",
      title: "Grande",
      description: "",
      blocks: Array.from({ length: 16 }, (_, i) => ({
        id: `b${i}`,
        type: "checklist" as const,
        title: `Checklist ${i}`,
        items: ["A".repeat(80), "B".repeat(80)],
      })),
    };
    const edited: Canvas = {
      ...original,
      state: Object.fromEntries(
        original.blocks.map((b) => [
          b.id,
          { checked: [0], note: "X".repeat(300), query: "filter-ignored", sort_column: 1 },
        ]),
      ),
    };

    const lines = describeChanges(original, edited);
    expect(lines.length).toBeLessThanOrEqual(13);
    expect(lines.join("\n").length).toBeLessThan(1400);
    expect(lines[lines.length - 1]).toContain("mais");

    const compact = compactCanvasForPrompt({
      ...original,
      state: {
        b0: { checked: [0], query: "ignored", sort_column: 0, width: "auto", collapsed: false, note: "" },
        b1: { query: "only-view" },
      },
    }) as { state?: Record<string, Record<string, unknown>> };
    expect(compact.state).toEqual({ b0: { checked: [0] } });
  });

  it("allows closing narrow overlay sidebar via close button and Escape", async () => {
    Object.defineProperty(window, "innerWidth", { value: 600, configurable: true });
    window.matchMedia = vi.fn().mockReturnValue({ matches: true });
    const transport: Transport = async (path) => {
      if (path === "/status") return { scope: "s1", connected: true, features: {} };
      if (path === "/workspace")
        return { chat_id: null, canvas: null, revision: 0, theme: "light" };
      return [];
    };

    await act(async () => {
      render(<App transport={transport} />);
    });

    // Open overlay sidebar on narrow screen.
    fireEvent.click(screen.getByRole("button", { name: "Alternar menu" }));
    const closeBtn = screen.getByRole("button", { name: "Fechar menu" });
    expect(closeBtn).toBeTruthy();
    expect(document.querySelector(".sidebar-backdrop")).toBeTruthy();

    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.queryByRole("button", { name: "Fechar menu" })).toBeNull();
    expect(document.querySelector(".sidebar-backdrop")).toBeNull();
    expect(document.querySelector(".atlas-app.sidebar-hidden")).toBeTruthy();
  });
});
