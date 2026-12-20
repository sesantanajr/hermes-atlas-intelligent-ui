import React, { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, X } from "lucide-react";
import type { Block, Canvas as Document } from "../types";
import type { Api } from "../host/client";
import { Canvas } from "../blocks/Canvas";
import { t } from "../i18n";
import "./studio.css";

export type StudioMode =
  { mode: "edit" | "delete"; block: Block } | { mode: "document" | "present" | "json" };

type Props = {
  canvas: Document;
  change: (next: Document) => void;
  close: () => void;
  api: Api;
  action: (text: string) => void;
};

export function duplicateBlock(canvas: Document, source: Block, id: string): Document {
  const index = canvas.blocks.indexOf(source);
  if (index < 0 || canvas.blocks.length >= 32) return canvas;
  const blocks = [...canvas.blocks];
  blocks.splice(index + 1, 0, { ...structuredClone(source), id });
  const original = canvas.state?.[source.id];
  return {
    ...canvas,
    blocks,
    state: original ? { ...canvas.state, [id]: structuredClone(original) } : canvas.state,
  };
}

export function removeBlock(canvas: Document, block: Block): Document {
  if (canvas.blocks.length <= 1) return canvas;
  const state = { ...canvas.state };
  delete state[block.id];
  return { ...canvas, state, blocks: canvas.blocks.filter((b) => b.id !== block.id) };
}

type Validation = { canvas?: Document; issues?: { field: string; reason: string }[] };

function Editor({ canvas, change, close, api, panel }: Props & { panel: StudioMode }) {
  const source = "block" in panel ? panel.block : canvas;
  const isJson = panel.mode === "json";
  const [title, setTitle] = useState(source.title);
  const [description, setDescription] = useState(canvas.description ?? "");
  const [raw, setRaw] = useState(() => {
    if (isJson) return JSON.stringify(canvas, null, 2);
    const { id, type, title, ...payload } = source as Block;
    return JSON.stringify(payload, null, 2);
  });
  const [reset, setReset] = useState(false);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const active = useRef(false);
  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);
  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (pending) return;
    if (panel.mode === "delete") {
      change(removeBlock(canvas, panel.block));
      close();
      return;
    }
    setPending(true);
    setError("");
    try {
      let next: Document;
      if (panel.mode === "document") {
        next = { ...canvas, title: title.trim(), description };
      } else {
        const input = JSON.parse(raw);
        if (!input || typeof input !== "object" || Array.isArray(input))
          throw new Error(t("Informe um objeto JSON."));
        if (panel.mode === "edit") {
          const { id, type } = panel.block;
          const state = { ...canvas.state };
          if (reset) delete state[id];
          next = {
            ...canvas,
            state,
            blocks: canvas.blocks.map((b) => (b.id === id ? { ...input, id, type, title: title.trim() } : b)),
          };
        } else {
          // Pasting an exported document can never switch the ID of the open revision.
          next = { ...input, id: canvas.id };
        }
      }
      const result = await api<Validation>("/validate", next);
      if (!active.current) return;
      if (!result.canvas) {
        setError(
          result.issues?.map(({ field, reason }) => field + " · " + reason).join("\n") ||
            t("Verifique os campos."),
        );
        return;
      }
      change(result.canvas);
      close();
    } catch (e) {
      if (active.current)
        setError(
          e instanceof SyntaxError ? t("JSON inválido. Revise as aspas, vírgulas e chaves.") : String(e),
        );
    } finally {
      if (active.current) setPending(false);
    }
  };
  const removing = panel.mode === "delete";
  return (
    <form className="at-editor" onSubmit={submit}>
      <header>
        <h2>
          {removing
            ? t("Remover este bloco?")
            : isJson
              ? t("Editar JSON do canvas")
              : panel.mode === "document"
                ? t("Editar canvas")
                : t("Editar bloco")}
        </h2>
        <button className="icon-button" aria-label={t("Cancelar")} type="button" onClick={close}>
          <X size={18} />
        </button>
      </header>
      {removing ? (
        <p>{title}</p>
      ) : (
        <fieldset disabled={pending}>
          {!isJson && (
            <label>
              {t("Título")}
              <input required value={title} maxLength={160} onChange={(e) => setTitle(e.target.value)} />
            </label>
          )}
          {panel.mode === "document" ? (
            <label>
              {t("Descrição")}
              <textarea
                rows={6}
                value={description}
                maxLength={12000}
                onChange={(e) => setDescription(e.target.value)}
              />
            </label>
          ) : (
            <label>
              {isJson
                ? t("Cole ou edite o documento. O identificador atual será mantido.")
                : t("Dados do bloco (JSON)")}
              <textarea
                spellCheck={false}
                className="at-code"
                rows={12}
                value={raw}
                onChange={(e) => setRaw(e.target.value)}
              />
            </label>
          )}
          {panel.mode === "edit" && canvas.state?.[panel.block.id] && (
            <label className="at-check">
              <input type="checkbox" checked={reset} onChange={(e) => setReset(e.target.checked)} />
              {t("Limpar interações, layout e nota deste bloco")}
            </label>
          )}
        </fieldset>
      )}
      {error && <div role="alert">{error}</div>}
      <footer>
        <button className="btn" type="button" onClick={close}>
          {t("Cancelar")}
        </button>
        <button className="btn primary" type="submit" disabled={pending || (!isJson && !title.trim())}>
          {removing ? t("Remover bloco") : pending ? t("Validando…") : t("Validar e aplicar")}
        </button>
      </footer>
    </form>
  );
}

