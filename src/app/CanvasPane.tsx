import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  Check,
  Copy,
  Download,
  LayoutGrid,
  Maximize2,
  MessageSquarePlus,
  Minimize2,
  Redo2,
  Trash2,
  Undo2,
  X,
} from "lucide-react";
import { CanvasStudio, duplicateBlock, type StudioMode } from "./CanvasStudio";
import type { Api } from "../host/client";
import { Pencil, Play } from "lucide-react";
import { Canvas } from "../blocks/Canvas";
import { downloadTextFile, exportPdf, exportPng, safeName } from "../blocks/exporters";
import { canvasCsv } from "../blocks/tabular";
import { changesMessage, describeChanges } from "../host/embed";
import { getLocale, intlLocale, t } from "../i18n";
import type { Canvas as CanvasData, Summary } from "../types";

export type ExportFormat = "html" | "markdown" | "json";

/** The open canvas: toolbar, version history, and the canvas itself or its JSON. */
export function CanvasPane({
  api,
  canvas,
  baseCanvas,
  revision,
  versions,
  saving,
  compact,
  expanded,
  setExpanded,
  canUndo,
  canRedo,
  undo,
  redo,
  change,
  action,
  save,
  close,
  remove,
  exportAs,
  openVersion,
  copy,
  htmlExport,
  onError,
}: {
  api: Api;
  canvas: CanvasData;
  baseCanvas?: CanvasData;
  revision: number;
  versions: Summary[];
  saving: boolean;
  compact: boolean;
  expanded: boolean;
  setExpanded: (value: boolean) => void;
  canUndo: boolean;
  canRedo: boolean;
  undo: () => void;
  redo: () => void;
  change: (canvas: CanvasData) => void;
  action: (text: string) => void;
  save: () => void;
  close: () => void;
  remove: () => void;
  exportAs: (format: ExportFormat) => void;
  openVersion: (revision: number) => void;
  copy: (text: string) => void;
  htmlExport: boolean;
  onError?: (error: unknown) => void;
}) {
  const [panel, setPanel] = useState<StudioMode | null>(null);
  const [tab, setTab] = useState<"preview" | "json">("preview");
  const [menu, setMenu] = useState(false);
  const menuWrap = useRef<HTMLDivElement>(null);
  const sheet = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!menu) return;
    const closeMenu = (event: Event) => {
      if (!menuWrap.current?.contains(event.target as Node)) setMenu(false);
    };
    const onEscape = (event: KeyboardEvent) => event.key === "Escape" && setMenu(false);
    document.addEventListener("pointerdown", closeMenu);
    document.addEventListener("keydown", onEscape);
    return () => {
      document.removeEventListener("pointerdown", closeMenu);
      document.removeEventListener("keydown", onEscape);
    };
  }, [menu]);
  const saved = revision > 0;
  const locale = getLocale();
  const csvData = useMemo(
    () => canvasCsv(canvas, locale === "en" ? "," : ";"),
    [canvas, locale],
  );
  const changedLines = useMemo(
    () => (baseCanvas ? describeChanges(baseCanvas, canvas) : []),
    [baseCanvas, canvas, locale],
  );
  const name = safeName(canvas.title);
  const choose = (format: ExportFormat) => {
    setMenu(false);
    exportAs(format);
  };
  const runLocalExport = (task: () => void | Promise<void>) => {
    setMenu(false);
    void Promise.resolve()
      .then(task)
      .catch((error) => onError?.(error));
  };
  return (
    <aside
      className="canvas-pane"
      onKeyDown={(event) => {
        if (!(event.ctrlKey || event.metaKey)) return;
        const target = event.target as HTMLElement | null;
        if (target && /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName)) return;
        if (event.key.toLowerCase() === "z" && !event.shiftKey && canUndo) {
          event.preventDefault();
          undo();
        } else if ((event.key.toLowerCase() === "y" || (event.key.toLowerCase() === "z" && event.shiftKey)) && canRedo) {
          event.preventDefault();
          redo();
        }
      }}
    >
      {panel && <CanvasStudio api={api} panel={panel} canvas={canvas}
        close={() => setPanel(null)} change={change} action={action} />}
      <div className="canvas-toolbar">
        <span>
          <LayoutGrid size={16} /> Canvas{" "}
          <small>{saved ? `v${revision}` : t("Rascunho")}</small>
        </span>
        <div>
          <button
            className="icon-button"
            aria-label={expanded ? t("Mostrar conversa e canvas") : t("Ampliar canvas")}
            title={expanded ? t("Mostrar conversa e canvas") : t("Ampliar canvas")}
            hidden={compact}
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
          </button>
          <button
            className="icon-button"
            aria-label={t("Desfazer interação")}
            disabled={!canUndo}
            onClick={undo}
          >
            <Undo2 size={16} />
          </button>
          <button
            className="icon-button"
            aria-label={t("Refazer interação")}
            disabled={!canRedo}
            onClick={redo}
          >
            <Redo2 size={16} />
          </button>
          <div className="menu-anchor" ref={menuWrap}>
            <button
              className="icon-button"
              aria-label={t("Exportar canvas")}
              aria-haspopup="menu"
              aria-expanded={menu}
              onClick={() => setMenu(!menu)}
            >
              <Download size={17} />
            </button>
            {menu && (
              <div className="menu" role="menu">
                {tab === "preview" && (
                  <>
                    <button
                      role="menuitem"
                      onClick={() =>
                        runLocalExport(() => (sheet.current ? exportPng(sheet.current, name) : undefined))
                      }
                    >
                      {t("Imagem (PNG)")}
                    </button>
                    <button
                      role="menuitem"
                      onClick={() =>
                        runLocalExport(() =>
                          sheet.current ? exportPdf(sheet.current, name, canvas.title) : undefined,
                        )
                      }
                    >
                      {t("Documento (PDF)")}
                    </button>
                  </>
                )}
                {csvData && (
                  <button
                    role="menuitem"
                    onClick={() =>
                      runLocalExport(() => downloadTextFile(`${name}.csv`, csvData, "text/csv;charset=utf-8"))
                    }
                  >
                    {t("Dados (CSV)")}
                  </button>
                )}
                <button
                  role="menuitem"
                  disabled={!saved || !htmlExport}
                  title={
                    saved ? undefined : t("Salve uma versão para exportar em HTML ou Markdown.")
                  }
                  onClick={() => choose("html")}
                >
                  {t("Página HTML interativa")}
                </button>
                <button role="menuitem" disabled={!saved} onClick={() => choose("markdown")}>
                  Markdown
                </button>
                <button role="menuitem" onClick={() => choose("json")}>
                  JSON
                </button>
              </div>
            )}
          </div>
          {saved && (
            <button
              className="icon-button"
              aria-label={t("Excluir canvas da biblioteca")}
              title={t("Excluir canvas da biblioteca")}
              onClick={remove}
            >
              <Trash2 size={16} />
            </button>
          )}
          <button className="icon-button" aria-label={t("Fechar canvas")} onClick={close}>
            <X size={18} />
          </button>
        </div>
      </div>
      <div className="canvas-content" ref={sheet}>
        <div className="at-canvas-heading" data-export-skip>
          <div className="canvas-eyebrow">{saving ? t("SALVANDO INTERAÇÕES") : t("SEU CANVAS INTERATIVO")}</div>
          <button className="icon-button" aria-label={t("Editar canvas")} title={t("Editar canvas")}
            onClick={() => setPanel({ mode: "document" })}><Pencil size={15}/></button>
          <button className="btn small ghost" onClick={() => setPanel({ mode: "present" })}>
            <Play size={14}/>{t("Apresentar")}
          </button>
        </div>
        <h2>{canvas.title}</h2>
        <p>{canvas.description}</p>
        <div className="canvas-tabs" data-export-skip>
          <div role="tablist" aria-label={t("Visualização do canvas")}>
            <button
              role="tab"
              aria-selected={tab === "preview"}
              onClick={() => setTab("preview")}
            >
              {t("Interagir")}
            </button>
            <button role="tab" aria-selected={tab === "json"} onClick={() => setTab("json")}>
              JSON
            </button>
          </div>
          <div className="canvas-tab-actions">
            {changedLines.length > 0 && (
              <button
                className="btn small ghost"
                onClick={() => action(changesMessage(canvas, changedLines))}
              >
                <MessageSquarePlus size={14} /> {t("Enviar alterações ao chat")}
              </button>
            )}
            <button className="btn small" onClick={save}>
              <Check size={14} /> {t("Salvar versão")}
            </button>
          </div>
        </div>
        {versions.length > 1 && (
          <label className="version-picker" data-export-skip>
            {t("Histórico")}{" "}
            <select
              aria-label={t("Versão do canvas")}
              value={revision}
              onChange={(e) => openVersion(Number(e.target.value))}
            >
              {versions.map((version) => (
                <option value={version.revision} key={version.revision}>
                  v{version.revision} · {new Date(version.updated).toLocaleString(intlLocale())}
                </option>
              ))}
            </select>
          </label>
        )}
        {tab === "preview" ? (
          <Canvas canvas={canvas} onChange={change} onAction={action} onManage={(block, mode) => {
            if (mode === "duplicate") change(duplicateBlock(canvas, block, "b-" + crypto.randomUUID()));
            else setPanel({ mode, block });
          }} />
        ) : (
          <div className="json-view">
            <button className="btn small" onClick={() => setPanel({ mode: "json" })}>
              <Pencil size={15}/> {t("Editar JSON do canvas")}
            </button>
            <button className="btn small" onClick={() => copy(JSON.stringify(canvas, null, 2))}>
              <Copy size={15} /> {t("Copiar")}
            </button>
            <pre>{JSON.stringify(canvas, null, 2)}</pre>
          </div>
        )}
      </div>
    </aside>
  );
}
