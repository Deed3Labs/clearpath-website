// apps/money/vercel.json, generated: `node apps/money/scripts/vercel-config.mjs` writes it, and
// test/vercel-config.test.mjs fails when the committed file and this disagree.
//
// Vercel reads vercel.json before the build runs, so it can't be generated at build time; it's
// generated here and committed instead. What it holds:
//   - the printed-path rewrites. /s, /_rw, /p, /r and /assets on the apex are printed on receipts,
//     Points and shop QR codes: they must keep working forever. Same origins as the co-op site's
//     next.config.ts had them.
//   - a 301 for every co-op path, to the same path on coop.useclear.org with its query string,
//     read from the co-op app's route table, its redirects and its public folders so the list
//     can't drift from the site it points to.
//   - the waitlist's share links: /w/<code> (a waitlister's) to /invite?ref=<code>, and
//     /i/<code> (a member's invite) to /invite?invite=<code>. Temporary (307): they're links people
//     share, not addresses that moved. Separate from the printed paths.
//   - a rewrite (not a redirect: POST bodies and the Stripe signature must survive) of
//     /api/shop/* to the co-op site, so Stripe and Shippo calls to the old address keep working.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ORIGINS as SITE_ORIGINS, PRINTED_PATHS } from '@clear-web/site-config';
import { APP, PAGES, pagePath } from './build.mjs';

const COOP_APP = path.resolve(APP, '..', 'coop');
export const ORIGINS = SITE_ORIGINS;

/* The waitlist's share links, to the invite page with the code as it expects it. */
export const SHARE_LINKS = [
  { source: '/w/:code', destination: '/invite?ref=:code', statusCode: 307 },
  { source: '/i/:code', destination: '/invite?invite=:code', statusCode: 307 },
];
/* Paths this site serves itself. A co-op redirect may never take one of them. */
export const OWN = [...Object.keys(PAGES).map(pagePath), '/w', '/i', '/css', '/js', '/static', '/sitemap.xml', '/robots.txt'];
/* The printed paths and where they go, from @clear-web/site-config. */
export const PRINTED = PRINTED_PATHS.map((p) => [p.source, p.destination]);
const PRINTED_ROOTS = PRINTED.map(([s]) => s.split('/')[1]);

/* Every co-op path on the apex, from the co-op app itself. */
export function coopPaths() {
  const app = path.join(COOP_APP, 'app');
  const routes = (dir) => fs.readdirSync(dir, { recursive: true }).filter((f) => /(^|\/)(page\.tsx|route\.ts)$/.test(f));
  const out = [];
  for (const seg of fs.readdirSync(app).sort()) {
    const dir = path.join(app, seg);
    // _private folders, (groups), the API (rewritten below) and files are not pages of their own
    if (!fs.statSync(dir).isDirectory() || /^[_(]/.test(seg) || seg === 'api') continue;
    const found = routes(dir);
    if (!found.length) continue;
    out.push({ path: `/${seg}`, deep: found.some((f) => f.includes('/')) });
  }
  // the co-op site's own redirects (old static-site addresses); /index.html is this site's
  const config = fs.readFileSync(path.join(COOP_APP, 'next.config.ts'), 'utf8');
  const redirects = config.slice(config.indexOf('async redirects'));
  for (const [, source] of redirects.matchAll(/source:\s*'([^']+)'/g)) {
    if (source === '/index.html' || out.some((r) => r.deep && source.startsWith(`${r.path}/`))) continue;
    out.push({ path: source, deep: false });
  }
  // public folders and files a link might name: brand marks, the old homepage's card textures
  for (const name of fs.readdirSync(path.join(COOP_APP, 'public')).sort()) {
    if (PRINTED_ROOTS.includes(name) || out.some((r) => r.path === `/${name}`)) continue;
    const isDir = fs.statSync(path.join(COOP_APP, 'public', name)).isDirectory();
    out.push({ path: `/${name}`, deep: isDir, filesOnly: isDir });
  }
  for (const r of out) {
    if (OWN.includes(r.path) && !r.filesOnly) throw new Error(`co-op path ${r.path} would shadow this site's own ${r.path}`);
    if (PRINTED_ROOTS.includes(r.path.slice(1))) throw new Error(`co-op path ${r.path} would shadow a printed path`);
  }
  return out;
}

export function vercelConfig() {
  const redirects = [...SHARE_LINKS];
  for (const r of coopPaths()) {
    // /card is this site's page; the co-op's /card/* files still move
    if (!r.filesOnly) redirects.push({ source: r.path, destination: `${ORIGINS.coop}${r.path}`, statusCode: 301 });
    // :path+ (one or more segments), not :path*, which also matches the bare folder: /card/:path*
    // would send this site's own /card to the co-op
    if (r.deep) redirects.push({ source: `${r.path}/:path+`, destination: `${ORIGINS.coop}${r.path}/:path+`, statusCode: 301 });
  }
  return {
    $schema: 'https://openapi.vercel.sh/vercel.json',
    framework: null,
    installCommand: 'cd ../.. && npm install --workspace=@clear-web/money --include-workspace-root --no-audit --no-fund',
    buildCommand: 'cd ../.. && npx turbo run build --filter=@clear-web/money',
    outputDirectory: 'dist',
    ignoreCommand: 'bash ../../scripts/vercel-ignore.sh apps/money',
    cleanUrls: true,
    trailingSlash: false,
    headers: [
      { source: '/static/(.*)', headers: [{ key: 'Cache-Control', value: 'public, max-age=604800' }] },
      { source: '/(css|js)/(.*)', headers: [{ key: 'Cache-Control', value: 'public, max-age=3600' }] },
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ],
    redirects,
    rewrites: [...PRINTED.map(([source, destination]) => ({ source, destination })), { source: '/api/shop/:path*', destination: `${ORIGINS.coop}/api/shop/:path*` }],
  };
}

export const render = () => `${JSON.stringify(vercelConfig(), null, 2)}\n`;

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  fs.writeFileSync(path.join(APP, 'vercel.json'), render());
  console.log('apps/money: wrote vercel.json');
}