function Presentation({ canvas, change, close, action }: Props) {
  const [page, setPage] = useState(0);
  const index = Math.min(page, canvas.blocks.length - 1);
  const block = canvas.blocks[index];
  const state = canvas.state?.[block.id] ?? {};
  const step = (by: number) => setPage(Math.max(0, Math.min(index + by, canvas.blocks.length - 1)));
  return (
    <div
      className="at-stage"
      onKeyDown={(event) => {
        if (
          (event.target as HTMLElement).closest("input,select,textarea,[contenteditable=true],[role=slider]")
        )
          return;
        if (["ArrowLeft", "ArrowRight"].includes(event.key)) {
          event.preventDefault();
          step(event.key === "ArrowLeft" ? -1 : 1);
        }
      }}
    >
      <header>
        <strong>{canvas.title}</strong>
        <button className="icon-button" aria-label={t("Fechar apresentação")} onClick={close}>
          <X size={20} />
        </button>
      </header>
      <div key={block.id} className="at-stage-body" tabIndex={0}>
        <Canvas
          presenting
          canvas={{ ...canvas, blocks: [block], sources: [] }}
          onAction={(text) => {
            close();
            action(text);
          }}
          onChange={(next) =>
            change({
              ...canvas,
              blocks: canvas.blocks.map((b) => (b.id === block.id ? next.blocks[0] : b)),
              state: {
                ...canvas.state,
                [block.id]: { ...next.state?.[block.id], width: state.width, collapsed: state.collapsed },
              },
            })
          }
        />
      </div>
      <footer>
        <button className="btn" aria-label={t("Bloco anterior")} onClick={() => step(-1)} disabled={!index}>
          <ArrowLeft size={17} />
        </button>
        <select
          value={index}
          aria-label={t("Ir para o bloco")}
          onChange={(e) => setPage(Number(e.target.value))}
        >
          {canvas.blocks.map((b, i) => (
            <option key={b.id} value={i}>
              {i + 1} / {canvas.blocks.length} · {b.title}
            </option>
          ))}
        </select>
        <button
          className="btn"
          aria-label={t("Próximo bloco")}
          onClick={() => step(1)}
          disabled={index === canvas.blocks.length - 1}
        >
          <ArrowRight size={17} />
        </button>
      </footer>
    </div>
  );
}

export function CanvasStudio(props: Props & { panel: StudioMode }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const presenting = props.panel.mode === "present";
  useEffect(() => {
    const el = dialog.current!;
    el.showModal();
    if (presenting) el.querySelector<HTMLElement>(".at-stage-body")?.focus();
    return () => el.close();
  }, [presenting]);
  return (
    <dialog
      ref={dialog}
      className={"at-studio" + (presenting ? " at-presentation" : "")}
      aria-label={presenting ? t("Apresentação") : t("Editar canvas")}
      onCancel={props.close}
      data-export-skip
    >
      {presenting ? <Presentation {...props} /> : <Editor {...props} />}
    </dialog>
  );
}
