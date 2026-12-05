# `@clear-web/site-config`

Shared config for Clear's two websites. It's plain JavaScript (`index.js`) with type declarations (`index.d.ts`), so the co-op site (Next.js) and the Clear Money build (Node, no dependencies) both read it as it is.

| Export | What it is | Read by |
|---|---|---|
| `ORIGINS` | apex, coop, app, rewards, merchant, docs, pay, demo | coop: `next.config.ts`, `content/nav.ts`, `content/footer.ts`, `lib/shop/shopAccount.ts`. Money: `scripts/build.mjs`, `scripts/vercel-config.mjs` |
| `LINKS` | cross-site links: the money footer's "The co-op" column to coop and its Legal column to the docs site; coop's "Clear Money" to the apex | money footer (`{{site:…}}` placeholders); coop's link arrives with the domain swap |
| `LEGAL_LINE` | "Clear is a member-owned cooperative, not a bank." | money footer |
| `JOIN_ENDPOINT_ENV` | `NEXT_PUBLIC_JOIN_ENDPOINT`, the waitlist endpoint both sites post to (meant to be the Clear API's join route; a Formspree form in Vercel today) | money build (as `window.CLEAR_WAITLIST`) |
| `ANALYTICS_HOSTS` | the hosts Umami counts on, per site | coop: `components/analytics/Analytics.tsx`. Money: `scripts/build.mjs` (the tracker's `data-domains`) |
| `PRINTED_PATHS` | `/s`, `/_rw`, `/p`, `/r`, `/assets` on the apex, and where they go. They're printed on receipts, Points and shop QR codes: never remove or shadow them. | money `vercel.json` |

```sh
npm test -w @clear-web/site-config
```
