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

test("6. the story stage stops short of the bottom edge on phones, and the track under it takes the step's colour", () => {
  const s = read('css/story.css');
  const phones = s.slice(s.indexOf('@media (max-width: 1023.98px) {'));
  assert.match(phones, /#story \.st-stage \{ height: calc\(100vh - 16px\); height: calc\(100svh - 16px\); \}/);
  assert.match(phones, /#story \.st-in \{ height: 100vh; height: 100svh; \}/);
  for (const k of ['save', 'spend', 'clear', 'rewards']) assert.match(phones, new RegExp(`#story \\.st-track:has\\(> \\.st-stage\\[data-on="${k}"\\]\\) \\{ background: var\\(--c-${k}\\); \\}`), k);
});

test("7. sf-traps' description size stays off the section's eyebrow", () => {
  const s = read('css/sf-traps.css');
  assert.match(s, /^#sf-traps li p \{/m);
  assert.doesNotMatch(s, /^#sf-traps p \{/m);
});

test("8. on phones the story's phone stops at the visible bottom", () => {
  const s = read('css/story.css');
  const phones = s.slice(s.indexOf('@media (max-width: 1023.98px) {'));
  assert.match(phones, /#story \.st-in \{ overflow: clip; \}/);
});

test('9. the header (and theme-color) takes the menu sheet\'s paper while it is open', () => {
  const b = read('js/base.js');
  const menu = b.slice(b.indexOf('const set = (open) =>'), b.indexOf("openBtn.addEventListener('click'"));
  assert.match(menu, /document\.dispatchEvent\(new Event\('head:retone'\)\)/);
  assert.match(b, /if \(!sheet \|\| sheet\.hidden\) for \(const el of toned\(\)\)/);
  // the header leaves the page while the sheet is open, so Safari samples the sheet, and the header again after
  assert.match(menu, /if \(hd && open\) \{ document\.body\.style\.paddingTop = `\$\{hd\.offsetHeight\}px`; hd\.style\.display = 'none'; \}/);
  assert.match(menu, /else if \(hd\) \{ hd\.style\.display = ''; document\.body\.style\.paddingTop = ''; \}/);
  assert.match(read('css/shell.css'), /\.sheet \{[^}]*background: var\(--paper\)/);
});

test('10. the menu sheet is opaque from its first frame, and on touch screens the header changes colour at once', () => {
  const shell = read('css/shell.css');
  assert.match(shell, /\.sheet \{ position: fixed; inset: 0; z-index: 60; background: var\(--paper\); overflow-y: auto; \}/);
  assert.match(shell, /\.sheet > \* \{ animation: sheet-in/);
  assert.match(shell, /@media \(hover: none\), \(max-width: 1023\.98px\) \{\n  \.site-head \{ transition: color \.45s var\(--ease\), border-color \.3s var\(--ease\); \}/);
});

test("11. on phones each page's hero runs under the bottom bar, FAQ's words in its middle", () => {
  const base = read('css/cp-base.css');
  assert.match(base, /@media \(max-width: 1023\.98px\) \{\n  main > section\.cp:first-child\[data-head\] \{ min-height: 100vh; min-height: 100lvh; \}/);
  assert.match(read('css/hp-hero.css'), /#hp-hero \{ display: flex; flex-direction: column; justify-content: center; \}/);
  const hero = read('css/hero.css');
  assert.match(hero, /#hero \{ --mq-over: calc\(2 \* clamp\(22px, 1\.9vw, 28px\) \+ var\(--t-d3\) \* 1\.1 \+ 2px\); display: flex; flex-direction: column; min-height: calc\(100vh \+ var\(--mq-over\)\); min-height: calc\(100lvh \+ var\(--mq-over\)\); \}/);
  // the overlap is the marquee's own pull-up, so the hero clears it exactly
  assert.match(read('css/marquee.css'), /margin-top: calc\(-2 \* clamp\(22px, 1\.9vw, 28px\) - var\(--t-d3\) \* 1\.1 - 2px\)/);
  assert.match(hero, /#hero \.hero-copy \{ margin-block: auto; \}/);
});
