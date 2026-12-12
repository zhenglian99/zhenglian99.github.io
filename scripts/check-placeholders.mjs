// Lists copy still in [square brackets] on the built pages.
// Locally it only warns. In CI (the deploy) it fails, so placeholders never go live.
// Set ALLOW_PLACEHOLDERS=1 to let a CI build through anyway.
import { readFileSync, readdirSync } from 'node:fs';
import { join, relative } from 'node:path';

const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? walk(join(dir, d.name)) : [join(dir, d.name)]));
const ALLOW = new Set(['[sic]', '[first_name]', '[last_initial]']); // bracketed text that is real copy
// Every string in a value: the structured data search engines read (JSON-LD) is copy too.
const strings = (v) => (typeof v === 'string' ? [v] : v && typeof v === 'object' ? Object.values(v).flatMap(strings) : []);
const found = [];
for (const file of walk('dist').filter((f) => f.endsWith('.html'))) {
  const html = readFileSync(file, 'utf8');
  // Copy that lives in attributes (meta descriptions, alt text, labels) is checked too.
  const attrs = [...html.matchAll(/\s(?:content|alt|title|aria-label)="([^"]*)"/g)].map((m) => m[1]).join(' ');
  const ld = [...html.matchAll(/<script[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi)]
    .flatMap((m) => strings(JSON.parse(m[1])))
    .join(' ');
  const text = (html.replace(/<(script|style|pre|code|kbd|samp)\b[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, '') + ' ' + attrs).replace(/&#?\w+;/g, ' ') + ' ' + ld;
  // A placeholder may be hard-wrapped over several lines.
  for (const m of text.matchAll(/\[[^\[\]]{3,300}\]/g)) {
    const hit = m[0].replace(/\s+/g, ' ');
    if (!ALLOW.has(hit)) found.push(`${relative('dist', file)}: ${hit}`);
  }
}
if (!found.length) {
  console.log('check-placeholders: no placeholders left');
} else {
  console.warn(`check-placeholders: ${found.length} placeholder(s) still to fill:`);
  for (const f of found) console.warn(`  ${f}`);
  if (process.env.CI && !process.env.ALLOW_PLACEHOLDERS) {
    console.error('check-placeholders: stopping the deploy. Fill them in, or set ALLOW_PLACEHOLDERS=1.');
    process.exit(1);
  }
}
