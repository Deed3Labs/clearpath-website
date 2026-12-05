# Cutover: Clear Money on useclear.org, the co-op site on coop.useclear.org

The order of operations for the domain swap. **Run it only when Kai says go.** Each step names who does it. "Claude" steps can run with the Vercel CLI (logged in to team `deed3`); dashboard steps outside Vercel are Kai's.

Today:
- `clearpath-website` (Root Directory `apps/coop`) serves useclear.org and www.useclear.org. www is primary: the apex 308s to it.
- DNS for useclear.org is at Namecheap (`dns1/dns2.registrar-servers.com`), not at Vercel.

## Before the day

- [ ] Phase 6 checks pass on both previews. The `clear-money` project exists with `NEXT_PUBLIC_JOIN_ENDPOINT` set.
- [ ] The Phase 4 pull request (the co-op site's own hostnames) is reviewed and green, **but not merged**. Before the swap, useclear.org *is* the co-op site, so its canonical URLs, sitemap and "Clear Money" link would point at the wrong place.
- [ ] `rewards.useclear.org` serves `/s/<shop>` without a Vercel login. Today it redirects to Vercel's SSO page, so printed rewards QR codes hit a login wall. This is the rewards project's Deployment Protection setting, and it's independent of this swap.

## 1. Bring up coop.useclear.org (nothing moves yet)

1. **Kai, Namecheap:** add `CNAME coop → cname.vercel-dns.com`.
2. **Done 2026-12-04:** coop.useclear.org is attached to `clearpath-website` and its ownership is verified. Vercel issues the certificate once the CNAME resolves.
3. **Claude:** check `https://coop.useclear.org/`, `/shop`, `/join?as=shop&utm_source=poster` and `/api/shop/catalog` all serve. It's the same deployment as useclear.org.

## 2. Point the third parties at coop as well (still nothing moves)

| Who | Where | Change |
|---|---|---|
| Done 2026-12-04 | Railway, `Clear App` project, **dev** environment, `Protocol-Contracts` service (protocol-contracts-dev) | `SHOP_CONNECT_RETURN_ORIGINS=https://coop.useclear.org,https://www.useclear.org,https://useclear.org`. It was unset, which meant apex and www only. The shop sign-in runs against the dev API: merchant.useclear.org is pinned to `dev`, and production (`protocol-contracts-preview`) doesn't have the connect route while the production hold is on. Set it there too when production is released. |
| Claude, **after step 1** | Railway, the API the Command Center reads (dev and production) | `COMMAND_SHOP_CATALOG_URL=https://coop.useclear.org/api/shop/catalog` and `COMMAND_SITE_PHOTOS_URL=https://coop.useclear.org/api/shop/photos`. Not before coop.useclear.org serves, or the Command Center loses the catalog. |
| Kai | the waitlist endpoint | Production's API (`api.useclear.org`, since 2026-12-05) takes the co-op's join payload, and allows `https://coop.useclear.org`. The co-op's Join page posts there through `NEXT_PUBLIC_JOIN_API_ENDPOINT` (production: `https://api.useclear.org/api/command/join`; preview: `https://api-preview.useclear.org/api/command/join`). The events and directory forms send no name, which the route requires, so they stay on `NEXT_PUBLIC_JOIN_ENDPOINT` (Formspree). Clear Money sends only an email, which the route accepts only once the waitlist API work reaches `main`: until then it stays on Formspree, and its `NEXT_PUBLIC_JOIN_ENDPOINT` moves to the API after that. |
| Kai, **after step 1** | Stripe (live, and test if used) | **Edit the existing webhook endpoint's URL** to `https://coop.useclear.org/api/shop/webhook`. Don't add a second endpoint: the co-op site verifies one signing secret (`STRIPE_WEBHOOK_SECRET`), and a new endpoint gets a new secret. Editing the URL keeps the secret. Checkout's success/cancel URLs and image URLs come from the request's own origin, so they follow the site with no change. |
| — | Shippo | Nothing: Shippo never calls the site. Labels are bought from the Stripe webhook. |
| Kai | Umami | Add coop.useclear.org to the co-op site's website (or make it its own). Clear Money has no tracker until its values exist. |

## 3. Move the apex

**Claude**, the Vercel CLI or dashboard: move `useclear.org` and `www.useclear.org` from `clearpath-website` to `clear-money`. Vercel moves a domain within the team without a DNS change.

Keep **www as primary**, with the apex redirecting to www, as today.

The apex goes first because Clear Money serves the printed paths from the moment it holds the domain. Done the other way round, the co-op site would serve the apex for a few minutes without them.

## 4. Merge the Phase 4 pull request

**Claude**, on Kai's go. It switches the co-op site to its own hostname:
- `metadataBase`, the sitemap, robots and the events feed move to coop.useclear.org;
- the analytics hosts change;
- the printed-path rewrites leave its `next.config.ts` (the apex owns them now);
- it adds the "Clear Money" link.

Between steps 3 and 4, coop.useclear.org still names useclear.org in its canonical links, which is harmless for a few minutes.

4a. **Claude:** cut the rollback branch: `git switch -c cutover-rollback main && git revert --no-edit <Phase 4 commit(s)> && git push -u origin cutover-rollback`. Don't merge it.

## 5. Smoke test, straight away

| Check | Expect |
|---|---|
| `https://www.useclear.org/` | the Clear Money homepage |
| `https://useclear.org/` | 308 → www |
| `/card`, `/rewards`, `/earn`, `/safety`, `/help` | 200 |
| `/s/<a real shop>`, `/p/<a real code>`, `/r/<a real code>` | the same response as `rewards.useclear.org/s/…` and `app.useclear.org/p/…` give directly |
| `/join?as=shop&utm_source=poster` | 301 → `https://coop.useclear.org/join?as=shop&utm_source=poster` |
| `/how`, `/shop/logo-tee`, `/events/calendar.ics` | 301 → the same path on coop |
| `POST /api/shop/webhook` (Stripe dashboard → "Send test webhook" to the *old* URL, if Stripe still has one) | 200 from coop through the rewrite |
| the waitlist form on www | "You're on the list" and a Formspree entry with `source: money` |

## 6. After the swap

- **Kai, Search Console:** add the `coop.useclear.org` property. Submit `https://coop.useclear.org/sitemap.xml` and `https://www.useclear.org/sitemap.xml`.
- **After a week of clean webhook logs:** set `SHOP_CONNECT_RETURN_ORIGINS` to coop only.
- **Keep the apex's `/api/shop/*` rewrite for at least 90 days**, then remove it in a pull request (`apps/money/scripts/vercel-config.mjs`).

## Rollback

1. Move `useclear.org` and `www.useclear.org` back to `clearpath-website`.
2. Merge `cutover-rollback` (if step 4 ran). This restores the co-op site's printed-path rewrites and its apex hostnames. Production rebuilds. If only step 3 ran, the co-op site never lost them; step 1 of the rollback is enough.
3. Leave coop.useclear.org attached: it does no harm, and the third-party changes in step 2 stay valid.
