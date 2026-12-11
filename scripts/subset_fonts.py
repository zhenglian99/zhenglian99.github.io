"""Build the site's self-hosted fonts into src/assets/fonts/.

The outputs are committed, so a normal build never runs this. Run it again when:
  * a page gains a Chinese character that is not in the subset yet
    (the build stops and names it: see scripts/check-glyphs.mjs), or
  * you want to re-cut the Latin faces.

Chinese (needs only the Noto Serif SC source):
  python3 scripts/subset_fonts.py --noto-serif-sc NotoSerifSC[wght].ttf

Everything:
  python3 scripts/subset_fonts.py --noto-serif-sc NotoSerifSC[wght].ttf \
      --newsreader-roman Newsreader[opsz,wght].ttf --newsreader-italic Newsreader-Italic[opsz,wght].ttf \
      --plex-400 IBMPlexMono-Regular.ttf --plex-500 IBMPlexMono-Medium.ttf

Sources: Google Fonts (github.com/google/fonts, ofl/), all under the SIL Open Font License;
the licence texts sit next to the outputs. Needs: pip install "fonttools[woff]==4.69.1"
"""
import argparse
import io
import pathlib
import re

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'src' / 'assets' / 'fonts'

# Basic Latin, Latin-1 and the punctuation the site sets (dashes, curly quotes, ellipsis, minus).
LATIN = (list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) +
         [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x2122, 0x2212])
FEATURES = ['kern', 'liga', 'lnum', 'onum', 'tnum', 'pnum', 'case', 'ccmp', 'locl', 'mark', 'mkmk']
CJK = re.compile('[　-〿㐀-䶿一-鿿豈-﫿＀-￯]')
SCAN = ('.astro', '.md', '.mdx', '.ts', '.js', '.mjs', '.yaml', '.yml', '.json')


def cut(source, unicodes, axes=None, features=FEATURES):
    """Subset first (instancing a subset is far quicker), then pin the variable axes."""
    font = TTFont(source)
    font.flavor = None
    opts = subset.Options()
    opts.layout_features = features
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    if axes:
        buf = io.BytesIO()
        font.save(buf)
        font = instancer.instantiateVariableFont(TTFont(io.BytesIO(buf.getvalue())), axes)
    out = io.BytesIO()
    font.flavor = 'woff2'
    font.save(out)
    return out.getvalue()


def write(name, data):
    path = OUT / name
    path.write_bytes(data)
    print(f'{path.relative_to(ROOT)}  {len(data) / 1024:.1f} KB')


def cjk_used():
    chars = set()
    for path in (ROOT / 'src').rglob('*'):
        if path.suffix in SCAN and path.is_file():
            chars.update(CJK.findall(path.read_text(encoding='utf-8')))
    return ''.join(sorted(chars))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--noto-serif-sc', required=True, help='Noto Serif SC variable TTF')
    ap.add_argument('--newsreader-roman')
    ap.add_argument('--newsreader-italic')
    ap.add_argument('--plex-400')
    ap.add_argument('--plex-500')
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    chars = cjk_used()
    # Song accent face: weight 500, only the characters the site uses.
    write('noto-serif-sc-500-subset.woff2', cut(a.noto_serif_sc, [ord(c) for c in chars], {'wght': 500}, ['*']))
    (OUT / 'noto-serif-sc-500-subset.txt').write_text(chars + '\n', encoding='utf-8')
    print(f'{len(chars)} Chinese characters: {chars}')

    if a.newsreader_roman:
        # Text cut at optical size 16 for running text; display cut at 72 for the name and large heads.
        write('newsreader-text-400.woff2', cut(a.newsreader_roman, LATIN, {'opsz': 16, 'wght': 400}))
        write('newsreader-display-350.woff2', cut(a.newsreader_roman, LATIN, {'opsz': 72, 'wght': 350}))
    if a.newsreader_italic:
        write('newsreader-text-400-italic.woff2', cut(a.newsreader_italic, LATIN, {'opsz': 16, 'wght': 400}))
    if a.plex_400:
        write('ibm-plex-mono-400.woff2', cut(a.plex_400, LATIN))
    if a.plex_500:
        write('ibm-plex-mono-500.woff2', cut(a.plex_500, LATIN))


if __name__ == '__main__':
    main()
