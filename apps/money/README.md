# Clear Money marketing site — `@clear-web/money`

The Clear Money site, served at useclear.org. Imported as published in the review artifact on 2026-12-03, and re-synced from the updated source on 2026-12-04.

## Layout

```
site/shell.html            page frame: <head>, header/nav, {{CSS}} {{JS}} {{MAIN}} {{FOOTER}}
site/sections/<id>.html    one file per section; sections/_<name>.html are shared parts (the waitlist form, the street art)
site/css/<id>.css          that section's styles; base.css and shell.css are shared
site/js/<id>.js            that section's script, if any
site/static/fonts          self-hosted woff2: Bricolage Grotesque, Instrument Sans, IBM Plex Mono
site/static/js             gsap.min.js, ScrollTrigger.min.js (3.15.1)
extra/js/analytics.js      ours, not the design source's (so a re-sync of site/ can't drop it): Umami's URL cleaner and Leave event, copied into dist/js/
scripts/build.mjs          assembles the pages into dist/; PAGES gives each page its sections, title, description, nav item and `extra`
                           (sections whose css/js it loads without their markup). `{{part:name}}` includes sections/_name.html.
scripts/dev.mjs            builds, serves dist/ on :8142 with clean URLs and the /w, /i share links, and rebuilds on change
scripts/vercel-config.mjs  writes vercel.json (see below)
test/                      node --test: the build against build.py's published output, and vercel.json against its generator
DESIGN.md, PAGE-BRIEF.md, CARD-BRIEF.md   design rules and copy facts. Read these before changing anything visual.
audit.py, shot.py          QA tools (Python + Playwright): overflow audit and section screenshots. Reference only: they
                           still point at the paths of the environment they were written in.
gen/                       Python generators for some drawings (Earn loop, street, partners, …). REFERENCE ONLY.
```

## Running it

```sh
npm run dev -w @clear-web/money     # http://localhost:8142
npm run build -w @clear-web/money   # dist/
npm test -w @clear-web/money
```

`scripts/build.mjs` is a port of the original `build.py` (in git history). `assemble(file, { reference: true })` reproduces `build.py`'s output byte for byte, and the test checks it against the hashes of the published review build (`test/reference-build.sha256.json`; the build itself is not committed). The site differs from that output only in these ways:

1. The static folder is `site/static`, not `site/assets`. On useclear.org, `/assets/*` is a printed path that belongs to the Clear app.
2. Links between the pages are clean (`/card`, not `card.html`), so a click isn't a redirect.
3. Each page has a canonical link on `https://useclear.org`, except `invite` and `joined`, which get `noindex` instead.
4. Each page sets `window.CLEAR_WAITLIST = { endpoint }` from `NEXT_PUBLIC_JOIN_ENDPOINT` at build time.
5. The footer's "The co-op" and Legal links are filled from `@clear-web/site-config`: coop.useclear.org, and the docs site's legal pages. The Help column gets a Docs link to the docs site above Sign in, which stays `#`.
6. With `NEXT_PUBLIC_UMAMI_SRC` and `NEXT_PUBLIC_UMAMI_WEBSITE_ID` set (Production in Vercel), each page loads `js/analytics.js` and then Umami's tracker, which counts on useclear.org and www only. The Command Center's Growth page reads the visits back. `js/analytics.js` strips every query parameter but `utm_` (an invite's `?ref=` never leaves) and sends `Leave` as a page closes, as the co-op site's tracker does. Without the two variables no page loads either; a malformed one fails the build.
7. The header starts in the tone of the page's first section (its hero's `data-head`), as `js/base.js` would set it. iOS 26 Safari takes the status bar's colour from the header as the page first shows; a header that only turned cobalt once the script ran left the bar paper.

`dist/` also gets `sitemap.xml`, without `invite` and `joined`, and `robots.txt`.

## Patches on top of the source

The design source arrives as a zip; `site/` is re-synced from it. These changes live in `site/` itself and have to be re-applied after every re-sync:

