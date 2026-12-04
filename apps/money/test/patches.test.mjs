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
  for (const k of ['coop', 'coop-host', 'coop-housing', 'coop-shops', 'terms', 'privacy', 'card-agreement', 'points-terms', 'legal']) assert.ok(f.includes(`{{site:${k}}}`), k);
});

test('3. the hero waitlist forms hand their email to the join section instead of faking a success', () => {
  const b = read('js/base.js');
  assert.match(b, /main\.requestSubmit\(\)/);
  assert.doesNotMatch(b, /note\.textContent = "You're on the list/);
});

test("4. the confirmation page hides what it marks [hidden]", () => {
  assert.match(read('css/join.css'), /#joined \[hidden\] \{ display: none !important; \}/);
});
