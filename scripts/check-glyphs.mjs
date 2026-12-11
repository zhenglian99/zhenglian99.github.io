// Fails the build if a page sets a Chinese character that the subset font does not contain
// (it would fall back to a system font). Fix: python3 scripts/subset_fonts.py --noto-serif-sc <source.ttf>
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const CJK = /[　-〿㐀-䶿一-鿿豈-﫿＀-￯]/gu;
const have = new Set(readFileSync('src/assets/fonts/noto-serif-sc-500-subset.txt', 'utf8').trim());

const missing = new Map();
const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? walk(join(dir, d.name)) : [join(dir, d.name)]));
for (const file of walk('dist').filter((f) => f.endsWith('.html'))) {
  for (const ch of readFileSync(file, 'utf8').match(CJK) ?? []) {
    if (!have.has(ch)) missing.set(ch, file);
  }
}
if (missing.size) {
  for (const [ch, file] of missing) console.error(`check-glyphs: "${ch}" (in ${file}) is not in the Chinese subset font`);
  console.error('Run: python3 scripts/subset_fonts.py --noto-serif-sc <NotoSerifSC[wght].ttf>');
  process.exit(1);
}
console.log(`check-glyphs: every Chinese character is in the subset (${have.size} characters)`);
