// The patches this repo keeps on top of the design source (README, "Patches on top of the
// source"). A re-sync from a new zip overwrites site/; this fails until they're back.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const read = (p) => fs.readFileSync(new URL(`../site/${p}`, import.meta.url), 'utf8');

test('1. the static folder is static/, and nothing points into assets/', () => {
  assert.ok(fs.existsSync(new URL('../site/static/fonts/bricolage.woff2', import.meta.url)));
  assert.ok(!fs.existsSync(new URL('../site/assets', import.meta.url)));
  assert.doesNotMatch(read('shell.html') + read('css/base.css'), /assets\//);
});

test('2. the footer links come from site-config', () => {
  const f = read('sections/footer.html');
  for (const k of ['coop', 'coop-host', 'coop-housing', 'coop-shops', 'terms', 'privacy', 'card-agreement', 'points-terms', 'help-docs', 'legal']) assert.ok(f.includes(`{{site:${k}}}`), k);
});

test('3. the hero waitlist forms hand their email to the join section instead of faking a success', () => {
  const b = read('js/base.js');
  assert.match(b, /main\.requestSubmit\(\)/);
  assert.doesNotMatch(b, /note\.textContent = "You're on the list/);
});

test("4. the confirmation page hides what it marks [hidden]", () => {
  assert.match(read('css/join.css'), /#joined \[hidden\] \{ display: none !important; \}/);
});

test("5. the header is opaque with no backdrop-filter, drops its hairline over a band, and drives theme-color", () => {
  const shell = read('css/shell.css');
  assert.match(shell, /--hd-bg: var\(--paper\);/);
  assert.doesNotMatch(shell.replace(/\/\*[^]*?\*\//g, ""), /\.site-head \{[^}]*backdrop-filter/);
  assert.match(shell, /\.site-head\.on-band \{ border-bottom-color: transparent; \}/);
  const b = read('js/base.js');
  assert.match(b, /head\.classList\.toggle\('on-band', band\)/);
  assert.match(b, /theme\.content = c/);
});

test("6. the story stage's colour runs under the address bar on phones", () => {
  const s = read('css/story.css');
  assert.match(s, /#story \.st-stage \{ height: 100vh; height: 100lvh; \}/);
  assert.match(s, /#story \.st-in \{ height: 100vh; height: 100svh; \}/);
});

test("7. sf-traps' description size stays off the section's eyebrow", () => {
  const s = read('css/sf-traps.css');
  assert.match(s, /^#sf-traps li p \{/m);
  assert.doesNotMatch(s, /^#sf-traps p \{/m);
});

test("8. on phones the story's phone stops at the visible bottom, so only the step's colour is under the address bar", () => {
  const s = read('css/story.css');
  const phones = s.slice(s.indexOf('@media (max-width: 1023.98px) {'));
  assert.match(phones, /#story \.st-in \{ overflow: clip; \}/);
});

test('9. the header (and theme-color) takes the menu sheet\'s paper while it is open', () => {
  const b = read('js/base.js');
  const menu = b.slice(b.indexOf('const set = (open) =>'), b.indexOf("openBtn.addEventListener('click'"));
  assert.match(menu, /document\.dispatchEvent\(new Event\('head:retone'\)\)/);
  assert.match(b, /if \(!sheet \|\| sheet\.hidden\) for \(const el of toned\(\)\)/);
  assert.match(read('css/shell.css'), /\.sheet \{[^}]*background: var\(--paper\)/);
});
