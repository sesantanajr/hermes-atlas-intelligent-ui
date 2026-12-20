/** Offline catalogue for reviewing a release without a running Hermes profile. */
import React, { useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { ChartNoAxesCombined, CircleCheck, Download, Layers, Moon, Search, Sun, X } from "lucide-react";
import "../src/theme";
import "./gallery.css";
import { studioSample } from "../src/app/StudioStart";
import { Canvas } from "../src/blocks/Canvas";
import { catalog, categories, normalize } from "../src/blocks/catalogData";
import { downloadTextFile } from "../src/blocks/exporters";
import { setLocale } from "../src/i18n";
import type { Canvas as Document } from "../src/types";

setLocale("pt-BR");
const items: Document[] = [
  studioSample(),
  ...categories.map((category): Document => {
    const members = catalog.filter((entry) => entry.category === category);
    return {
      schema_version: "1.0",
      id: "atlas-" + members[0].category_id,
      title: category,
      description: members.length + " exemplos interativos. Use o menu de cada bloco para explorar os dados.",
      blocks: members.map(({ example, type }) => ({ ...example, id: "demo-" + type })),
    };
  }),
];

function Gallery() {
  const [docs, setDocs] = useState(items);
  const [index, setIndex] = useState(0);
  const [jump, setJump] = useState(0);
  const [query, setQuery] = useState("");
  const [dark, setDark] = useState(matchMedia("(prefers-color-scheme: dark)").matches);
  const dialog = useRef<HTMLDialogElement>(null);
  const [prompt, setPrompt] = useState("");
  const selected = docs[index];
  const filter = normalize(query.trim());
  const entries = catalog.filter((e) =>
    filter
      .split(/\s+/)
      .every((term) =>
        normalize([e.label, e.label_en, e.type, e.category, e.example.title].join(" ")).includes(term),
      ),
  );
  const open = (next: number, block?: string) => {
    setIndex(next);
    // A category may have a local text filter hiding the requested block.
    if (block) setJump((previous) => previous + 1);
    setQuery("");
    requestAnimationFrame(() => {
      const node = block ? document.querySelector<HTMLElement>('[data-block-id="demo-' + block + '"]') : null;
      if (node) {
        node.tabIndex = -1;
        node.focus({ preventScroll: true });
        node.scrollIntoView({ block: "center" });
        node.classList.remove("gal-found");
        requestAnimationFrame(() => node.classList.add("gal-found"));
      } else window.scrollTo(0, 0);
    });
  };
  const hit = (entry: (typeof catalog)[number]) => open(1 + categories.indexOf(entry.category), entry.type);
  return (
    <div className="atlas-app gallery" data-theme={dark ? "dark" : "light"}>
      <aside>
        <div className="gal-brand">
          <span>
            <Layers size={21} />
          </span>
          <div>
            <b>Atlas</b>
            <small>Intelligent UI · 2.0</small>
          </div>
          <button
            className="icon-button"
            aria-label={dark ? "Tema claro" : "Tema escuro"}
            onClick={() => setDark(!dark)}
          >
            {dark ? <Sun size={18} /> : <Moon size={18} />}
          </button>
        </div>
        <label className="gal-search">
          <Search size={16} />
          <input
            type="search"
            placeholder={"Buscar nos " + catalog.length + " blocos"}
            aria-label="Buscar em todo o catálogo"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") setQuery("");
              if (e.key === "Enter" && filter && entries[0]) hit(entries[0]);
            }}
          />
        </label>
        {filter ? (
          <nav aria-label="Resultados" className="gal-results">
            <small role="status">
              {entries.length} {entries.length === 1 ? "resultado" : "resultados"}
            </small>
            {entries.map((e) => (
              <button key={e.type} onClick={() => hit(e)}>
                {e.label}
                <small>{e.type}</small>
              </button>
            ))}
          </nav>
        ) : (
          <>
            <select
              className="gal-switch"
              aria-label="Escolher categoria"
              value={index}
              onChange={(e) => open(Number(e.target.value))}
            >
              {docs.map((doc, i) => (
                <option key={doc.id} value={i}>
                  {i ? doc.title : "Modelo do estúdio"} ({doc.blocks.length})
                </option>
              ))}
            </select>
            <nav aria-label="Categorias">
              <button aria-current={!index ? "page" : undefined} onClick={() => open(0)}>
                <ChartNoAxesCombined size={17} />
                Modelo do estúdio
              </button>
              <small>Catálogo · {catalog.length} blocos</small>
              {docs.slice(1).map((doc, i) => (
                <button
                  key={doc.id}
                  aria-current={index === i + 1 ? "page" : undefined}
                  onClick={() => open(i + 1)}
                >
                  <span>{doc.title}</span>
                  <small>{doc.blocks.length}</small>
                </button>
              ))}
            </nav>
          </>
        )}
        <div className="gal-foot">
          <CircleCheck size={15} />
          Funciona offline
        </div>
      </aside>
      <main>
        <header>
          <div>
            <span className="gal-label">{index ? "Galeria de blocos" : "Modelo interativo"}</span>
            <h1>{selected.title}</h1>
            <p>{selected.description}</p>
          </div>
          <button
            className="btn primary"
            onClick={() =>
              downloadTextFile(selected.id + ".json", JSON.stringify(selected, null, 2), "application/json")
            }
          >
            <Download size={16} />
            Baixar JSON
          </button>
        </header>
        <Canvas
          key={selected.id + "-" + jump}
          canvas={selected}
          onChange={(updated) => setDocs((all) => all.map((doc, i) => (i === index ? updated : doc)))}
          onAction={(text) => {
            setPrompt(text);
            dialog.current?.showModal();
          }}
        />
        <footer>
          Os ajustes ficam nesta aba até você recarregá-la. Baixe o JSON para importar o canvas na biblioteca
          do Atlas.
        </footer>
      </main>
      <dialog ref={dialog} aria-label="Texto para o Hermes">
        <header>
          <h2>Texto para o Hermes</h2>
          <button className="icon-button" onClick={() => dialog.current?.close()} aria-label="Fechar">
            <X size={18} />
          </button>
        </header>
        <p>Copie a mensagem e cole na conversa que preferir.</p>
        <textarea
          aria-label="Mensagem"
          readOnly
          value={prompt}
          onFocus={(e) => e.currentTarget.select()}
          rows={9}
        />
      </dialog>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<Gallery />);
