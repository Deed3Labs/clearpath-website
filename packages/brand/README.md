# `@clear-web/brand`

The brand values Clear's two websites share, and a test that keeps them shared.

Each site keeps its own token files under its own names:
- the co-op site: `apps/coop/lib/tokens.css` (Tailwind `@theme`) and `apps/coop/app/styles/system.css` (the ink band, the measure);
- Clear Money: `apps/money/site/css/base.css`.

Neither site imports this package, and nothing about either site's look changed when it was made. `tokens.css` lists the values the two have in common, under neutral `--clear-*` names. `test/drift.test.mjs` reads both sites' real files and fails when either moves a shared value. Change a shared value in both sites and here, in one pull request.

```sh
npm test -w @clear-web/brand
```

## What the two sites don't share (as of 2026-12-03)

These are left as they are on purpose. Resolving any of them would change how one of the sites looks, so each is a design decision, not a cleanup.

| | Clear Money | Co-op site |
|---|---|---|
| Ink at strength (70/50/28/13) | solid colours | the ink at that alpha. The same on paper, different on any other ground. |
| Side gutter | `--gutter: clamp(20px, 4vw, 56px)` | `--inset: clamp(16px, 4vw, 56px)` |
| Space between sections | `--section: clamp(104px, 12vw, 184px)` | `--sec: clamp(80px, 9vw, 144px)` |
| Only here | `--paper-3` #F2F4F1, `--ink-2` #1E2C27, `--ink-3` #2A3934, `--cobalt-tint` #C9D1EE, the `--t-*` type scale, `--r-object` 22px, the sticker and object shadows, `--dur` .9s | land #6B7F5C, land-ink #55654A, absent #9B2C22 (#E58C7F on ink), the dense scale `--d1…--d5`, `--hover` 200ms |
| Bricolage Grotesque | self-hosted, weight axis only (200–800) | `next/font/google`, weight + optical size (12–96) + width (75–100), with automatic optical sizing. Small Bricolage renders differently, so the font files can't be shared without changing one site. |
| Instrument Sans | three static weights, 400/500/600 | one variable font, 400–700 |
| IBM Plex Mono | 400 | 400 and 500 |
| The mark | an inline `<symbol>`: the C filled, no outline stroke, 336-unit viewBox | `components/marks/Logo.tsx` and `public/brand/*`: the C as a 4-unit outline (plus solid variants), 328-unit viewBox in the component |
| Favicon | a data-URI SVG with only the C and the node. **It leaves out the bar and the link ring, so it is not the whole mark.** | `app/icon.svg`, `favicon.ico`, `apple-icon.png`, a web manifest |

The fonts, the marks and the Carbon icon sprite (`#i-arrow`, `#ci-check`, `#ci-home`, …) stay with the site that uses them: only Clear Money uses the sprite and its font files, and only the co-op site uses the mark files.
