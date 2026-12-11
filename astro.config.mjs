// @ts-check
import { defineConfig, fontProviders } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import { createCssVariablesTheme } from 'shiki';
import { readdirSync, readFileSync } from 'node:fs';

// Code takes its colours from the ink scale in global.css (--code-*), so it follows light and dark.
const ink = createCssVariablesTheme({ name: 'ink', variablePrefix: '--code-', fontStyle: true });

// Projects or essays with at least one entry that is not a draft. Empty index pages stay out of the sitemap.
/** @param {string} dir */
const hasPublished = (dir) =>
  readdirSync(`./src/content/${dir}`)
    .filter((f) => /^[^_].*\.mdx?$/.test(f))
    .some((f) => !/^draft:\s*true\s*$/m.test(readFileSync(`./src/content/${dir}/${f}`, 'utf8').split(/^---\s*$/m)[1] ?? ''));

const zh = ['Kaiti SC', 'STKaiti', 'KaiTi', 'Noto Serif CJK SC', 'serif'];

export default defineConfig({
  site: 'https://zhenglian99.github.io',
  trailingSlash: 'ignore',
  integrations: [
    mdx(),
    sitemap({
      filter: (page) =>
        (!page.endsWith('/projects/') || hasPublished('projects')) && (!page.endsWith('/writing/') || hasPublished('writing')),
    }),
  ],
  // One small stylesheet: inline it so the first paint does not wait on a second request.
  build: { inlineStylesheets: 'always' },
  markdown: { shikiConfig: { theme: ink } },
  // The old template's pages, so existing links still land somewhere sensible.
  redirects: {
    '/about': '/#about',
    '/resume': '/#experience',
    '/contact': '/#contact',
    '/stats': '/',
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
