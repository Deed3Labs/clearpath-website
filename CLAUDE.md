# CLAUDE.md

Two websites in one npm-workspaces + Turborepo monorepo, in the pattern of `Deed3Labs/Protocol-Contracts`.

## Layout

| Path | Package | What it is |
|---|---|---|
| `apps/coop` | `@clear-web/coop` | the co-op site: Next.js 15, React 19, Tailwind 4 |
| `apps/money` | `@clear-web/money` | Clear Money: static HTML/CSS/JS, built by `scripts/build.mjs` (Node, no dependencies) |
| `packages/site-config` | `@clear-web/site-config` | origins, cross-site links, the footer legal line, the waitlist variable, analytics hosts, the printed paths |
| `packages/brand` | `@clear-web/brand` | the brand values both sites share, and a test that fails when either site's tokens drift from them |
| `scripts/vercel-ignore.sh` | | every Vercel project's Ignored Build Step |
| `docs/cutover.md` | | the domain swap runbook |

One `package-lock.json` at the root. Install there: `npm install`.

## Vercel

Each app is its own Vercel project (team `deed3`). The Root Directory is the app's folder, and "Include files outside the root directory" is on.

| Project | Root Directory | Serves |
|---|---|---|
| `clearpath-website` | `apps/coop` | useclear.org + www today. coop.useclear.org after the cutover. It keeps the shop's env vars, Blob store, cron and Stripe secrets. |
| `clear-money` | `apps/money` | useclear.org + www after the cutover |

`docs/cutover.md` is the order of operations for the swap. Run it only on Kai's go.

`scripts/vercel-ignore.sh`: production always builds. A preview builds only for a pull request, and only when something the app is built from changed: its folder, the `packages/*` it depends on, or the root install files. So:
- push at the end of a phase, not after every commit;
- a branch's first push gets no preview until its PR exists;
- put `[skip preview]` in the commit message for docs-only pushes.

Previews are behind Vercel's login. Check one with `vercel curl <path> --deployment <url>`.

## The printed paths: never remove or shadow them

`/s`, `/_rw`, `/p`, `/r` and `/assets` on the apex are printed on receipts, Points and shop QR codes:
- `/s/<shop>` and `/_rw/*` go to rewards.useclear.org;
- `/p/<code>`, `/r/<code>` and `/assets/*` go to app.useclear.org.

They live in `@clear-web/site-config` (`PRINTED_PATHS`). Whichever project serves the apex rewrites them. Clear Money's static files are under `/static`, not `/assets`, for this reason.

## Running each site

```sh
npm run dev -w @clear-web/coop      # http://localhost:8137
npm run dev -w @clear-web/money     # http://localhost:8142 (builds, serves dist/ with clean URLs, rebuilds on change)
npm run build:coop
npm run build:money                 # set NEXT_PUBLIC_JOIN_ENDPOINT, or the waitlist form says it didn't send
npx turbo run typecheck lint test   # what CI runs, on what a PR affects; Node 22
```

## Rules

- **Don't run `apps/money/gen/*`.** The sections in `apps/money/site/sections/` are hand-edited past their generators. Running one overwrites its section and loses those edits.
- **`apps/money/vercel.json` is generated.** After adding or removing a route in the co-op site, run `node apps/money/scripts/vercel-config.mjs`. The money test fails until you do. It builds the apex's 301s to coop.useclear.org from the co-op app's routes.
- **`apps/money/scripts/build.mjs` reproduces the published `build.py` output byte for byte in reference mode.** Every deliberate difference is listed at the top of that file and in its test. Add to both when you add one.
- **No hard-coded `useclear.org` origins.** Read them from `@clear-web/site-config`. The exceptions:
  - tests;
  - the reference values in `apps/money/scripts/build.mjs`;
  - identifiers that only look like URLs: the shop token's `AUDIENCE 'useclear.org/shop'` and the events feed's `…@useclear.org` UIDs, which must never change;
  - copy that names the printed paths, such as "useclear.org/s/yourshop".
- **Shared brand values change in three places in one PR:** coop's tokens, money's `base.css`, and `packages/brand/tokens.css`. `packages/brand/README.md` lists what isn't shared on purpose.
- **Coop's build runs under Turbo's strict env mode.** A variable its build reads must be listed in `apps/coop/turbo.json`, or the build won't see it. Vercel's build log warns about project env vars missing from `turbo.json`; read it.
- `.gitignore` ignores `.env*`. `apps/coop/.env.example` is tracked, so edit it with `git add -f`.
