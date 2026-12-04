import type { MetadataRoute } from 'next';
import { ORIGINS } from '@clear-web/site-config';

export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: '*', allow: '/' },
    sitemap: `${ORIGINS.coop}/sitemap.xml`,
  };
}
