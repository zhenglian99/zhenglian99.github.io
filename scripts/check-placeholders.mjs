// Lists copy still in [square brackets] on the built pages.
// Locally it only warns. In CI (the deploy) it fails, so placeholders never go live.
// Set ALLOW_PLACEHOLDERS=1 to let a CI build through anyway.
import { readFileSync, readdirSync } from 'node:fs';
import { join, relative } from 'node:path';

const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? walk(join(dir, d.name)) : [join(dir, d.name)]));
const found = [];
for (const file of walk('dist').filter((f) => f.endsWith('.html'))) {
  const text = readFileSync(file, 'utf8')
    .replace(/<(script|style|pre|code)\b[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<[^>]+>/g, '')
    .replace(/&#?\w+;/g, ' ');
  for (const m of text.matchAll(/\[[^\[\]\n]{3,}\]/g)) found.push(`${relative('dist', file)}: ${m[0]}`);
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
