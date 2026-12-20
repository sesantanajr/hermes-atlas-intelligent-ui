import React, { useState } from "react";
import { ArrowUpRight, Plus, Search, Layers } from "lucide-react";
import { catalog, categories, normalize } from "./catalogData";
import { exampleTitlesEn } from "./exampleTitlesEn";
import { Canvas } from "./Canvas";
import type { Block, Interaction, Canvas as CanvasData } from "../types";
import { getLocale, t } from "../i18n";
import "./catalog.css";

/** The example title is a Portuguese source string; show its English counterpart in English. */
const exampleTitle = (entry: (typeof catalog)[number]) =>
  getLocale() === "en" ? exampleTitlesEn[entry.type] || entry.example.title : entry.example.title;

export function BlockCatalog({
  onAdd,
  onCombine,
  remaining = 32,
  disabled,
}: {
  onAdd: (block: Block, state?: Interaction) => void;
  disabled: boolean;
  remaining?: number;
  onCombine?: (blocks: Block[]) => void;
}) {
  const [chosen, setChosen] = useState<Block["type"][]>([]);
  const sample = (entry: (typeof catalog)[number]) => ({
    ...structuredClone(entry.example),
    title: exampleTitle(entry),
  });
  const [query, setQuery] = useState(""),
    [category, setCategory] = useState(""),
    [active, setActive] = useState<Block["type"] | null>(null);
  const [demo, setDemo] = useState<CanvasData | null>(null);
  // catalogData keeps labels and categories in Portuguese: they are the keys,
  // translated here as they are shown.
  const results = catalog.filter(
    (e) =>
      (!category || e.category === category) &&
      normalize(query.trim())
        .split(/\s+/)
        .every((term) =>
          normalize(
            [e.label, e.label_en, e.type, e.example.title, exampleTitle(e), e.category, e.category_en].join(
              " ",
            ),
          ).includes(term),
        ),
  );
  const pick = (entry: (typeof catalog)[number]) => {
    setActive(entry.type);
    setDemo({
      id: "preview-" + entry.type,
      title: entry.label,
      schema_version: "1.0",
      description: "",
      blocks: [sample(entry)],
    });
  };
  return (
    <div className="block-catalog">
      <header>
        <Layers size={25} />
        <h1>{t("Catálogo de blocos")}</h1>
        <p>
          {t("Experimente os {n} blocos e combine-os no seu canvas.", {
            n: catalog.length,
          })}
        </p>
      </header>
      {onCombine && chosen.length > 0 && (
        <div className="at-batch">
          <div>
            {chosen.map((type) => (
              <button
                key={type}
                className="chip"
                onClick={() => setChosen(chosen.filter((id) => type !== id))}
              >
                {t(catalog.find((e) => e.type === type)!.label)} ×
              </button>
            ))}
          </div>
          <button
            className="btn primary"
            disabled={disabled || chosen.length > remaining}
            onClick={() => {
              onCombine(chosen.map((type) => sample(catalog.find((e) => e.type === type)!)));
              setChosen([]);
            }}
          >
            {t("Inserir seleção ({n})", { n: chosen.length })}
          </button>
        </div>
      )}
      <div className="catalog-filters">
        <label>
          <Search size={17} />
          <input
            type="search"
            aria-label={t("Pesquisar blocos")}
            placeholder={t("Buscar por nome, exemplo ou tipo…")}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
        {/* An option's value is its visible text: map what was picked back to
            the category it translates. */}
        <select
          aria-label={t("Categoria de blocos")}
          value={category && t(category)}
          onChange={(e) => setCategory(categories.find((c) => t(c) === e.target.value) ?? "")}
        >
          <option value="">{t("Todas as categorias")}</option>
          {categories.map((c) => (
            <option key={c}>{t(c)}</option>
          ))}
        </select>
      </div>
      <p role="status">
        {results.length === 1
          ? t("{n} bloco encontrado", { n: results.length })
          : t("{n} blocos encontrados", { n: results.length })}
      </p>
      {categories.map((c) => {
        const entries = results.filter((e) => e.category === c);
        if (!entries.length) return null;
        return (
          <section
            key={c}
            className="catalog-section"
            style={
              {
                "--group-color": "var(--atlas-series-" + (categories.indexOf(c) % 6) + ")",
              } as React.CSSProperties
            }
          >
            <h2>{t(c)}</h2>
            {entries.map((e) => (
              <div className="catalog-item" key={e.type}>
                <div className="catalog-row">
                  {onCombine && (
                    <button
                      className="at-select"
                      aria-label={t("Selecionar {label}", { label: t(e.label) })}
                      aria-pressed={chosen.includes(e.type)}
                      disabled={!chosen.includes(e.type) && (disabled || chosen.length >= remaining)}
                      onClick={() =>
                        setChosen(
                          chosen.includes(e.type)
                            ? chosen.filter((id) => id !== e.type)
                            : [...chosen, e.type],
                        )
                      }
                    >
                      {chosen.includes(e.type) ? chosen.indexOf(e.type) + 1 : <Plus size={16} />}
                    </button>
                  )}
                  <div>
                    <strong>{t(e.label)}</strong>
                    <small>{exampleTitle(e)}</small>
                  </div>
                  <button
                    aria-label={t("Experimentar {label}", {
                      label: t(e.label),
                    })}
                    aria-expanded={active === e.type}
                    onClick={() => (active === e.type ? setActive(null) : pick(e))}
                  >
                    <ArrowUpRight size={16} /> <span>{t("Experimentar")}</span>
                  </button>
                </div>
                {active === e.type && demo && (
                  <div className="catalog-demo">
                    <Canvas canvas={demo} onChange={setDemo} />
                    <button
                      className="primary"
                      disabled={disabled}
                      onClick={() => onAdd(demo.blocks[0], demo.state?.[demo.blocks[0].id])}
                    >
                      <Plus size={14} /> {t("Adicionar ao canvas")}
                    </button>
                    {disabled && (
                      <small>{t("Disponível com o agente em repouso e até 31 blocos no canvas.")}</small>
                    )}
                  </div>
                )}
              </div>
            ))}
          </section>
        );
      })}
      {!results.length && (
        <p>
          {t("Tente outro termo ou outra categoria.")}{" "}
          <button
            className="btn"
            onClick={() => {
              setQuery("");
              setCategory("");
            }}
          >
            {t("Limpar filtro")}
          </button>
        </p>
      )}
    </div>
  );
}
