// Build the Clear Money site into apps/money/dist: `npm run build -w @clear-web/money`.
//
// A port of build.py (kept in git history; see README.md). Each page is shell.html with its
// sections dropped in: sections/<id>.html, plus css/<id>.css and js/<id>.js when they exist, and
// the css/js of the sections in its `extra` list without their markup. {{part:<name>}} in a
// section pulls in sections/_<name>.html. A page's title and description replace the shell's, and
// its nav link gets aria-current.
//
// assemble(file, { reference: true }) is build.py exactly, byte for byte: test/build.test.mjs
// checks it against the hashes of the published review build. The site itself differs from that
// on purpose, and only in these ways:
//   1. The static folder is site/static, not site/assets: the apex's /assets/* is a printed path
//      that belongs to the Clear app (see vercel.json), so this site can't own it.
//   2. Links between the pages are clean (/card, not card.html), so a click isn't a redirect.
//   3. Each page has a canonical link on https://useclear.org, except the noindex pages
//      (invite, joined), which get <meta name="robots" content="noindex"> instead.
//   4. Each page sets window.CLEAR_WAITLIST = { endpoint } from NEXT_PUBLIC_JOIN_ENDPOINT at build
//      time, the contract js/join.js documents. With no endpoint (a local build) join.js simulates.
//   5. The footer's "The co-op" links go to coop.useclear.org (from @clear-web/site-config):
//      the published build linked useclear.org, which is this site now, and had "#" for
//      Housing and For shops. The Legal column links the docs site's pages, and the Help column
//      gets a Docs link to the docs site above Sign in, which stays "#".
//   6. With NEXT_PUBLIC_UMAMI_SRC and NEXT_PUBLIC_UMAMI_WEBSITE_ID set (Production in Vercel), each
//      page loads js/analytics.js and then Umami's tracker, counting on useclear.org and www only
//      (ANALYTICS_HOSTS.money). Without them, no page loads either.
//   7. The header starts in the tone of the page's first section (its hero's data-head), as
//      js/base.js would set it: iOS 26 Safari takes the status bar's colour from the header as the
//      page first shows, and a header that only turned cobalt once the script ran left it paper.
// dist/ also gets sitemap.xml (without the noindex pages) and robots.txt.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ANALYTICS_HOSTS, JOIN_ENDPOINT_ENV as JOIN_ENV, LEGAL_LINE, LINKS, ORIGINS, host } from '@clear-web/site-config';

export const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const SITE = path.join(APP, 'site');
export const DIST = path.join(APP, 'dist');
/** Files of our own that dist/ gets as they are, kept out of site/ so a re-sync of the design source can't drop them. */
export const EXTRA = path.join(APP, 'extra');
export const ORIGIN = ORIGINS.apex;
export const JOIN_ENDPOINT_ENV = JOIN_ENV;

/* {{site:…}} placeholders in the sections, filled from @clear-web/site-config: the footer's links
   to the co-op site and the legal line both footers share. Reference mode fills them with what
   the published build had, so it still matches build.py byte for byte. */