1. **`site/assets/` becomes `site/static/`.** Change the four references in `shell.html` and the five font URLs in `css/base.css`.
2. **The footer's `{{site:…}}` placeholders in `sections/footer.html`:**
   - the co-op column: `coop`, `coop-host`, `coop-housing`, `coop-shops`;
   - the Legal column: `terms`, `privacy`, `card-agreement`, `points-terms`;
   - the Help column: `help-docs`, before Sign in's `<li>` (the whole Docs item; reference mode fills it with nothing);
   - the legal line: `legal`.
3. **`js/base.js`: the hero waitlist forms.** These are the forms outside `[data-wl]`: `hero`, `cp-hero`, `rw-hero`, `er-hero`, `sf-hero` and `er-members`. They hand their email to the join section's form and submit it there, so `js/join.js` sends it. In the source they're a prototype mock that says "You're on the list" and sends nothing.
4. **`css/join.css`: `#joined [hidden] { display: none !important; }`.** Without it, the confirmation page shows the sample share link and the Share button in states that have no link.
5. **The header, for iOS 26 Safari's bars and the hairline:**
   - **`css/shell.css`:** the header's paper is opaque (`var(--paper)`) and it has no `backdrop-filter`. Safari 26 colours the status bar from a sticky header's `background-color`. It reads a blurred header as several colours and falls back to the page's paper.
   - **`css/shell.css` + `js/base.js`:** `.on-band` drops the hairline while the header is over any `[data-head]` section. Story's Earn step is `paper`, and showed it.
   - **`js/base.js`:** `<meta name="theme-color">` follows the header's tone. Older Safari and Chrome on Android read it.
6. **`css/story.css`: on phones and tablets the stage is `100svh` less 16px, `.st-in` is `100svh`, and the track takes the step's colour.** Safari 26 paints its address bar solid from a sticky or fixed element at the bottom edge, keeps that colour until the element leaves the page, and leaves the bar glass over the page otherwise, as on every other page. The edge it looks at is the top of the full-size bar, so the sticky stage stops 16px above the small viewport, and the track under it carries the step's colour (`:has(> .st-stage[data-on=…])`): the bar stays glass over the step's colour. At `100svh` (the source) or `100lvh` less 16px the stage reached the edge, and the bar stayed on the first step's green.
7. **`css/sf-traps.css`: `#sf-traps li p`, not `#sf-traps p`.** The source's rule sized the list's descriptions and caught the section's eyebrow too, so it showed at 19px instead of 11.5px.
8. **`css/story.css`: on phones and tablets `.st-in` has `overflow: clip`.** The phone runs off the visible bottom; clipped at `100svh`, it doesn't spill under Safari 26's address bar.
9. **`js/base.js`: the menu sheet retones the header, and the header leaves the page while the sheet is open.** Safari 26 keeps the status bar's colour from the sticky header until the header leaves the page, so the sheet opening over it changed nothing. The header is `display: none` while the sheet is open (a `padding-top` of its height keeps the page in place) and Safari samples the sheet's paper; closing brings it back in its section's tone and Safari samples it afresh. `theme-color` follows the same tones.

10. **`css/shell.css`: the menu sheet is opaque from its first frame, and on touch screens the header's colour changes at once.** Only the sheet's contents fade in (`.sheet > *`): Safari 26 takes a bar's colour from a fixed element at the edge as it appears, and skips one that starts transparent, so the status bar kept the section's colour under the open menu. Under `(hover: none), (max-width: 1023.98px)` the header has no `background-color` transition: Safari keeps the colour from when scrolling stops, and a fade still running then left the bar on the colour before.

11. **`js/joined.js`: the confirm link's two states.** The API's waitlist emails carry a link that confirms the address and redirects to `/joined?s=confirmed`, or `?s=confirm_invalid` for a link it doesn't recognise. A confirmed address is what lets a referral move its referrer up the line. Those two states win over a signup stored earlier in the same browser, so the page shows the confirmation rather than an old place in line.

