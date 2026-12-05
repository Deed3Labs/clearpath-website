export declare const ORIGINS: Readonly<{
  apex: 'https://useclear.org';
  coop: 'https://coop.useclear.org';
  app: 'https://app.useclear.org';
  rewards: 'https://rewards.useclear.org';
  merchant: 'https://merchant.useclear.org';
  docs: 'https://docs.useclear.org';
  pay: 'https://pay.useclear.org';
  demo: 'https://demo.useclear.org';
}>;
export declare function host(origin: string): string;
export declare const LINKS: Readonly<{
  money: Readonly<{ coop: string; housing: string; shops: string; terms: string; privacy: string; cardAgreement: string; pointsTerms: string; docs: string }>;
  coop: Readonly<{ clearMoney: string }>;
}>;
export declare const LEGAL_LINE: string;
export declare const JOIN_ENDPOINT_ENV: 'NEXT_PUBLIC_JOIN_ENDPOINT';
export declare const ANALYTICS_HOSTS: Readonly<{ coop: readonly string[]; money: readonly string[] }>;
export declare const PRINTED_PATHS: readonly Readonly<{ source: string; destination: string }>[];