export const FILL = {
  coop: LINKS.money.coop,
  'coop-host': host(LINKS.money.coop),
  'coop-housing': LINKS.money.housing,
  'coop-shops': LINKS.money.shops,
  terms: LINKS.money.terms,
  privacy: LINKS.money.privacy,
  'card-agreement': LINKS.money.cardAgreement,
  'points-terms': LINKS.money.pointsTerms,
  // the Help column's Docs link, above Sign in: an item of its own, so reference mode leaves no trace of it
  'help-docs': `<li><a href="${LINKS.money.docs}">Docs<svg class="lk-arr" viewBox="0 0 14 10" aria-hidden="true"><use href="#i-arrow"/></svg></a></li>`,
  legal: LEGAL_LINE,
  // the safety page's "Covered by" badges (README patch 12)
  'badge-spendable': '<span class="sw-b">Held at a bank</span>',
  'badge-savings': '<span class="sw-b">Fully reserved</span>',
  'badge-earn': '<span class="sw-b no">Co-op reserve</span>',
  'badge-points': '<span class="sw-b">Toward a home</span>',
  // Repair assurance's line on the safety page and the rewards ladder (README patch 13)
  'repair-safety': '<p>Up to $1,000 a year for repairs.</p>',
  'repair-rewards': '<p>Up to $1,000 a year for repairs, paid straight to whoever does the work.</p>',
};
export const REFERENCE_FILL = {
  coop: 'https://useclear.org',
  'coop-host': 'useclear.org',
  'coop-housing': '#',
  'coop-shops': '#',
  terms: '#',
  privacy: '#',
  'card-agreement': '#',
  'points-terms': '#',
  'help-docs': '',
  legal: 'Clear is a member-owned cooperative, not a bank.',
  'badge-spendable': '<span class="sw-b">Held at a bank</span>',
  'badge-savings': '<span class="sw-b no">Not FDIC insured</span>',
  'badge-earn': '<span class="sw-b no">Not insured</span>',
  'badge-points': '<span class="sw-b no">Not money</span>',
  'repair-safety': '<p>Help with a repair at home.</p>',
  'repair-rewards': '<p>Help with a repair on the place you live.</p>',
};
const fill = (page, values) =>
  page.replace(/\{\{site:([a-z-]+)\}\}/g, (_, k) => {
    if (!(k in values)) throw new Error(`unknown placeholder {{site:${k}}}`);
    return values[k];
  });

/* The pages, as build.py's PAGES: each page's sections in order, its title and description, and
   the nav link that marks it current. */
export const PAGES = {
  'index.html': {
    order: ['hero', 'marquee', 'story', 'save', 'owned', 'join', 'footer'],
    nav: null,
    title: 'Clear Money — Every dollar, closer to home',
    desc: 'Spend, save and earn points toward a home of your own. Invite-only. Join the waitlist.',
  },
  'card.html': {
    order: ['cp-base', 'cp-hero', 'cp-order', 'cp-cycle', 'cp-cushion', 'cp-earn', 'cp-app', 'cp-partners', 'cp-faq', 'join', 'footer'],
    nav: 'card.html',
    title: 'The Clear Visa — Clear Money',
    desc: 'The card that clears itself. Pays from your cash, then your savings, then your cushion. Every swipe earns points toward a home.',
  },
  'rewards.html': {
    order: ['cp-base', 'rw-hero', 'rw-rates', 'rw-path', 'rw-ladder', 'rw-home', 'rw-faq', 'join', 'footer'],
    nav: 'rewards.html',
    title: 'Rewards — Clear Money',
    desc: 'Save, spend and pay rent like you already do. It all earns points toward a home of your own. At 15,000 points, you can apply for a home.',
  },
  'earn.html': {
    order: ['cp-base', 'er-hero', 'er-how', 'er-vs', 'er-yours', 'er-risk', 'er-members', 'er-faq', 'join', 'footer'],
    nav: 'earn.html',
    title: 'Earn — Clear Money',
    desc: "Lend to the co-op from inside Clear. Your money covers other members' purchases, and you earn as they clear. Members only.",
  },
  'safety.html': {
    order: ['cp-base', 'sf-hero', 'sf-where', 'sf-yours', 'sf-traps', 'sf-backed', 'sf-security', 'sf-faq', 'join', 'footer'],
    nav: 'safety.html',
    title: 'How it works — Clear Money',
    desc: 'Where your money sits in Clear, what backs it, and who can touch it. Your savings stay in your own account.',
  },
  'help.html': {
    order: ['cp-base', 'hp-hero', 'hp-topics', 'hp-answers', 'hp-never', 'hp-talk', 'join', 'footer'],
    nav: 'help.html',
    title: 'FAQ — Clear Money',
    desc: "Answers about the waitlist, the Clear Visa, savings, points, Earn and clearing. If it isn't here, a real person is.",
  },
  /* Full-screen pages for the waitlist flow: joined is the confirmation after any signup; invite
     is where /w/<code> (?ref=) and /i/<code> (?invite=) land. Kept out of search and the sitemap. */
  'joined.html': {
    order: ['joined'],
    extra: ['join'],
    nav: null,
    title: "You're on the list — Clear Money",
    desc: 'Your place in line for Clear Money.',
    noindex: true,
  },
  'invite.html': {
    order: ['invite'],
    extra: ['join'],
    nav: null,
    title: 'Get in line — Clear Money',
    desc: 'Spend, save and earn points toward a home of your own. Clear Money is invite-only. Get in line.',
    noindex: true,
  },
};

