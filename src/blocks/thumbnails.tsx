import React from "react";

export const ILLUSTRATION_THEMES = [
  "coast",
  "orbit",
  "rain",
  "dining",
  "cinema",
  "horror",
  "scifi",
  "music",
  "book",
  "tech",
  "cloud",
  "security",
  "finance",
  "shopping",
  "travel",
  "health",
] as const;

export type IllustrationTheme = (typeof ILLUSTRATION_THEMES)[number];

const TRUSTED_THUMBNAIL_HOSTS = new Set([
  "upload.wikimedia.org",
  "thumb.wikimedia.org",
  "image.tmdb.org",
  "m.media-amazon.com",
  "ia.media-imdb.com",
  "i.scdn.co",
  "covers.openlibrary.org",
  "books.google.com",
  "images.unsplash.com",
  "avatars.githubusercontent.com",
]);

const SAFE_DATA_IMAGE_RE = /^data:image\/(?:webp|jpeg|png);base64,[A-Za-z0-9+/]+={0,2}$/;

export function isSafeInlineDataImage(value: string | null | undefined): value is string {
  return typeof value === "string" && value.length <= 58_000 && SAFE_DATA_IMAGE_RE.test(value);
}

export function isTrustedThumbnailHost(hostname: string): boolean {
  const h = hostname.toLowerCase();
  return TRUSTED_THUMBNAIL_HOSTS.has(h) || h.endsWith(".mzstatic.com");
}

const THEME_ACCENTS: Record<IllustrationTheme, [string, string]> = {
  cinema: ["var(--atlas-series-2)", "var(--atlas-series-4)"],
  horror: ["var(--atlas-danger)", "var(--atlas-series-3)"],
  scifi: ["var(--atlas-series-0)", "var(--atlas-series-3)"],
  music: ["var(--atlas-series-4)", "var(--atlas-series-3)"],
  book: ["var(--atlas-series-2)", "var(--atlas-series-1)"],
  tech: ["var(--atlas-series-0)", "var(--atlas-series-1)"],
  cloud: ["var(--atlas-info)", "var(--atlas-series-1)"],
  security: ["var(--atlas-positive)", "var(--atlas-series-0)"],
  finance: ["var(--atlas-positive)", "var(--atlas-series-2)"],
  shopping: ["var(--atlas-series-4)", "var(--atlas-series-2)"],
  travel: ["var(--atlas-series-1)", "var(--atlas-series-0)"],
  health: ["var(--atlas-positive)", "var(--atlas-series-4)"],
  coast: ["var(--atlas-series-0)", "var(--atlas-series-1)"],
  orbit: ["var(--atlas-series-3)", "var(--atlas-series-0)"],
  rain: ["var(--atlas-series-0)", "var(--atlas-muted)"],
  dining: ["var(--atlas-series-2)", "var(--atlas-danger)"],
};

const KEYWORD_RULES: [RegExp, IllustrationTheme][] = [
  [/\b(terror|horror|suspense|thriller|assombra|medo|slasher)\b/, "horror"],
  [/\b(ficcao|sci-?fi|espac[oa]|estrela|orbita|alien|futur|galax|cyberpunk)\b/, "scifi"],
  [/\b(filme|cinema|serie|diretor|rotten|imdb|prime video|netflix|hbo|max|disney|mubi|apple tv|oscar|drama|comedia|animacao|documentario)\b/, "cinema"],
  [/\b(musica|album|spotify|banda|show|playlist|audio|podcast|som)\b/, "music"],
  [/\b(intune|defender|entra|purview|seguranca|security|zero trust|cve|firewall|compliance|lgpd|auth)\b/, "security"],
  [/\b(m365|microsoft 365|azure|aws|gcp|cloud|nuvem|servidor|vps|docker|kubernetes|gateway|tenant|sharepoint|teams)\b/, "cloud"],
  [/\b(codigo|code|python|typescript|react|api|plugin|git|llm|agente?|hermes|software|dev)\b/, "tech"],
  [/\b(finops|custo|orcamento|receita|fatura|lucro|invest|economia|juros|brl|usd|eur|r\$)\b/, "finance"],
  [/\b(produto|compra|loja|oferta|assinatura|plano|preco|licenca|carrinho)\b/, "shopping"],
  [/\b(saude|medico|clinica|treino|exame|sono|bem-estar|health)\b/, "health"],
  [/\b(restaurante|jantar|cafe|gastronomia|menu|vinho|culinaria|almoco)\b/, "dining"],
  [/\b(praia|litoral|mar|ilha|costa)\b/, "coast"],
  [/\b(chuva|clima|tempestade|meteorolog)\b/, "rain"],
  [/\b(viagem|roteiro|hotel|voo|turismo|cidade|lisboa|mapa|parada)\b/, "travel"],
  [/\b(livro|leitura|estudo|curso|aula|guia|artigo|glossario)\b/, "book"],
];

