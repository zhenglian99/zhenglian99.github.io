import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { writing } from '../lib/content';
import { site } from '../data/site';

export async function GET(context: APIContext) {
  const essays = await writing();
  return rss({
    title: `${site.name} · Writing`,
    description: 'Essays and notes by Zheng Lian.',
    site: context.site!,
    items: essays.map((e) => ({
      title: e.data.title,
      description: e.data.description,
      pubDate: e.data.date,
      link: `/writing/${e.id}/`,
      categories: e.data.tags,
    })),
  });
}