/* Umami's tracker, from the env: its address only as an https URL ending in .js, and the website's id
   only as a uuid, as the co-op site takes them (apps/coop/components/analytics/Analytics.tsx). */
export const UMAMI_SRC_ENV = 'NEXT_PUBLIC_UMAMI_SRC';
export const UMAMI_ID_ENV = 'NEXT_PUBLIC_UMAMI_WEBSITE_ID';
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export function tracker(src, id) {
  const s = src?.trim(),
    i = id?.trim();
  if (!s || !i || !UUID.test(i)) return null;
  try {
    const u = new URL(s);
    return u.protocol === 'https:' && !u.search && !u.hash && u.pathname.endsWith('.js') ? { src: u.toString(), id: i } : null;
  } catch {
    return null;
  }
}
/** The lines a page's head gets for Umami: the cleaner and Leave first, then the tracker (both defer, so in that order). */
export const trackerTags = ({ src, id }) =>
  `<script src="js/analytics.js" defer></script>\n<script src="${src}" data-website-id="${id}" data-domains="${ANALYTICS_HOSTS.money.join(',')}" data-exclude-hash="true" data-before-send="clearUmamiBeforeSend" defer></script>\n`;

const read = (p) => fs.readFileSync(path.join(SITE, p), 'utf8');
const exists = (p) => fs.existsSync(path.join(SITE, p));
/* str.replace in Python replaces every occurrence; String.replaceAll with a function keeps `$`
   in the inserted text literal. */
const swap = (s, from, to) => s.split(from).join(to);

/** The URL path a page is served at: / for index.html, /card for card.html. */
export const pagePath = (file) => (file === 'index.html' ? '/' : `/${file.replace(/\.html$/, '')}`);