const FALLBACK_CYCLE: IllustrationTheme[] = [
  "tech",
  "cinema",
  "cloud",
  "travel",
  "finance",
  "scifi",
  "book",
  "security",
];

function fold(raw: string): string {
  return raw
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

export function inferThumbnailTheme(
  seed: {
    illustration?: IllustrationTheme | null;
    title?: string;
    description?: string;
    category?: string;
    metadata?: Record<string, string>;
  },
  index = 0,
): IllustrationTheme {
  if (seed.illustration && (ILLUSTRATION_THEMES as readonly string[]).includes(seed.illustration)) {
    return seed.illustration;
  }
  const bag = fold(
    [
      seed.title ?? "",
      seed.category ?? "",
      seed.description ?? "",
      ...Object.entries(seed.metadata ?? {}).flatMap(([k, v]) => [k, v]),
    ].join(" "),
  );
  for (const [pattern, theme] of KEYWORD_RULES) {
    if (pattern.test(bag)) return theme;
  }
  let hash = index * 31;
  for (const ch of seed.title ?? "") hash = (hash * 33 + ch.charCodeAt(0)) >>> 0;
  return FALLBACK_CYCLE[hash % FALLBACK_CYCLE.length];
}

function initialsOf(title: string): string {
  return title
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => Array.from(w)[0] ?? "")
    .join("")
    .toUpperCase();
}

