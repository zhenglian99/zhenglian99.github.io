import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { posts } from '../lib/content';
import { site } from '../data/site';

export async function GET(context: APIContext) {
  const all = await posts();
  return rss({
    title: `${site.name} · Blog`,
    description: 'Posts by Zheng Lian.',
    site: context.site!,
    items: all.map((e) => ({
      title: e.data.title,
      description: e.data.description,
      pubDate: e.data.date,
      link: `/blog/${e.id}/`,
      categories: e.data.tags,
    })),
  });
}
