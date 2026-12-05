import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ORIGINS, LINKS, ANALYTICS_HOSTS, PRINTED_PATHS, host, JOIN_ENDPOINT_ENV } from '../index.js';

test('every origin is https, a bare origin, with no trailing slash', () => {
  for (const [k, o] of Object.entries(ORIGINS)) assert.equal(new URL(o).origin, o, k);
});

test('cross-site links go to the other site', () => {
  for (const k of ['coop', 'housing', 'shops']) assert.ok(LINKS.money[k].startsWith(ORIGINS.coop), k);
  for (const k of ['terms', 'privacy', 'cardAgreement', 'pointsTerms']) assert.ok(LINKS.money[k].startsWith(`${ORIGINS.docs}/`), k);
  assert.equal(LINKS.money.docs, ORIGINS.docs);
  assert.equal(LINKS.coop.clearMoney, ORIGINS.apex);
});

test('analytics hosts are the two sites, apart', () => {
  assert.deepEqual([...ANALYTICS_HOSTS.coop], ['coop.useclear.org']);
  assert.deepEqual([...ANALYTICS_HOSTS.money], ['useclear.org', 'www.useclear.org']);
  assert.equal(host(ORIGINS.coop), 'coop.useclear.org');
});

test('the printed paths are the five on the apex, each to the app that serves it', () => {
  assert.deepEqual(PRINTED_PATHS.map((p) => p.source), ['/s/:path*', '/_rw/:path*', '/p/:path*', '/r/:path*', '/assets/:path*']);
  for (const p of PRINTED_PATHS) assert.equal(p.destination, `${p.source.startsWith('/s') || p.source.startsWith('/_rw') ? ORIGINS.rewards : ORIGINS.app}${p.source}`);
});

test('the waitlist variable is the one the co-op form reads', () => {
  assert.equal(JOIN_ENDPOINT_ENV, 'NEXT_PUBLIC_JOIN_ENDPOINT');
});

test('everything is frozen', () => {
  assert.throws(() => { 'use strict'; ORIGINS.apex = 'x'; });
  assert.throws(() => { 'use strict'; PRINTED_PATHS[0].source = 'x'; });
});
