import React from "react";
import { SafeMarkdown } from "../blocks/SafeMarkdown";
import { t } from "../i18n";

/**
 * Agent text as Markdown. Raw HTML is never rendered and remote images are not fetched: an
 * image becomes its description, so a reply cannot make the page call a third party.
 */
export const Markdown = React.memo(function Markdown({ text }: { text: string }) {
  return (
    <div className="markdown">
      <SafeMarkdown
        renderLink={(href, children) =>
          href ? (
            <a href={href} target="_blank" rel="noreferrer">
              {children}
            </a>
          ) : (
            <span>{children}</span>
          )
        }
        renderImage={(alt) => (
          <span>
            [{t("Imagem")}: {alt || t("anexo")}]
          </span>
        )}
      >
        {text}
      </SafeMarkdown>
    </div>
  );
});
