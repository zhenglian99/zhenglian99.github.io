import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { experimental_AstroContainer as AstroContainer } from 'astro/container';
import { loadRenderers } from 'astro:container';
import { render } from 'astro:content';
import { getContainerRenderer as mdxRenderer } from '@astrojs/mdx/container-renderer';
import FeedNote from '../components/FeedNote.astro';
import Figure from '../components/Figure.astro';
import { posts } from '../lib/content';
import { site } from '../data/site';

// A feed reader shows the post on its own, without the page around it: make its links and pictures absolute.
const absolute = (html: string, page: URL) =>
  html
    .replace(/\s(href|src)="(\/[^/"][^"]*|\/|#[^"]*)"/g, (_, attr, path) => ` ${attr}="${new URL(path, page)}"`)
    .replace(/\ssrcset="([^"]*)"/g, (_, set: string) => ` srcset="${set.replace(/(^|,\s*)(\/[^\s,]+)/g, (_m, sep, path) => sep + new URL(path, page))}"`);

export async function GET(context: APIContext) {
  const all = await posts();
  const blog = new URL('/blog/', context.site);
  // The whole post goes in the feed, rendered as on its page; a margin note becomes an aside in the text.
  const container = await AstroContainer.create({ renderers: await loadRenderers([mdxRenderer()]) });
  const items = await Promise.all(
    all.map(async (e) => {
      const link = new URL(`/blog/${e.id}/`, context.site);
      const { Content } = await render(e);
      const html = await container.renderToString(Content, { props: { components: { Note: FeedNote, Figure } } });
      return {
        title: e.data.title,
        description: e.data.description,
        pubDate: e.data.date,
        link: link.href,
        categories: e.data.tags,
        content: absolute(html, link),
        // The author by name; RSS's own <author> field would want an email address, which the site never gives.
        customData: `<dc:creator>${site.name}</dc:creator>`,
      };
    }),
  );
  return rss({
    title: `${site.name} · Blog`,
    description: site.blog.description,
    site: blog, // the channel's <link>: the blog, not the home page
    xmlns: { atom: 'http://www.w3.org/2005/Atom', dc: 'http://purl.org/dc/elements/1.1/' },
    customData: `<language>en</language><atom:link href="${new URL('/rss.xml', context.site)}" rel="self" type="application/rss+xml"/>`,
    items,
  });
}
