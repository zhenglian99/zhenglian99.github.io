// @ts-check
import { defineConfig, fontProviders } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import { createCssVariablesTheme } from 'shiki';
import { readdirSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { satteri } from '@astrojs/markdown-satteri';

// Code takes its colours from the ink scale in global.css (--code-*), so it follows light and dark.
const ink = createCssVariablesTheme({ name: 'ink', variablePrefix: '--code-', fontStyle: true });

// The blog's published posts, read the way the content collection reads them (src/content.config.ts): every .md or
// .mdx file in the folder or below it, except names starting with _, its frontmatter parsed as YAML, drafts left out.
// The sitemap lists /blog/ only once there is one, and dates each post by its last change.
// scripts/check-links.mjs checks the result against the built pages.
const published = readdirSync('./src/content/blog', { recursive: true, encoding: 'utf8' })
  .filter((f) => /(^|\/)[^_/][^/]*\.mdx?$/.test(f))
  .map((f) => {
    const data = parse(readFileSync(`./src/content/blog/${f}`, 'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---/)?.[1] ?? '') ?? {};
    const id = data.slug ?? f.replace(/\.mdx?$/, '').toLowerCase().replace(/\s+/g, '-');
    return { id, draft: data.draft === true, changed: new Date(data.updated ?? data.date) };
  })
  .filter((p) => !p.draft);
const lastmod = new Map(published.map((p) => [`/blog/${p.id}/`, p.changed]));

const zh = ['Kaiti SC', 'STKaiti', 'KaiTi', 'Noto Serif CJK SC', 'serif'];

export default defineConfig({
  site: 'https://zhenglian99.github.io',
  trailingSlash: 'ignore',
  integrations: [
    mdx(),
    sitemap({
      filter: (page) => !page.endsWith('/blog/') || published.length > 0,
      serialize: (item) => {
        const changed = lastmod.get(new URL(item.url).pathname);
        return changed && !isNaN(changed.valueOf()) ? { ...item, lastmod: changed.toISOString() } : item;
      },
    }),
  ],
  // One small stylesheet: inline it so the first paint does not wait on a second request.
  build: { inlineStylesheets: 'always' },
  markdown: {
    shikiConfig: { theme: ink },
    // Markdown and MDX both: a footnote leads back to its reference with an arrow the mono face has. The default, ↩,
    // is in none of the site's fonts, and some systems draw it as an emoji.
    // The footnotes' list is set without markers (global.css), and Safari stops calling a list without markers a list:
    // role="list" keeps it one for screen readers.
    processor: satteri({
      features: { gfm: { footnotes: { backContent: '↑' } } },
      hastPlugins: [{
        name: 'footnote-list',
        element: {
          filter: ['ol'],
          visit(node, ctx) {
            const box = ctx.parent(node);
            if (box.type === 'element' && box.tagName === 'section' && box.properties?.dataFootnotes) ctx.setProperty(node, 'role', 'list');
          },
        },
      }],
    }),
  },
  // The old template's pages, so existing links still land somewhere sensible.
  redirects: {
    '/about': '/#about',
    '/resume': '/#experience',
    '/contact': '/',
    '/stats': '/',
    '/projects': '/',
    '/writing': '/blog/',
  },
  // Every face is self-hosted. The files are cut by scripts/subset_fonts.py.
  fonts: [
    {
      name: 'Crimson Pro',
      cssVariable: '--font-text',
      provider: fontProviders.local(),
      options: {
        variants: [
          { src: ['./src/assets/fonts/crimson-pro-text-400.woff2'], weight: 400, style: 'normal' },
          { src: ['./src/assets/fonts/crimson-pro-text-400-italic.woff2'], weight: 400, style: 'italic' },
          // Bold in posts (**strong**): fetched only by a page that sets some.
          { src: ['./src/assets/fonts/crimson-pro-text-600.woff2'], weight: 600, style: 'normal' },
        ],
      },
      fallbacks: ['Georgia', 'serif'],
    },
    {
      name: 'Crimson Pro Display',
      cssVariable: '--font-display',
      provider: fontProviders.local(),
      options: {
        variants: [{ src: ['./src/assets/fonts/crimson-pro-display-300.woff2'], weight: 300, style: 'normal' }],
      },
      fallbacks: ['Georgia', 'serif'],
    },
    {
      name: 'IBM Plex Mono',
      cssVariable: '--font-mono',
      provider: fontProviders.local(),
      options: {
        variants: [
          { src: ['./src/assets/fonts/ibm-plex-mono-400.woff2'], weight: 400, style: 'normal' },
          { src: ['./src/assets/fonts/ibm-plex-mono-500.woff2'], weight: 500, style: 'normal' },
        ],
      },
      fallbacks: ['ui-monospace', 'monospace'],
    },
    {
      // The Chinese section labels: a brush regular script, cut to the characters the site uses.
      name: 'Xuandong Kaishu Subset',
      cssVariable: '--font-zh',
      provider: fontProviders.local(),
      options: {
        variants: [{ src: ['./src/assets/fonts/xuandong-kaishu-subset.woff2'], weight: 400, style: 'normal' }],
      },
      fallbacks: zh,
      // Metric fallbacks are computed against Latin faces, which means nothing for Chinese.
      optimizedFallbacks: false,
    },
  ],
});
