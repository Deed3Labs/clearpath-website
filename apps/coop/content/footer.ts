/* Footer copy. §7 — "Footer, every page". */

import { LINKS, ORIGINS } from '@clear-web/site-config';
import { DOCS } from './nav';

export const BRAND_LINE = 'A member-owned cooperative, building in Inland Empire, California.';

export type FooterLink = { href: string; label: string; external?: boolean };

export const FOOTER_COLUMNS: { heading: string; links: FooterLink[] }[] = [
  {
    heading: 'Members',
    links: [
      /* Clear Money is the member-facing product, at the apex (apps/money). */
      { href: LINKS.coop.clearMoney, label: 'Clear Money', external: true },
      { href: '/how', label: 'How it works' },
      { href: '/housing', label: 'Housing' },
      { href: '/join', label: 'Join the waitlist' },
      /* TODO(owner): point at the live member app once it is up. */
      { href: ORIGINS.demo, label: 'Members app', external: true },
    ],
  },
  {
    heading: 'Partners',
    links: [
      { href: '/shops', label: 'For shops' },
      { href: '/shops/tools', label: 'Tools for shops' },
      { href: '/contribute', label: 'Contribute land' },
      { href: '/capital', label: 'Clear Capital' },
      { href: ORIGINS.merchant, label: 'Merchant app', external: true },
    ],
  },
  {
    heading: 'The co-op',
    links: [
      { href: '/coop', label: 'Structure and governance' },
      { ...DOCS, external: true },
      {
        href: 'https://github.com/Deed3Labs/Protocol-Contracts',
        label: 'Protocol source',
        external: true,
      },
      { href: '/join?as=work', label: 'Work with us' },
      { href: '/style', label: 'Brand and style guide' },
    ],
  },
  {
    heading: 'Community',
    links: [
      { href: '/events', label: 'Events' },
      { href: '/directory', label: 'Directory' },
      { href: '/shop', label: 'Shop' },
    ],
  },
];

/* Verbatim from §7. §8 — Legal: this block appears on every page. */
export const LEGAL = [
  'Clear is not a bank and deposits are not FDIC insured. Membership accounts are cooperative capital accounts, not deposit accounts.',
  'Nothing here is an offer to sell or a solicitation to buy any security. Figures shown for housing, savings and credit are illustrations of how the model works, not quotes, offers or predictions. Credit is subject to the terms disclosed in the app before you draw.',
  'We are not tax or legal advisers. Descriptions of property contributions are general and depend entirely on your own circumstances.',
] as const;
