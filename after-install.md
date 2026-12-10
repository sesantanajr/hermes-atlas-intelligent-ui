# Atlas Intelligent UI 1.4.0

Canvases interativos completos (77 blocos validados: curadorias com pôsteres `2:3` automáticos, tabelas integrais sem cortes, gráficos com mira ao vivo, formulários, Gantt, Kanban, matrizes e orçamentos) nas respostas do Hermes Agent `v1.0+` e do Atlas UI, com 100% dos recursos ativos por padrão. / Full interactive round-trip canvases (77 validated blocks, 100% features active by default) in Hermes Agent `v1.0+` and Atlas UI replies.

1. Ligue o plugin, se ainda não ligou / Enable it if you have not yet:
   `hermes plugins enable atlas-intelligent-ui`
2. Múltiplos perfis? Instale em cada perfil sem usar symlinks / Multiple profiles? Install per profile (never symlink `plugins/`):
   `hermes -p <perfil> plugins install sesantanajr/hermes-atlas-intelligent-ui --enable`
3. Hermes Desktop ou Webapp: em **Capacidades → Plugins**, ligue as chaves **Agente** e
   **Desktop** do Atlas Intelligent UI. / In **Capabilities → Plugins**, turn on both switches.
4. Dashboard web: recarregue a página para ver a aba **Atlas**. / Reload to see the **Atlas** tab.
5. Confira as 14 verificações / Run all 14 checks: `hermes atlas doctor --live`

Tinha a 1.0 (`hermes-atlas`)? / Had 1.0 (`hermes-atlas`)? `hermes plugins remove hermes-atlas`,
depois / then `hermes atlas migrate`: seus canvases vêm junto / your canvases come along.

Experimente / Try:
- “Melhores filmes já lançados em 2026 com ranking completo e destaques recomendados.”
- “Monte um painel do projeto com cronograma, custos e riscos.”

Opções / Settings: `hermes plugins config atlas-intelligent-ui` ·
Documentação / Docs: https://github.com/sesantanajr/hermes-atlas-intelligent-ui · Wiki: https://github.com/sesantanajr/hermes-atlas-intelligent-ui/wiki
