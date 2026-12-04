# Clear websites

Two sites in one repository, an npm-workspaces + Turborepo monorepo in the pattern of `Deed3Labs/Protocol-Contracts`.

| App | Serves | Stack |
|---|---|---|
| `apps/coop` (`@clear-web/coop`) | the Clear co-op site | Next.js 15, React 19, Tailwind 4 |
| `apps/money` (`@clear-web/money`) | Clear Money | static HTML, CSS and JS, built by a dependency-free Node script |

| Package | Holds |
|---|---|
| `packages/site-config` (`@clear-web/site-config`) | origins, cross-site links, the shared footer legal line, the waitlist endpoint variable, analytics hosts, the apex's printed paths |
| `packages/brand` (`@clear-web/brand`) | the brand values both sites share, and a test that fails when either site's tokens drift from them |

`apps/coop/README.md` and `apps/money/README.md` cover each site.

```sh
npm install                # once, at the root: one package-lock.json for every app
npm run dev                # every app's dev server (coop on :8137, money on :8142)
npm run build:coop         # turbo run build --filter=@clear-web/coop
npm run build:money        # turbo run build --filter=@clear-web/money
npx turbo run typecheck lint test
```

Each app is its own Vercel project with its Root Directory set to the app's folder. `scripts/vercel-ignore.sh` is each project's Ignored Build Step: production always builds; a preview builds only for a pull request, and only when something that app is built from changed.
