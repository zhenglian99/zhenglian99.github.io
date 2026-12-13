// Checks the built site the way a visitor and a search engine would meet it. Fails the build when:
//   - an internal link, picture or #fragment leads nowhere, or a page's preview card is missing;
//   - the sitemap lists a page that is missing, marked noindex, or whose canonical address is another page;
//   - a page that search engines may index is missing from the sitemap;
//   - a page's structured data (JSON-LD) is not valid JSON;
//   - an email address other than the site's own (src/data/site.ts) appears anywhere, or a mail link leads elsewhere.
// Warns when a published post still shows the site's card instead of its own (npm run cards draws it).
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, relative } from 'node:path';

const DIST = 'dist';
const SITE = readFileSync('astro.config.mjs', 'utf8').match(/site:\s*'([^']+)'/)[1].replace(/\/$/, '');
const EMAIL = readFileSync('src/data/site.ts', 'utf8').match(/email:\s*'([^']+)'/)[1];

const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? walk(join(dir, d.name)) : [join(dir, d.name)]));
const files = walk(DIST);
const attr = (html, re) => [...html.matchAll(re)].map((m) => m[1].replace(/&amp;/g, '&'));
const problems = [];
const warnings = [];

// Every page, by the address it is served at.
const pages = new Map();
for (const f of files.filter((f) => f.endsWith('.html'))) {
  const html = readFileSync(f, 'utf8');
  const rel = relative(DIST, f).split('\\').join('/');
  const path = rel === '404.html' ? '/404.html' : '/' + rel.replace(/(^|\/)index\.html$/, '$1');
  pages.set(path, {
    html,
    ids: new Set(attr(html, /\sid="([^"]+)"/g)),
    noindex: /<meta name="robots" content="[^"]*noindex/.test(html),
    redirect: /<meta http-equiv="refresh"/.test(html),
    canonical: html.match(/<link rel="canonical" href="([^"]+)"/)?.[1],
    links: [...attr(html, /\shref="([^"]+)"/g), ...attr(html, /\ssrc="([^"]+)"/g)],
    image: html.match(/<meta property="og:image" content="([^"]+)"/)?.[1],
  });
}

// Where an address on this site leads: a page (with its ids), a file, or nowhere. Other sites are not checked.
function target(href, from) {
  if (/^[a-z]+:/i.test(href) && !href.startsWith(SITE + '/')) return { external: true };
  if (href.startsWith('//')) return { external: true };
  const u = new URL(href, SITE + from);
  const page = pages.get(u.pathname) ?? pages.get(u.pathname.replace(/\/?$/, '/'));
  const file = !u.pathname.endsWith('/') && existsSync(join(DIST, decodeURIComponent(u.pathname)));
  return { page, file, hash: decodeURIComponent(u.hash.slice(1)) };
}

for (const [path, p] of pages) {
  for (const href of p.links) {
    const t = target(href, path);
    if (t.external) continue;
    if (!t.page && !t.file) problems.push(`${path}: broken link ${href}`);
    else if (t.page && t.hash && !t.page.ids.has(t.hash)) problems.push(`${path}: ${href} lands nowhere (no id="${t.hash}" there)`);
  }
  if (p.image) {
    const t = target(p.image, path);
    if (!t.external && !t.file) problems.push(`${path}: its preview card ${p.image} does not exist`);
  }
  for (const [, json] of p.html.matchAll(/<script[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)) {
    try { JSON.parse(json); } catch (e) { problems.push(`${path}: structured data is not valid JSON (${e.message})`); }
  }
  if (/^\/blog\/.+\/$/.test(path) && !p.noindex && !p.redirect && p.image === `${SITE}/og.jpg`)
    warnings.push(`${path} shows the site's card: run \`npm run build && npm run cards\` to draw its own`);
}

// The sitemap: every address in it is a page search engines may index, under its own address; and every such page is in it.
const index = existsSync(join(DIST, 'sitemap-index.xml')) ? readFileSync(join(DIST, 'sitemap-index.xml'), 'utf8') : '';
if (!index) problems.push('sitemap-index.xml is missing');
const listed = attr(index, /<loc>([^<]+)<\/loc>/g)
  .flatMap((loc) => attr(readFileSync(join(DIST, new URL(loc).pathname), 'utf8'), /<loc>([^<]+)<\/loc>/g))
  .map((loc) => new URL(loc).pathname);
for (const s of listed) {
  const p = pages.get(s);
  if (!p) problems.push(`sitemap: ${s} is not a page`);
  else if (p.noindex) problems.push(`sitemap: ${s} is marked noindex, so search engines are told both to index it and not to`);
  else if (p.canonical !== SITE + s) problems.push(`sitemap: ${s} names ${p.canonical} as its address`);
}
for (const [path, p] of pages)
  if (!p.noindex && !p.redirect && path !== '/404.html' && !listed.includes(path)) problems.push(`sitemap: ${path} can be indexed but is not listed`);

// The only email address anywhere (a page, its metadata, the feed, the sitemap) is the site's own, and every mail
// link leads to it. Anything that looks like another address fails, so a stray work or personal one never ships.
for (const f of files.filter((f) => /\.(html|xml|json|webmanifest|txt)$/.test(f))) {
  const text = readFileSync(f, 'utf8');
  for (const [a] of text.matchAll(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g))
    if (a.toLowerCase() !== EMAIL && !/\.(png|jpe?g|webp|avif|svg|gif|woff2?)$/i.test(a)) problems.push(`${relative(DIST, f)}: an email address that is not the site's: ${a}`);
  for (const [, to] of text.matchAll(/mailto:([^"'?\s>]*)/gi))
    if (decodeURIComponent(to).toLowerCase() !== EMAIL) problems.push(`${relative(DIST, f)}: a mail link to ${to || 'nobody'}`);
}

for (const w of warnings) console.warn(`check-links: warning: ${w}`);
if (problems.length) {
  const each = [...new Set(problems)];   // a page can repeat a link (the menu and the margin both lead to /blog/)
  console.error(`check-links: ${each.length} problem(s):`);
  for (const p of each) console.error(`  ${p}`);
  process.exit(1);
}
console.log(`check-links: ${pages.size} pages and ${listed.length} sitemap entries check out; links, fragments and cards all land`);
