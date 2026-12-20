import React from "react";
import { BarChart3, ChevronRight, GraduationCap, ListChecks, Sigma } from "lucide-react";
import cameraPhoto from "../blocks/camera.webp";
import type { Canvas } from "../types";
import { StudioStart } from "./StudioStart";
import { gallery } from "../blocks/examples";
import { msg, t } from "../i18n";
import type { HostKind } from "../host/context";

const starters = [
  {
    icon: <Sigma size={18} />,
    label: msg("Calcular"),
    prompt: msg("Crie uma calculadora para dividir uma conta."),
  },
  {
    icon: <BarChart3 size={18} />,
    label: msg("Explorar dados"),
    prompt:
      msg("Compare a receita mensal e a meta do semestre num gráfico de séries com indicadores."),
  },
  {
    icon: <GraduationCap size={18} />,
    label: msg("Estudar"),
    prompt:
      msg("Crie cartões de estudo e uma linha do tempo sobre a história da fotografia."),
  },
  {
    icon: <ListChecks size={18} />,
    label: msg("Escolher itens"),
    prompt: msg("Compare três opções de notebooks corporativos com especificações, notas e preços."),
  },
];

/** The gallery caption is data from blocks/examples.ts, so translate it here at render time. */
function exampleCaption(id: string, fallback: string) {
  switch (id) {
    case "demo-camera": return t("Por dentro da câmera");
    case "demo-walk": return t("Caderno de campo");
    case "demo-focus": return t("Planejamento visual");
    case "demo-savings": return t("Simulação ao vivo");
    case "demo-compare": return t("Comparação interativa");
    case "demo-screening": return t("Catálogo com seleção");
    default: return t(fallback);
  }
}

function Thumbnail({ id, index }: { id: string; index: number }) {
  if (id === "demo-camera")
    return <img className="thumb-photo" src={cameraPhoto} alt="" loading="lazy" />;
  if (id === "demo-walk" || index === 1)
    return (
      <svg viewBox="0 0 260 110" className="thumb-lines">
        <path d="M10 88 L85 60 L164 69 L248 23" fill="none" stroke="currentColor" strokeWidth="4" />
        <path d="M10 80 L85 72 L164 37 L248 30" fill="none" stroke="currentColor" strokeDasharray="6 5" strokeWidth="2" opacity=".6" />
      </svg>
    );
  if (index === 0)
    return (
      <div className="thumb-bars">
        {[40, 64, 90, 56, 76, 44, 68].map((height, i) => (
          <i style={{ height }} key={i} />
        ))}
      </div>
    );
  if (index === 3)
    return (
      <div className="thumb-tags">
        {[t("Crônicas"), t("Ensaios"), t("Poesia")].map((label) => (
          <span key={label}>{label}</span>
        ))}
      </div>
    );
  return (
    <div className="thumb-compare">
      {[0, 1].map((column) => (
        <div key={column}>
          <i />
          <i />
          <i />
        </div>
      ))}
    </div>
  );
}

export function HomeView({
  ready,
  submitting,
  host,
  useStarter,
  openExample,
  openSample,
  browse,
}: {
  ready: boolean;
  submitting: boolean;
  host: HostKind;
  useStarter: (prompt: string) => void;
  openExample: (index: number) => void;
  openSample: (sample: Canvas) => void;
  browse: () => void;
}) {
  return (
    <div className="welcome">
      <h1>{t("O que vamos explorar?")}</h1>
      <p className="welcome-lead">
        {host === "desktop"
          ? t("Peça ao Hermes em qualquer conversa: o canvas aparece dentro da resposta e fica guardado aqui.")
          : t("Peça algo visual ao Hermes. O canvas fica guardado na sua biblioteca e continua interativo.")}
      </p>
      <StudioStart open={openSample} disabled={!ready || submitting} browse={browse} />
      <div className="suggestions">
        {starters.map((starter) => (
          <button
            key={starter.label}
            disabled={!ready || submitting}
            onClick={() => useStarter(t(starter.prompt))}
          >
            <span aria-hidden="true">{starter.icon}</span>
            <b>{t(starter.label)}</b>
            <small>{t(starter.prompt)}</small>
          </button>
        ))}
      </div>
      <div className="section-heading">
        <h2>{t("Exemplos interativos")}</h2>
      </div>
      <div className="example-grid">
        {gallery.map(({ example, index, caption }) => (
          <button
            className="example"
            key={example.id}
            disabled={!ready || submitting}
            onClick={() => openExample(index)}
          >
            <div className="example-art" aria-hidden="true">
              <Thumbnail id={example.id} index={index} />
            </div>
            <div className="example-caption">
              <span>{exampleCaption(example.id, caption)}</span>
              <ChevronRight size={17} />
            </div>
            <small>{t("Abrir e interagir")}</small>
          </button>
        ))}
      </div>
    </div>
  );
}
