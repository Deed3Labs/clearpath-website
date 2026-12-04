# Clear websites

Two sites in one repository, an npm-workspaces + Turborepo monorepo in the pattern of `Deed3Labs/Protocol-Contracts`.

| App | Serves | Stack |
|---|---|---|
| `apps/coop` (`@clear-web/coop`) | the Clear co-op site | Next.js 15, React 19, Tailwind 4 |

`apps/coop/README.md` covers the co-op site itself.

```sh
npm install                # once, at the root: one package-lock.json for every app
npm run dev                # every app's dev server (coop on :8137)
npm run build:coop         # turbo run build --filter=@clear-web/coop
npx turbo run typecheck lint test
```

Each app is its own Vercel project with its Root Directory set to the app's folder. `scripts/vercel-ignore.sh` is each project's Ignored Build Step: production always builds; a preview builds only for a pull request, and only when something that app is built from changed.