/** One page, as build.py writes it (reference) or as the site serves it. */
export function assemble(file, { reference = false, endpoint = '', analytics = null } = {}) {
  const { order, title, desc, nav, extra = [], noindex = false } = PAGES[file];
  const ids = order.filter((i) => exists(`sections/${i}.html`));
  const assets = [...extra, ...ids];
  const css = assets.filter((i) => exists(`css/${i}.css`)).map((i) => `<link rel="stylesheet" href="css/${i}.css">\n`).join('');
  const js = assets.filter((i) => exists(`js/${i}.js`)).map((i) => `<script src="js/${i}.js" defer></script>\n`).join('');
  let body = ids.filter((i) => i !== 'footer').map((i) => read(`sections/${i}.html`)).join('\n');
  body = body.replace(/\{\{part:([\w-]+)\}\}/g, (_, name) => read(`sections/_${name}.html`));
  const footer = ids.includes('footer') ? read('sections/footer.html') : '';
  let page = read('shell.html');
  page = swap(page, '{{CSS}}', css);
  page = swap(page, '{{JS}}', js);
  page = swap(page, '{{MAIN}}', body);
  page = swap(page, '{{FOOTER}}', footer);
  if (title) page = page.replace(/<title>.*?<\/title>/, () => `<title>${title}</title>`);
  if (desc) page = page.replace(/<meta name="description" content="[^"]*">/, () => `<meta name="description" content="${desc}">`);
  if (nav) page = swap(page, `href="${nav}"`, `href="${nav}" aria-current="page"`);

  /* build.py's output: the published links, and the static folder under its old name. */
  if (reference) return swap(fill(page, REFERENCE_FILL), '"static/', '"assets/');
  // 5. the links to the co-op site, and the shared legal line
  page = fill(page, FILL);

  // 2. clean links between the pages
  const names = Object.keys(PAGES).map((f) => f.replace(/\.html$/, '')).join('|');
  page = page.replace(new RegExp(`href="(${names})\\.html(#[^"]*)?"`, 'g'), (_, name, hash = '') => `href="${pagePath(`${name}.html`)}${hash}"`);
  // 3. the canonical address, or noindex
  const head = noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${ORIGIN}${pagePath(file)}">`;
  page = page.replace(/(<meta name="description" content="[^"]*">)/, (m) => `${m}\n${head}`);
  // 4. the waitlist endpoint, read by js/join.js
  if (endpoint) page = page.replace('</head>', () => `<script>window.CLEAR_WAITLIST = ${JSON.stringify({ endpoint })};</script>\n</head>`);
  // 7. the header in its hero's tone from the first paint
  const hero = ids.find((i) => /<section\b/.test(read(`sections/${i}.html`)));
  const tone = hero && /^\s*(?:<!--[^]*?-->\s*)*<section\b[^>]*\bdata-head="([a-z]+)"/.exec(read(`sections/${hero}.html`));
  if (tone) page = page.replace('<header class="site-head">', () => `<header class="site-head" data-tone="${tone[1]}">`);
  // 6. Umami, when the env names it
  if (analytics) page = page.replace('</head>', () => `${trackerTags(analytics)}</head>`);
  return page;
}

const copyDir = (from, to) => fs.cpSync(from, to, { recursive: true, filter: (src) => path.basename(src) !== '.DS_Store' });

/** Build every page and the static files into dist/. */
export function buildSite({ env = process.env, out = DIST, log = console.log } = {}) {
  const endpoint = (env[JOIN_ENDPOINT_ENV] || '').trim();
  if (!endpoint && env.VERCEL_ENV === 'production') {
    throw new Error(`${JOIN_ENDPOINT_ENV} is not set: the waitlist form would only simulate its answers.`);
  }
  if (endpoint && !/^https:\/\/[^\s"'<>]+$/.test(endpoint)) throw new Error(`${JOIN_ENDPOINT_ENV} is not an https URL.`);
  const rawSrc = env[UMAMI_SRC_ENV],
    rawId = env[UMAMI_ID_ENV];
  const analytics = tracker(rawSrc, rawId);
  if (!analytics && (rawSrc?.trim() || rawId?.trim())) throw new Error(`${UMAMI_SRC_ENV} must be an https .js URL and ${UMAMI_ID_ENV} a website id.`);

  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });
  for (const file of Object.keys(PAGES)) fs.writeFileSync(path.join(out, file), assemble(file, { endpoint, analytics }));
  for (const dir of ['css', 'js', 'static']) copyDir(path.join(SITE, dir), path.join(out, dir));
  // ours, not the design source's: js/analytics.js (change 6)
  copyDir(EXTRA, out);
  if (!endpoint) log(`apps/money: ${JOIN_ENDPOINT_ENV} is not set; the waitlist form will simulate its answers.`);
  if (!analytics) log(`apps/money: ${UMAMI_SRC_ENV} and ${UMAMI_ID_ENV} are not set; no page loads Umami.`);

  const urls = Object.keys(PAGES)
    .filter((f) => !PAGES[f].noindex)
    .map((f) => `  <url><loc>${ORIGIN}${pagePath(f)}</loc></url>`)
    .join('\n');
  fs.writeFileSync(path.join(out, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`);
  fs.writeFileSync(path.join(out, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${ORIGIN}/sitemap.xml\n`);
  log(`apps/money: built ${Object.keys(PAGES).length} pages into ${path.relative(process.cwd(), out) || out}`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    buildSite();
  } catch (e) {
    console.error(`apps/money: ${e.message}`);
    process.exit(1);
  }
}
