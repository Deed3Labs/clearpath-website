// Shared config for Clear's websites. Plain JavaScript with type declarations (index.d.ts), so
// the co-op site (Next.js, TypeScript) and the Clear Money build (Node, no dependencies) both
// read it as it is, without a build step.

/** Every origin the two sites link to or proxy. No trailing slashes. */
export const ORIGINS = Object.freeze({
  /** Clear Money (apps/money). */
  apex: 'https://useclear.org',
  /** The co-op site (apps/coop). */
  coop: 'https://coop.useclear.org',
  /** The Clear app: the phone pages behind /p and /r, with their files under /assets. */
  app: 'https://app.useclear.org',
  /** A shop's rewards app, behind /s, with its files under /_rw. */
  rewards: 'https://rewards.useclear.org',
  merchant: 'https://merchant.useclear.org',
  docs: 'https://docs.useclear.org',
  pay: 'https://pay.useclear.org',
  /** The member app's demo, until the live member app is linked. */
  demo: 'https://demo.useclear.org',
});

/** The host of an origin: coop.useclear.org for https://coop.useclear.org. */
export const host = (origin) => new URL(origin).host;

/** Links from one site to the other. */
export const LINKS = Object.freeze({
  /** The Clear Money footer's "The co-op" column. */
  money: Object.freeze({
    coop: ORIGINS.coop,
    housing: `${ORIGINS.coop}/housing`,
    shops: `${ORIGINS.coop}/shops`,
    /* The footer's Legal column: the docs site's pages until each document has one of its own.
       There's no privacy page yet; Privacy goes to the legal-agreements page. */
    terms: `${ORIGINS.docs}/governance/legal-agreements#member-and-merchant-terms`,
    privacy: `${ORIGINS.docs}/governance/legal-agreements`,
    cardAgreement: `${ORIGINS.docs}/members/clear-visa-card`,
    pointsTerms: `${ORIGINS.docs}/members/savings-and-equity-credits#equity-credits`,
  }),
  /** Where the co-op site points for Clear Money. */
  coop: Object.freeze({
    clearMoney: ORIGINS.apex,
  }),
});

/** The legal line both footers share. */
export const LEGAL_LINE = 'Clear is a member-owned cooperative, not a bank.';

/** The env var holding the waitlist endpoint (one Formspree form for both sites). */
export const JOIN_ENDPOINT_ENV = 'NEXT_PUBLIC_JOIN_ENDPOINT';

/** The hosts Umami counts on, per site: a preview or localhost never sends a pageview. */
export const ANALYTICS_HOSTS = Object.freeze({
  coop: Object.freeze([host(ORIGINS.coop)]),
  money: Object.freeze([host(ORIGINS.apex), `www.${host(ORIGINS.apex)}`]),
});

/** The printed paths on the apex and where they go. They are on receipts, Points and shop QR
 * codes: never remove or shadow them. */
export const PRINTED_PATHS = Object.freeze([
  Object.freeze({ source: '/s/:path*', destination: `${ORIGINS.rewards}/s/:path*` }),
  Object.freeze({ source: '/_rw/:path*', destination: `${ORIGINS.rewards}/_rw/:path*` }),
  Object.freeze({ source: '/p/:path*', destination: `${ORIGINS.app}/p/:path*` }),
  Object.freeze({ source: '/r/:path*', destination: `${ORIGINS.app}/r/:path*` }),
  Object.freeze({ source: '/assets/:path*', destination: `${ORIGINS.app}/assets/:path*` }),
]);
