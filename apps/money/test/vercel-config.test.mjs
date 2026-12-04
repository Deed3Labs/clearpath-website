// The committed vercel.json is what scripts/vercel-config.mjs makes of the co-op app today.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { OWN, PRINTED, render, vercelConfig } from '../scripts/vercel-config.mjs';

const committed = fs.readFileSync(new URL('../vercel.json', import.meta.url), 'utf8');
const config = vercelConfig();
/* path-to-regexp's :path* also matches the bare folder; :path+ needs at least one segment */
const matches = (source, p) => new RegExp(`^${source.replace(/\/:path\+$/, '/.+').replace(/\/:path\*$/, '(/.*)?')}$`).test(p);

test('vercel.json is up to date (run: node apps/money/scripts/vercel-config.mjs)', () => {
  assert.equal(committed, render());
});

test('the printed paths are this site\'s, from @clear-web/site-config, and the co-op site no longer proxies them', () => {
  // the co-op site (coop.useclear.org) no longer proxies them: the apex is this site's
  const next = fs.readFileSync(new URL('../../coop/next.config.ts', import.meta.url), 'utf8');
  assert.doesNotMatch(next, /rewrites\s*\(/);
  assert.deepEqual(
    config.rewrites.filter((r) => !r.source.startsWith('/api/')).map((r) => [r.source, r.destination]),
    [
      ['/s/:path*', 'https://rewards.useclear.org/s/:path*'],
      ['/_rw/:path*', 'https://rewards.useclear.org/_rw/:path*'],
      ['/p/:path*', 'https://app.useclear.org/p/:path*'],
      ['/r/:path*', 'https://app.useclear.org/r/:path*'],
      ['/assets/:path*', 'https://app.useclear.org/assets/:path*'],
    ],
  );
  assert.deepEqual(PRINTED.map(([s]) => s), ['/s/:path*', '/_rw/:path*', '/p/:path*', '/r/:path*', '/assets/:path*']);
});

test("no redirect takes one of this site's pages or a printed path", () => {
  for (const r of config.redirects) {
    for (const own of [...OWN, '/s/x', '/p/x', '/r/x', '/_rw/x', '/assets/x']) assert.ok(!matches(r.source, own), `${r.source} catches ${own}`);
  }
});

test('the co-op paths move to coop.useclear.org, 301, same path', () => {
  const to = (p) => config.redirects.find((r) => matches(r.source, p));
  for (const p of ['/coop', '/how', '/capital', '/capital.html', '/clearcapital', '/clearcapital.html', '/contribute', '/housing', '/directory', '/directory/mi-casa', '/events', '/events/calendar.ics', '/shop', '/shop/logo-tee', '/shops', '/shops/tools', '/style', '/join', '/brand/clear-mark-ink.svg', '/card/fallback.webp']) {
    const r = to(p);
    assert.ok(r, `${p} has no redirect`);
    assert.equal(r.statusCode, 301, p);
    assert.match(r.destination, /^https:\/\/coop\.useclear\.org\//, p);
  }
});

test('/api/shop/* is rewritten to the co-op site, not redirected', () => {
  assert.deepEqual(config.rewrites.at(-1), { source: '/api/shop/:path*', destination: 'https://coop.useclear.org/api/shop/:path*' });
  assert.ok(!config.redirects.some((r) => r.source.startsWith('/api')));
});

test('the waitlist share links go to the invite page, kept apart from the printed paths', () => {
  const r = (s) => config.redirects.find((x) => x.source === s);
  assert.deepEqual(r('/w/:code'), { source: '/w/:code', destination: '/invite?ref=:code', statusCode: 307 });
  assert.deepEqual(r('/i/:code'), { source: '/i/:code', destination: '/invite?invite=:code', statusCode: 307 });
  assert.ok(!config.rewrites.some((x) => /^\/(w|i|invite|joined)\b/.test(x.source)));
  for (const p of ['/invite', '/joined', '/w/ABC', '/i/7KQ2M-RX4PA']) assert.ok(!config.redirects.some((x) => x.destination.startsWith('https://coop.') && matches(x.source, p)), p);
});