12. **`sections/sf-where.html`: the "Covered by" badges.** The four badges are `{{site:badge-…}}` placeholders, filled by `scripts/build.mjs` (reference mode puts the source's back, so it still matches byte for byte). Spendable keeps "Held at a bank", Savings "Fully reserved", Earn "Co-op reserve" and Points "Toward a home". Spendable, Savings and Points are filled (the source's dark badge); Earn's stays outlined. The source had "Not FDIC insured", "Not insured" and "Not money", outlined, for the last three.

13. **`sections/sf-backed.html` + `sections/rw-ladder.html`: Repair assurance's line.** Both are `{{site:repair-…}}` placeholders, filled by `scripts/build.mjs`. The safety page says "Up to $1,000 a year for repairs." and the rewards ladder adds "paid straight to whoever does the work." The source had "Help with a repair at home." and "Help with a repair on the place you live." The amount is the governance parameter (Protocol-Contracts `docs/governance/parameters.md`).

`test/patches.test.mjs` fails until all thirteen are back.

## The waitlist

`js/join.js` owns the flow, and its header comment is the contract.
- **Request:** it posts `{ as: "member", email, invite?, ref?, source: "money", utm_* }` to `window.CLEAR_WAITLIST.endpoint`, the Clear API's join route (`POST /api/command/join`), the same variable as the co-op site's form.
- **Answer:** it stores the API's answer in sessionStorage and goes to `/joined`.
- **No endpoint:** with none set (a local build), it simulates the answers, so a production build without the variable fails.

## vercel.json is generated

Vercel reads `vercel.json` before the build, so it's generated by `node apps/money/scripts/vercel-config.mjs` and committed; the test fails when the two disagree. It holds:

- **The printed-path rewrites.** `/s`, `/_rw`, `/p`, `/r` and `/assets` on the apex are printed on receipts, Points and shop QR codes. Never remove or shadow them.
- **A 301 for every co-op path.** They go to the same path on `coop.useclear.org`, query string kept. The list is read from the co-op app's route table, its redirects and its public folders. After adding a route to the co-op site, re-run the script.
- **The waitlist's share links.** `/w/<code>` (a waitlister's) goes to `/invite?ref=<code>`, and `/i/<code>` (a member's invite) to `/invite?invite=<code>`. Both are 307s, separate from the printed paths.
- **A rewrite of `/api/shop/*` to the co-op site.** Stripe and Shippo calls to the old address keep working, POST bodies and signatures intact.

## Pages

| File | Sections |
|---|---|
| index.html | hero, marquee, story, save, owned, join, footer |
| card.html | cp-base, cp-hero, cp-order, cp-cycle, cp-cushion, cp-earn, cp-app, cp-partners, cp-faq, join, footer |
| rewards.html | cp-base, rw-hero, rw-rates, rw-path, rw-ladder, rw-home, rw-faq, join, footer |
| earn.html | cp-base, er-hero, er-how, er-vs, er-yours, er-risk, er-members, er-faq, join, footer |
| safety.html | ("How it works") cp-base, sf-hero, sf-where, sf-yours, sf-traps, sf-backed, sf-security, sf-faq, join, footer |
| help.html | ("FAQ") cp-base, hp-hero, hp-topics, hp-answers, hp-never, hp-talk, join, footer |
| invite.html | invite (+ join's css/js). Full screen; where `/w/<code>` (`?ref=`) and `/i/<code>` (`?invite=`) land. Served at `/invite`. |
| joined.html | joined (+ join's css/js). Full screen; the confirmation after any signup. Served at `/joined`. |

## Do not run gen/

The files in `site/sections/` are the source of truth. Several of them were edited by hand after they were generated:

- `gen/story.py` is known to be behind `sections/story.html`.
- The other generators may be behind as well.

Running a generator overwrites its section and loses those edits.

## Known gaps

- Everything is presented as live but invite-only. The Earn page shows no rates or APY anywhere, on purpose. The only percentages on it are the 70% (pool) and 90% (bonds) that count toward the spending limit.
