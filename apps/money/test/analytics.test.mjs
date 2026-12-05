// Umami on useclear.org (build change 6): the tracker loads only from the env, only on the live hosts,
// after the cleaner; and the cleaner keeps nothing of an address but its path and utm_ parameters.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import { PAGES, assemble, buildSite, tracker } from '../scripts/build.mjs';

const SRC = 'https://umami.example/script.js';
const ID = '0b6d1b2a-1f0e-4d43-9a39-bd2a4b8f5e11';
const FILES = Object.keys(PAGES);

test('the tracker is taken only as an https .js address and a uuid', () => {
  assert.deepEqual(tracker(SRC, ID), { src: SRC, id: ID });
  assert.deepEqual(tracker(` ${SRC} `, ` ${ID} `), { src: SRC, id: ID });
  assert.equal(tracker('http://umami.example/script.js', ID), null);
  assert.equal(tracker(`${SRC}?x=1`, ID), null);
  assert.equal(tracker('https://umami.example/script', ID), null);
  assert.equal(tracker(SRC, 'not-an-id'), null);
  assert.equal(tracker(undefined, ID), null);
  assert.equal(tracker(SRC, undefined), null);
});

for (const file of FILES) {
  test(`${file}: Umami loads after the cleaner, on useclear.org and www only, and only when asked`, () => {
    const plain = assemble(file);
    assert.doesNotMatch(plain, /umami|analytics\.js/i);
    const page = assemble(file, { analytics: { src: SRC, id: ID } });
    const head = page.slice(0, page.indexOf('</head>'));
    const cleaner = head.indexOf('<script src="js/analytics.js" defer></script>');
    const umami = head.indexOf(`<script src="${SRC}" data-website-id="${ID}" data-domains="useclear.org,www.useclear.org" data-exclude-hash="true" data-before-send="clearUmamiBeforeSend" defer></script>`);
    assert.ok(cleaner > 0 && umami > cleaner, 'the cleaner, then the tracker, both in the head');
    // nothing else changes
    assert.equal(page.replace(/<script src="js\/analytics\.js" defer><\/script>\n<script src="https:\/\/umami[^\n]*\n/, ''), plain);
  });
}

test('the build ships js/analytics.js and adds the tracker from the env; a malformed one fails it', () => {
  const out = fs.mkdtempSync(path.join(os.tmpdir(), 'money-'));
  try {
    buildSite({ env: { NEXT_PUBLIC_UMAMI_SRC: SRC, NEXT_PUBLIC_UMAMI_WEBSITE_ID: ID }, out, log: () => {} });
    assert.equal(fs.readFileSync(path.join(out, 'js/analytics.js'), 'utf8'), fs.readFileSync(new URL('../extra/js/analytics.js', import.meta.url), 'utf8'));
    for (const file of FILES) assert.match(fs.readFileSync(path.join(out, file), 'utf8'), new RegExp(`data-website-id="${ID}"`), file);
    buildSite({ env: {}, out, log: () => {} });
    for (const file of FILES) assert.doesNotMatch(fs.readFileSync(path.join(out, file), 'utf8'), /data-website-id/, file);
    assert.throws(() => buildSite({ env: { NEXT_PUBLIC_UMAMI_SRC: 'http://x.js', NEXT_PUBLIC_UMAMI_WEBSITE_ID: ID }, out, log: () => {} }), /NEXT_PUBLIC_UMAMI_SRC/);
    assert.throws(() => buildSite({ env: { NEXT_PUBLIC_UMAMI_SRC: SRC, NEXT_PUBLIC_UMAMI_WEBSITE_ID: '" onload="x' }, out, log: () => {} }), /NEXT_PUBLIC_UMAMI_WEBSITE_ID/);
  } finally {
    fs.rmSync(out, { recursive: true, force: true });
  }
});

/** js/analytics.js run against a stand-in page at `href`. */
function page(href = 'https://www.useclear.org/invite?ref=ABC123&utm_source=poster#top') {
  const listeners = {};
  const on = (k) => (type, fn) => ((listeners[`${k}:${type}`] ??= []).push(fn));
  const doc = { visibilityState: 'visible', addEventListener: on('document') };
  const sent = [];
  const win = { location: new URL(href), addEventListener: on('window'), URL, umami: { track: (e) => sent.push(e) } };
  vm.runInNewContext(fs.readFileSync(new URL('../extra/js/analytics.js', import.meta.url), 'utf8'), { window: win, document: doc, URL, Array });
  const fire = (k, type, e = {}) => (listeners[`${k}:${type}`] ?? []).forEach((fn) => fn(e));
  return { win, doc, sent, fire };
}

test('an address leaves without its hash or any parameter but utm_', () => {
  const { win } = page();
  const clean = win.clearUmamiCleanUrl;
  assert.equal(clean('https://www.useclear.org/invite?ref=ABC123&utm_source=poster#top'), 'https://www.useclear.org/invite?utm_source=poster');
  assert.equal(clean('/invite?invite=XYZ'), '/invite');
  assert.equal(clean('/?utm_campaign=spring&email=a@b.c'), '/?utm_campaign=spring');
  assert.equal(clean(''), '');
  const out = win.clearUmamiBeforeSend('event', { url: '/i?ref=1', referrer: 'https://instagram.com/p/x?igsh=abc', website: ID });
  assert.equal(JSON.stringify(out), JSON.stringify({ url: '/i', referrer: 'https://instagram.com/p/x', website: ID }));
});

test('Leave goes once per page view, as the page hides or closes', () => {
  const { doc, sent, fire } = page();
  doc.visibilityState = 'hidden';
  fire('document', 'visibilitychange');
  fire('window', 'pagehide');
  assert.deepEqual(sent, ['Leave']);
  fire('window', 'pageshow', { persisted: true });
  fire('window', 'pagehide');
  assert.deepEqual(sent, ['Leave', 'Leave']);
});
