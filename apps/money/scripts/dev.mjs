// `npm run dev -w @clear-web/money`: build into dist/, serve it on :8142 with clean URLs (/card
// serves card.html, as Vercel's cleanUrls does), and rebuild when anything under site/ changes.
// No dependencies. The apex's rewrites and redirects (vercel.json) are not emulated here.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { DIST, SITE, buildSite } from './build.mjs';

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
