"""Build the site's self-hosted fonts into src/assets/fonts/.

The outputs are committed, so a normal build never runs this. Run it again when:
  * a page gains a Chinese character that is not in the subset yet
    (the build stops and names it: see scripts/check-glyphs.mjs), or
  * you want to re-cut the Latin faces.

Chinese labels only (needs the 玄冬楷书 Xuandong Kaishu source):
  python3 scripts/subset_fonts.py --zh XuandongKaishu.ttf

Everything:
  python3 scripts/subset_fonts.py --zh XuandongKaishu.ttf \
      --serif-roman CrimsonPro[wght].ttf --serif-italic CrimsonPro-Italic[wght].ttf \
      --plex-400 <Google Fonts latin woff2, 400> --plex-500 <Google Fonts latin woff2, 500>

Sources, all under the SIL Open Font License (licence texts sit next to the outputs):
  * Crimson Pro: github.com/google/fonts (ofl/crimsonpro). No reserved name, so it is cut to static instances.
  * Xuandong Kaishu: github.com/Skr-ZERO/Xuandong-Kaishu (release v0.12). Cut to the characters the site uses.
  * IBM Plex Mono: the Latin files Google Fonts serves, copied unmodified, because the licence reserves the name
    "Plex" for modified versions.
Needs: pip install "fonttools[woff]==4.69.1"
"""
import argparse
import io
import pathlib
import re
import shutil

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
    ap.add_argument('--zh', required=True, help='Xuandong Kaishu TTF')
    ap.add_argument('--serif-roman', help='Crimson Pro roman variable font')
    ap.add_argument('--serif-italic', help='Crimson Pro italic variable font')
    ap.add_argument('--plex-400', help='IBM Plex Mono 400, Latin woff2 as Google Fonts serves it')
    ap.add_argument('--plex-500', help='IBM Plex Mono 500, Latin woff2 as Google Fonts serves it')
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    chars = cjk_used()
    # Chinese labels: only the characters the site uses.
    write('xuandong-kaishu-subset.woff2', cut(a.zh, [ord(c) for c in chars], None, ['*']))
    (OUT / 'xuandong-kaishu-subset.txt').write_text(chars + '\n', encoding='utf-8')
    print(f'{len(chars)} Chinese characters: {chars}')

    if a.serif_roman:
        # Text cut for running text; a lighter display cut for the name and large heads; a semibold for bold in posts.
        write('crimson-pro-text-400.woff2', cut(a.serif_roman, LATIN, {'wght': 400}))
        write('crimson-pro-display-300.woff2', cut(a.serif_roman, LATIN, {'wght': 300}))
        write('crimson-pro-text-600.woff2', cut(a.serif_roman, LATIN, {'wght': 600}))
    if a.serif_italic:
        write('crimson-pro-text-400-italic.woff2', cut(a.serif_italic, LATIN, {'wght': 400}))
    for weight, src in (('400', a.plex_400), ('500', a.plex_500)):
        if src:
            shutil.copyfile(src, OUT / f'ibm-plex-mono-{weight}.woff2')
            print(f'src/assets/fonts/ibm-plex-mono-{weight}.woff2  copied unmodified')


if __name__ == '__main__':
    main()
