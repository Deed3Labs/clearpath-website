// `npm run dev -w @clear-web/money`: build into dist/, serve it on :8142 with clean URLs (/card
// serves card.html, as Vercel's cleanUrls does), and rebuild when anything under site/ changes.
// No dependencies. Of vercel.json, only the waitlist share links (/w/<code>, /i/<code>) and the
// .html → clean redirect are emulated; the printed paths and the co-op redirects are not.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { DIST, SITE, buildSite } from './build.mjs';
import { SHARE_LINKS } from './vercel-config.mjs';

const PORT = Number(process.env.PORT || 8142);
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.woff2': 'font/woff2', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp' };

const build = () => {
  try {
    buildSite({ log: () => {} });
    console.log(`apps/money: built ${new Date().toLocaleTimeString()}`);
  } catch (e) {
    console.error(`apps/money: ${e.message}`);
  }
};
build();

let timer;
fs.watch(SITE, { recursive: true }, () => {
  clearTimeout(timer);
  timer = setTimeout(build, 120);
});

http
  .createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    for (const { source, destination } of SHARE_LINKS) {
      const m = url.pathname.match(new RegExp(`^${source.replace(':code', '([^/]+)')}$`));
      if (m) {
        const to = new URL(destination.replace(':code', encodeURIComponent(m[1])), url);
        for (const [k, v] of url.searchParams) to.searchParams.append(k, v);
        res.writeHead(307, { location: to.pathname + to.search }).end();
        return;
      }
    }
    if (url.pathname.endsWith('.html')) {
      res.writeHead(308, { location: url.pathname.replace(/(index)?\.html$/, '') + url.search }).end();
      return;
    }
    let rel = decodeURIComponent(url.pathname);
    if (rel.endsWith('/')) rel += 'index';
    const candidates = [rel, `${rel}.html`];
    const file = candidates.map((c) => path.join(DIST, path.normalize(c))).find((f) => f.startsWith(DIST) && fs.existsSync(f) && fs.statSync(f).isFile());
    if (!file) {
      res.writeHead(404, { 'content-type': 'text/plain' }).end('Not found');
      return;
    }
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream', 'cache-control': 'no-store' });
    fs.createReadStream(file).pipe(res);
  })
  .listen(PORT, () => console.log(`apps/money: http://localhost:${PORT}`));
