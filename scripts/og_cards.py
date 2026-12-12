"""Draw the link preview cards (Open Graph images) that LinkedIn, Slack, iMessage and others show for a link.

Each card is the book's title page at 1200 x 630: paper, a four-sided double border (四周双边), the fishtail and
vertical label, and the site's own type. The home card has the name, its seal, the tagline, the role and the portrait;
a post's card has its date, title and summary. The text is read from the built pages, so the cards always match the
site. Chat apps show a card about 360px wide, so every line on it stays large enough to read at that size.
Cards are JPEG (quality 86): the paper grain makes a PNG of one about 240 KB, five times the size.

The outputs are committed, so a normal build never runs this. Run it after `npm run build` when the name,
tagline, role or portrait changes, or when a post is published:
  npm run build && npm run cards

Writes public/og.jpg (used by every page) and public/og/<post>.jpg (used by that post; a post without one
uses public/og.jpg). Then build again, so dist/ has them too.
Needs Playwright for Python: pip install playwright && python3 -m playwright install chromium
To try the cards on draft posts, point it at the dev server: --from http://localhost:4321 --out /tmp/cards
"""
import argparse
import base64
import functools
import http.server
import pathlib
import re
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent

CARD = """
<style>
  html, body { margin: 0; background: #f4eee2; }
  body::before { content: none !important; }
  .card { position: relative; width: 1200px; height: 630px; overflow: hidden; color: #1c2533;
          background: #f4eee2 url(/tex/silan-light.webp) 0 0 / 240px; }
  .b1 { position: absolute; inset: 34px; border: 3px solid #1c2533; }   /* thick rule outside */
  .b2 { position: absolute; inset: 42px; border: 1px solid #1c2533; }   /* thin rule inside */
  .rail { position: absolute; left: 86px; top: 88px; width: 40px; writing-mode: vertical-rl;
          font: 400 30px/40px var(--zh); letter-spacing: .3em; color: #5d6168; }
  .rail svg { display: inline-block; vertical-align: middle; width: 24px; height: 20px; margin: 0 0 16px; color: #1c2533; }
  .rail path { fill: currentColor; }
  .main { position: absolute; left: 168px; top: 120px; right: 440px; }
  .post .main { right: 96px; top: 112px; }
  .lab { margin: 0 0 26px; font: 500 18px/1 var(--mono); letter-spacing: .18em; text-transform: uppercase; color: #5d6168; }
  .nm { margin: 0; font: 300 118px/.95 var(--display); letter-spacing: -.02em; white-space: nowrap; }
  .nm .seal { width: 40px; height: 40px; margin-left: 18px; vertical-align: baseline; }
  .tt { margin: 30px 0 0; font: italic 400 38px/1.25 var(--serif); }
  .role { margin: 12px 0 0; font: italic 400 30px/1.25 var(--serif); color: #3a414c; }
  .ttl { margin: 0; font: 300 84px/1.04 var(--display); letter-spacing: -.02em; text-wrap: balance; }
  .dk { margin: 22px 0 0; max-width: 30em; font: italic 400 30px/1.3 var(--serif); color: #3a414c; text-wrap: pretty;
        display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }
  .foot { position: absolute; left: 168px; right: 86px; bottom: 84px; display: flex; justify-content: space-between;
        align-items: baseline; padding-top: 18px; border-top: 1px solid #1c2533;
        font: 500 17px/1 var(--mono); letter-spacing: .18em; text-transform: uppercase; color: #5d6168; }
  .pt { position: absolute; right: 96px; top: 104px; width: 286px; height: 286px; margin: 0; }
  .pt img { display: block; width: 100%; height: 100%; object-fit: cover; border-radius: 50%;
            outline: 1.5px solid #848587; outline-offset: 8px; }
</style>
<div class="card __KIND__">
  <div class="b1"></div><div class="b2"></div>
  <div class="rail" lang="zh-Hans">__FT____ZH__</div>
  __BODY__
  <div class="foot"><span>__LEFT__</span><span>__RIGHT__</span></div>
</div>
"""


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def role():
    m = re.search(r"role:\s*'([^']*)'", (ROOT / 'src/data/site.ts').read_text(encoding='utf-8'))
    if not m:
        raise SystemExit('og_cards: no role in src/data/site.ts')
    return m.group(1)


