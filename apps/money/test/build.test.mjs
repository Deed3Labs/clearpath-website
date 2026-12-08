// node --test test/*.test.mjs — the Node build against build.py's published output.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PAGES, ORIGIN, assemble, buildSite, pagePath } from '../scripts/build.mjs';

const sha = (s) => createHash('sha256').update(s).digest('hex');
const REFERENCE = JSON.parse(fs.readFileSync(new URL('./reference-build.sha256.json', import.meta.url), 'utf8'));
const FILES = Object.keys(PAGES);
/** Each page's hero tone, the header's from the first paint (change 7); the home page's hero has none. */
const TONE = { 'card.html': 'cobalt', 'rewards.html': 'amber', 'earn.html': 'green', 'safety.html': 'ink', 'help.html': 'cobalt', 'joined.html': 'paper', 'invite.html': 'paper' };

test('the pages are the ones the review build published', () => {
  assert.deepEqual([...FILES].sort(), Object.keys(REFERENCE).filter((k) => k !== '_').sort());
});

for (const file of FILES) {
  test(`${file}: reference mode is build.py's output, byte for byte`, () => {
    assert.equal(sha(assemble(file, { reference: true })), REFERENCE[file]);
  });

  test(`${file}: the site differs from it only by the intended changes`, () => {
    const names = FILES.map((f) => f.replace(/\.html$/, '')).join('|');
    const head = PAGES[file].noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${ORIGIN}${pagePath(file)}">`;
    const endpoint = 'https://api.example/api/command/join';
    const expected = assemble(file, { reference: true })
      .split('"assets/').join('"static/')
      // the footer's "The co-op" column now links the co-op site
      .replace('<a href="https://useclear.org">useclear.org<', '<a href="https://coop.useclear.org">coop.useclear.org<')
      .replace('<a href="#">Housing<', '<a href="https://coop.useclear.org/housing">Housing<')
      .replace('<a href="#">For shops<', '<a href="https://coop.useclear.org/shops">For shops<')
      // the Legal column links the docs site
      .replace('<a href="#">Terms<', '<a href="https://docs.useclear.org/legal/terms">Terms<')
      .replace('<a href="#">Privacy<', '<a href="https://docs.useclear.org/legal/privacy">Privacy<')
      .replace('<a href="#">Card agreement<', '<a href="https://docs.useclear.org/legal/card-agreement">Card agreement<')
      .replace('<a href="#">Points terms<', '<a href="https://docs.useclear.org/legal/points-terms">Points terms<')
      // the Help column gets Docs, above Sign in
      .replace('<li><a href="#">Sign in<', '<li><a href="https://docs.useclear.org">Docs<svg class="lk-arr" viewBox="0 0 14 10" aria-hidden="true"><use href="#i-arrow"/></svg></a></li><li><a href="#">Sign in<')
      .replace(new RegExp(`href="(${names})\\.html(#[^"]*)?"`, 'g'), (_, n, h = '') => `href="${pagePath(`${n}.html`)}${h}"`)
      .replace(/(<meta name="description" content="[^"]*">)/, (m) => `${m}\n${head}`)
      // the safety page's "Covered by" badges (patch 12)
            .replace('<span class="sw-b no">Not FDIC insured</span>', '<span class="sw-b">Fully reserved</span>')
      .replace('<span class="sw-b no">Not insured</span>', '<span class="sw-b no">Co-op reserve</span>')
      .replace('<span class="sw-b no">Not money</span>', '<span class="sw-b">Toward a home</span>')
      // Repair assurance's line (patch 13)
      .replace('<p>Help with a repair at home.</p>', '<p>Up to $$1,000 a year for repairs.</p>')
      .replace('<p>Help with a repair on the place you live.</p>', '<p>Up to $$1,000 a year for repairs, paid straight to whoever does the work.</p>')
      // the header starts in its hero's tone (change 7)
      .replace('<header class="site-head">', TONE[file] ? `<header class="site-head" data-tone="${TONE[file]}">` : '<header class="site-head">');
    assert.equal(assemble(file), expected);
    // and with an endpoint, the one line js/join.js reads
    assert.equal(assemble(file, { endpoint }), expected.replace('</head>', `<script>window.CLEAR_WAITLIST = {"endpoint":"${endpoint}"};</script>\n</head>`));
  });
}

test('no page links to another by its .html name, or into assets/, and no placeholder is left', () => {
  for (const file of FILES) {
    const page = assemble(file);
    assert.doesNotMatch(page, /\{\{/, file);
    assert.doesNotMatch(page, /href="https:\/\/useclear\.org"/, file);
    if (PAGES[file].order.includes('footer')) assert.match(page, /Clear is a member-owned cooperative, not a bank\. Accounts/, file);
    assert.doesNotMatch(page, /href="[a-z]+\.html/, file);
    assert.doesNotMatch(page, /"(\.\.\/)?assets\//, file);
    assert.equal(page.match(/<link rel="canonical"/g)?.length ?? 0, PAGES[file].noindex ? 0 : 1, file);
    assert.equal(page.match(/<meta name="robots" content="noindex">/g)?.length ?? 0, PAGES[file].noindex ? 1 : 0, file);
    assert.doesNotMatch(page, /CLEAR_WAITLIST =/, `${file}: no endpoint, no config`);
  }
});

test('the build writes the pages, the static files, the endpoint, a sitemap and robots.txt', () => {
  const out = fs.mkdtempSync(path.join(os.tmpdir(), 'money-'));
  try {
    buildSite({ env: { NEXT_PUBLIC_JOIN_ENDPOINT: 'https://api.example/api/command/join' }, out, log: () => {} });
    for (const file of FILES) assert.ok(fs.existsSync(path.join(out, file)), file);
    for (const f of ['static/fonts/bricolage.woff2', 'static/js/gsap.min.js', 'css/base.css', 'js/join.js']) assert.ok(fs.existsSync(path.join(out, f)), f);
    assert.ok(!fs.existsSync(path.join(out, 'assets')));
    assert.match(fs.readFileSync(path.join(out, 'css/base.css'), 'utf8'), /url\("\.\.\/static\/fonts\/bricolage\.woff2"\)/);
    // js/join.js ships as the source wrote it; the endpoint is in each page
    assert.equal(fs.readFileSync(path.join(out, 'js/join.js'), 'utf8'), fs.readFileSync(new URL('../site/js/join.js', import.meta.url), 'utf8'));
    for (const file of FILES) assert.match(fs.readFileSync(path.join(out, file), 'utf8'), /<script>window\.CLEAR_WAITLIST = \{"endpoint":"https:\/\/api\.example\/api\/command\/join"\};<\/script>/, file);
    const sitemap = fs.readFileSync(path.join(out, 'sitemap.xml'), 'utf8');
    for (const p of ['/', '/card', '/rewards', '/earn', '/safety', '/help']) assert.match(sitemap, new RegExp(`<loc>${ORIGIN}${p}</loc>`));
    assert.doesNotMatch(sitemap, /\.html|\/invite|\/joined/);
    assert.match(fs.readFileSync(path.join(out, 'robots.txt'), 'utf8'), new RegExp(`Sitemap: ${ORIGIN}/sitemap.xml`));
  } finally {
    fs.rmSync(out, { recursive: true, force: true });
  }
});

test('a production build without the waitlist endpoint fails rather than shipping a simulated form', () => {
  const out = fs.mkdtempSync(path.join(os.tmpdir(), 'money-'));
  try {
    assert.throws(() => buildSite({ env: { VERCEL_ENV: 'production' }, out, log: () => {} }), /NEXT_PUBLIC_JOIN_ENDPOINT/);
    assert.throws(() => buildSite({ env: { NEXT_PUBLIC_JOIN_ENDPOINT: 'http://x" onload="y' }, out, log: () => {} }), /https URL/);
  } finally {
    fs.rmSync(out, { recursive: true, force: true });
  }
});
