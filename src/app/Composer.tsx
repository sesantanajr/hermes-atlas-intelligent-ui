import React, { useEffect } from "react";
import { ArrowUp, LayoutGrid, Paperclip, Square, X } from "lucide-react";
import { t } from "../i18n";

export const messageLimit = 12_000;

function formatBytes(text: string): string {
  const kb = Math.max(1, Math.round(new TextEncoder().encode(text).length / 1024));
  return `${kb} KB`;
}

export function Composer({
  draft,
  setDraft,
  attachments,
  removeAttachment,
  attach,
  send,
  stop,
  canStop,
  busy,
  ready,
  submitting,
  context,
  nativeSend,
  input,
}: {
  draft: string;
  setDraft: (text: string) => void;
  attachments: { name: string; text: string }[];
  removeAttachment: (index: number) => void;
  attach: (files: FileList | null) => void;
  send: () => void;
  stop: () => void;
  canStop: boolean;
  busy: boolean;
  ready: boolean;
  submitting: boolean;
  /** The canvas travelling with the next message, and whether its draft is saved. */
  context?: { title: string; state: string } | null;
  /** Send to the chat session open in the host (Hermes Desktop) instead of the Atlas chat. */
  nativeSend?: (() => void) | null;
  input: React.RefObject<HTMLTextAreaElement | null>;
}) {
  useEffect(() => {
    const el = input.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(200, Math.max(38, el.scrollHeight))}px`;
  }, [draft, input]);

  return (
    <div className="composer-wrap">
      {context && (
        <div className="context-chip" title={`${context.title} · ${context.state}`}>
          <LayoutGrid size={13} />{" "}
          <span>
            {t("Canvas em contexto")}: {context.title} · {context.state}
          </span>
        </div>
      )}
      {attachments.map((file, index) => (
        <button
          type="button"
          className="attachment"
          key={index}
          title={`${t("Remover anexo {name}", { name: file.name })} (${formatBytes(file.text)})`}
          onClick={() => removeAttachment(index)}
        >
          {file.name} <small aria-hidden="true">({formatBytes(file.text)})</small>{" "}
          <X size={12} aria-hidden="true" />
        </button>
      ))}
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <label className="icon-button composer-attach" title={t("Anexar texto, Markdown, CSV ou JSON")}>
          <Paperclip size={17} />
          <input
            aria-label={t("Anexar arquivos")}
            disabled={!ready || submitting}
            className="hidden-file"
            type="file"
            multiple
            accept=".txt,.md,.csv,.json,.log"
            onChange={(e) => {
              attach(e.target.files);
              e.target.value = "";
            }}
          />
        </label>
        <textarea
          ref={input}
          id="atlas-prompt"
          rows={1}
          disabled={!ready || submitting}
          aria-label={t("Mensagem para o Hermes")}
          placeholder={t("O que vamos explorar hoje?")}
          maxLength={messageLimit}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              send();
            }
          }}
        />
        {busy ? (
          <button
            type="button"
            className="send"
            aria-label={t("Interromper resposta")}
            disabled={!canStop}
            onClick={stop}
          >
            <Square size={15} />
          </button>
        ) : (
          <button
            type="submit"
            className="send"
            aria-label={t("Enviar mensagem")}
            disabled={!draft.trim() || !ready}
          >
            <ArrowUp size={17} />
          </button>
        )}
      </form>
      {nativeSend && (
        <button
          className="native-send"
          disabled={!draft.trim() || submitting || !ready}
          onClick={nativeSend}
        >
          {t("Enviar à sessão ativa do Desktop")}
        </button>
      )}
      {busy && (
        <p className="composer-status">
          <span>{t("A execução continua no Hermes")}</span>
        </p>
      )}
    </div>
  );
}