def serve(directory):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(directory))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{srv.server_address[1]}'


def draw(page, base, kind, zh, body, left, right, out):
    page.goto(base + '/', wait_until='networkidle')
    page.evaluate("() => { document.documentElement.removeAttribute('data-theme'); }")
    ft = page.evaluate("document.querySelector('.rail svg').outerHTML")
    html = (CARD.replace('__KIND__', kind).replace('__FT__', ft).replace('__ZH__', zh)
            .replace('__BODY__', body).replace('__LEFT__', esc(left)).replace('__RIGHT__', esc(right)))
    page.evaluate("h => { document.body.innerHTML = h; document.body.style.display = 'block'; }", html)
    page.evaluate("() => document.fonts.ready")
    # A long post title steps down in size until it and the summary under it fit above the foot rule.
    page.evaluate("""() => {
      const t = document.querySelector('.ttl'); if (!t) return;
      const m = document.querySelector('.main'), room = document.querySelector('.foot').getBoundingClientRect().top - 36;
      let px = 84;
      while (px > 44 && m.getBoundingClientRect().bottom > room) { px -= 4; t.style.fontSize = px + 'px'; }
    }""")
    page.wait_for_timeout(300)
    out.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(out), type='jpeg', quality=86, clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630})
    try:
        shown = out.relative_to(ROOT)
    except ValueError:
        shown = out
    print('og_cards: wrote', shown)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--from', dest='src', help='read the pages from this server instead of dist/')
    ap.add_argument('--out', default=str(ROOT / 'public'), help='where og.jpg and og/ go (default: public/)')
    args = ap.parse_args()
    out = pathlib.Path(args.out)

    srv = None
    if args.src:
        base = args.src.rstrip('/')
    else:
        if not (ROOT / 'dist/index.html').exists():
            raise SystemExit('og_cards: run `npm run build` first')
        srv, base = serve(ROOT / 'dist')

    portrait = 'data:image/jpeg;base64,' + base64.b64encode((ROOT / 'src/assets/portrait.jpg').read_bytes()).decode()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1200, 'height': 630}, color_scheme='light')

        page.goto(base + '/', wait_until='networkidle')
        home = page.evaluate("""() => ({
          name: [...document.querySelector('.name').childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim(),
          seal: document.querySelector('.name .seal').outerHTML,
          tagline: document.querySelector('.one').textContent.trim(),
          host: new URL(document.querySelector('meta[property="og:url"]').content).host,
        })""")
        page.goto(base + '/blog/', wait_until='networkidle')
        posts = page.evaluate("() => [...document.querySelectorAll('.toc a')].map(a => new URL(a.href).pathname)")

        body = (f'<div class="main"><h1 class="nm">{esc(home["name"])}{home["seal"]}</h1><p class="tt">{esc(home["tagline"])}</p>'
                f'<p class="role">{esc(role())}</p></div>'
                f'<figure class="pt"><img src="{portrait}" alt=""></figure>')
        draw(page, base, 'home', '卷首', body, home['host'], '', out / 'og.jpg')

        for path in posts:
            slug = path.strip('/').split('/')[-1]
            page.goto(base + path, wait_until='networkidle')
            post = page.evaluate("""() => ({
              title: document.querySelector('.ttl').textContent.trim(),
              date: document.querySelector('.meta time').textContent.trim(),
              deck: document.querySelector('.deck')?.textContent.trim() ?? '',
            })""")
            body = (f'<div class="main"><p class="lab">Blog &middot; {esc(post["date"])}</p><h1 class="ttl">{esc(post["title"])}</h1>'
                    f'<p class="dk">{esc(post["deck"])}</p></div>')
            draw(page, base, 'post', '札记', body, home['name'], home['host'] + '/blog', out / 'og' / f'{slug}.jpg')
        browser.close()
    if srv:
        srv.shutdown()


if __name__ == '__main__':
    main()
