// The shared values in tokens.css, against each site's own token files. A failure means one site
// moved a value the other still has: change both, and tokens.css, together.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const read = (rel) => fs.readFileSync(new URL(`../../../${rel}`, import.meta.url), 'utf8');
const brand = fs.readFileSync(new URL('../tokens.css', import.meta.url), 'utf8');
const coopTokens = read('apps/coop/lib/tokens.css');
const coopSystem = read('apps/coop/app/styles/system.css');
const money = read('apps/money/site/css/base.css');

/* name → value for every custom property in a block of CSS (comments dropped) */
const vars = (css) => {
  const out = {};
  for (const [, k, v] of css.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/(--[a-z0-9-]+)\s*:\s*([^;]+);/gi)) out[k] = v.trim();
  return out;
};
const block = (css, selector) => {
  const at = css.indexOf(selector);
  assert.ok(at >= 0, `missing ${selector}`);
  return css.slice(at, css.indexOf('\n}', at));
};

const B = vars(brand);
const M = vars(block(money, ':root {'));
const C = { ...vars(block(coopTokens, '@theme {')), ...vars(block(coopTokens, ':root {')), ...vars(block(coopSystem, ':root {')) };
/* the co-op site's dark band, found the way lib/brandTokens.ts finds it */
const bandCss = coopSystem.match(/\.band-ink,\s*\n\.hx-band\[data-tone='ink'\]\s*\{([\s\S]*?)\n\}/)?.[1];
assert.ok(bandCss, "apps/coop/app/styles/system.css lost its .band-ink block");
const BAND = vars(bandCss);

/* colours as [r, g, b, a], whatever the notation */
const rgba = (v) => {
  let m = v.match(/^#([0-9a-f]{6})$/i);
  if (m) return [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)).concat(1);
  m = v.match(/^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)$/i);
  if (m) return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
  throw new Error(`not a colour: ${v}`);
};
/* a colour with alpha, laid over an opaque ground, rounded as a browser would */
const over = (v, ground) => {
  const [r, g, b, a] = rgba(v), G = rgba(ground);
  return [r, g, b].map((c, i) => Math.round(c * a + G[i] * (1 - a))).concat(1);
};
const norm = (v) => v.replace(/\s+/g, ' ').replace(/(^|[ (,])0?\.(\d)/g, '$1.$2').replace(/0\.(\d)/g, '.$1');

const SHARED = [
  // [brand token, money, coop, how to compare]
  ['--clear-paper', M['--paper'], C['--color-paper'], 'colour'],
  ['--clear-paper-2', M['--paper-2'], C['--color-paper-2'], 'colour'],
  ['--clear-ink', M['--ink'], C['--color-ink'], 'colour'],
  ['--clear-ink-70-on-paper', M['--ink-70'], over(C['--color-ink-70'], C['--color-paper']), 'colour'],
  ['--clear-ink-50-on-paper', M['--ink-50'], over(C['--color-ink-50'], C['--color-paper']), 'colour'],
  ['--clear-ink-28-on-paper', M['--ink-28'], over(C['--color-ink-28'], C['--color-paper']), 'colour'],
  ['--clear-ink-13-on-paper', M['--ink-13'], over(C['--color-ink-13'], C['--color-paper']), 'colour'],
  ['--clear-on-ink', M['--on-ink'], BAND['--color-ink'], 'colour'],
  ['--clear-on-ink-70', M['--on-ink-70'], BAND['--color-ink-70'], 'colour'],
  ['--clear-on-ink-50', M['--on-ink-50'], BAND['--color-ink-50'], 'colour'],
  ['--clear-on-ink-line', M['--on-ink-line'], BAND['--color-ink-13'], 'colour'],
  ['--clear-cobalt', M['--cobalt'], C['--color-live'], 'colour'],
  ['--clear-cobalt-light', M['--cobalt-light'], BAND['--color-live'], 'colour'],
  ['--clear-green', M['--green'], C['--color-settled'], 'colour'],
  ['--clear-green-light', M['--green-light'], BAND['--color-settled'], 'colour'],
  ['--clear-amber', M['--amber'], C['--color-underway'], 'colour'],
  ['--clear-amber-light', M['--amber-light'], BAND['--color-underway'], 'colour'],
  ...[1, 2, 3, 4, 5, 6].map((n) => [`--clear-space-${n}`, M[`--s${n}`], C[`--spacing-${n}`], 'text']),
  ['--clear-radius-pill', M['--r-pill'], C['--radius-pill'], 'text'],
  ['--clear-radius-device', M['--r-ui'], C['--radius-device'], 'text'],
  ['--clear-max', M['--max'], C['--max'], 'text'],
  ['--clear-ease', M['--ease'], C['--ease'], 'text'],
];

for (const [name, m, c, kind] of SHARED) {
  test(`${name} is the same in tokens.css, Clear Money and the co-op site`, () => {
    assert.ok(B[name], `${name} missing from packages/brand/tokens.css`);
    assert.ok(m, `${name}: Clear Money's value is missing`);
    assert.ok(c, `${name}: the co-op site's value is missing`);
    if (kind === 'colour') {
      const want = rgba(B[name]);
      assert.deepEqual(rgba(m), want, `${name}: Clear Money has ${m}`);
      assert.deepEqual(Array.isArray(c) ? c : rgba(c), want, `${name}: the co-op site has ${c}`);
    } else {
      assert.equal(norm(m), norm(B[name]), `${name}: Clear Money has ${m}`);
      assert.equal(norm(c), norm(B[name]), `${name}: the co-op site has ${c}`);
    }
  });
}

test('tokens.css holds only the shared values listed here', () => {
  assert.deepEqual(Object.keys(B).sort(), SHARED.map(([n]) => n).sort());
});