function SceneGlyph({ theme }: { theme: IllustrationTheme }) {
  switch (theme) {
    case "cinema":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
          <rect x="96" y="48" width="128" height="84" rx="10" fill="currentColor" fillOpacity="0.1" />
          <path d="M96 72h128M116 48l14 24M150 48l14 24M184 48l14 24" />
          <polygon points="150,86 150,114 176,100" fill="currentColor" fillOpacity="0.85" stroke="none" />
        </g>
      );
    case "horror":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round">
          <path
            d="M178 44a32 32 0 1 0 28 48 26 26 0 1 1-28-48Z"
            fill="currentColor"
            fillOpacity="0.22"
          />
          <path d="M74 138l28-46 22 34 24-52 30 64M64 138h192" />
          <path d="M92 118h56M172 124h62" strokeOpacity="0.45" />
        </g>
      );
    case "scifi":
    case "orbit":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.2">
          <circle cx="160" cy="90" r="26" fill="currentColor" fillOpacity="0.18" />
          <ellipse cx="160" cy="90" rx="68" ry="22" transform="rotate(-18 160 90)" />
          <circle cx="216" cy="72" r="5" fill="currentColor" stroke="none" />
          <circle cx="104" cy="54" r="2.5" fill="currentColor" stroke="none" />
          <circle cx="232" cy="118" r="2" fill="currentColor" stroke="none" />
        </g>
      );
    case "music":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round">
          <circle cx="136" cy="92" r="32" fill="currentColor" fillOpacity="0.12" />
          <circle cx="136" cy="92" r="9" fill="currentColor" fillOpacity="0.6" />
          <path d="M184 108V68M198 118V56M212 104V74M226 112V64" />
        </g>
      );
    case "book":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinejoin="round">
          <path d="M96 56c20-6 44-4 64 8 20-12 44-14 64-8v74c-20-6-44-4-64 8-20-12-44-14-64-8Z" fill="currentColor" fillOpacity="0.12" />
          <path d="M160 64v74M112 78h32M112 94h28M176 78h32M176 94h28" strokeLinecap="round" />
        </g>
      );
    case "cloud":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round">
          <path
            d="M118 106h86a22 22 0 0 0 3-43.8A32 32 0 0 0 145 54a26 26 0 0 0-27 52Z"
            fill="currentColor"
            fillOpacity="0.16"
          />
          <circle cx="126" cy="130" r="5" fill="currentColor" />
          <circle cx="160" cy="130" r="5" fill="currentColor" />
          <circle cx="194" cy="130" r="5" fill="currentColor" />
          <path d="M126 106v19M160 106v19M194 106v19" />
        </g>
      );
    case "security":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinejoin="round">
          <path
            d="M160 44l48 18v28c0 28-20 46-48 56-28-10-48-28-48-56V62Z"
            fill="currentColor"
            fillOpacity="0.15"
          />
          <path d="M144 92l11 11 22-23" strokeLinecap="round" />
        </g>
      );
    case "finance":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
          <rect x="102" y="98" width="16" height="30" rx="3" fill="currentColor" fillOpacity="0.25" />
          <rect x="132" y="84" width="16" height="44" rx="3" fill="currentColor" fillOpacity="0.35" />
          <rect x="162" y="70" width="16" height="58" rx="3" fill="currentColor" fillOpacity="0.5" />
          <rect x="192" y="54" width="16" height="74" rx="3" fill="currentColor" fillOpacity="0.7" />
          <path d="M98 86l36-20 28 8 48-28M194 46h16v16" />
        </g>
      );
    case "shopping":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinejoin="round">
          <path d="M112 72h96l-8 62h-80Z" fill="currentColor" fillOpacity="0.14" />
          <path d="M138 72V60a22 22 0 0 1 44 0v12" strokeLinecap="round" />
          <circle cx="144" cy="92" r="3" fill="currentColor" />
          <circle cx="176" cy="92" r="3" fill="currentColor" />
        </g>
      );
    case "travel":
    case "coast":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="204" cy="60" r="14" fill="currentColor" fillOpacity="0.28" />
          <path d="M76 126l46-50 34 36 24-24 56 38Z" fill="currentColor" fillOpacity="0.14" />
          <path d="M72 138c24-8 48 8 72 0s48 8 72 0 24 4 36 0" />
        </g>
      );
    case "rain":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round">
          <path d="M116 96h88a20 20 0 0 0 2-39.8A30 30 0 0 0 146 48a24 24 0 0 0-30 48Z" fill="currentColor" fillOpacity="0.16" />
          <path d="M126 110l-10 22M152 110l-10 22M178 110l-10 22M204 110l-10 22" />
        </g>
      );
    case "dining":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round">
          <path d="M104 116a56 56 0 0 1 112 0Z" fill="currentColor" fillOpacity="0.16" />
          <circle cx="160" cy="54" r="5" />
          <path d="M92 122h136M140 42c0-6 6-8 6-14M176 42c0-6 6-8 6-14" />
        </g>
      );
    case "health":
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
          <path d="M78 92h44l16-34 22 68 18-46 12 12h52" />
        </g>
      );
    default:
      return (
        <g fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
          <rect x="92" y="48" width="136" height="84" rx="12" fill="currentColor" fillOpacity="0.11" />
          <path d="M134 76l-18 14 18 14M186 76l18 14-18 14M166 70l-12 40" />
        </g>
      );
  }
}

export function ThumbnailArt({
  theme,
  title,
  compact = false,
}: {
  theme: IllustrationTheme;
  title: string;
  compact?: boolean;
}) {
  const [primary, secondary] = THEME_ACCENTS[theme] ?? THEME_ACCENTS.tech;
  const monogram = initialsOf(title);
  return (
    <svg
      className={`atlas-thumb-svg${compact ? " compact" : ""}`}
      data-theme={theme}
      viewBox="0 0 320 180"
      aria-hidden="true"
      focusable="false"
      style={
        {
          "--thumb-a": primary,
          "--thumb-b": secondary,
        } as React.CSSProperties
      }
    >
      <rect width="320" height="180" className="atlas-thumb-bg" />
      <circle cx="256" cy="34" r="96" className="atlas-thumb-glow" />
      <circle cx="54" cy="156" r="84" className="atlas-thumb-glow-alt" />
      <path d="M0 144h320M0 36h320M80 0v180M240 0v180" className="atlas-thumb-grid" />
      <g className="atlas-thumb-glyph">
        <SceneGlyph theme={theme} />
      </g>
      {monogram && !compact && (
        <g className="atlas-thumb-badge">
          <rect x="14" y="14" width="38" height="24" rx="6" />
          <text x="33" y="30" textAnchor="middle">
            {monogram}
          </text>
        </g>
      )}
    </svg>
  );
}
