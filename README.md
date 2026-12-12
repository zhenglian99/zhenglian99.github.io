# zhenglian99.github.io

Zheng Lian's personal site. It is a static [Astro](https://astro.build) site with no client-side JavaScript beyond a few lines for the theme switch, and GitHub Pages serves it.

The design is 书斋, "Scholar's study": a Western fine-press page with the proportions of a thread-bound Chinese book.
- **Margins and section marks:** a tall top margin, a double frame rule, and ink fishtail marks with vertical Song labels on each section.
- **The ending:** the page closes as it opened: 卷终 ("end of the volume") and an upturned fishtail stand on the closing double rule. On wide screens the frame's side rules then turn the corners, so the page ends as a leaf bordered on all four sides, lying on the desk.
- **Color:** a five-tone ink scale taken from the favicon, with cinnabar kept for seals, margin notes and links.

## Run it

You need Node 24 (see `.nvmrc`).

```bash
npm install
npm run dev       # http://localhost:4321, drafts included
npm run build     # production build into dist/, then the checks below
npm run preview   # serve dist/
npm run check     # types and content schemas
```

## Where things live

| What | File |
|---|---|
| Name, tagline, role, links | `src/data/site.ts` |
| Contacts (in the side margins from 1100px, on the title page below that) | `src/components/MarginContacts.astro`, links from `site.ts` |
| About text | `src/data/about.md` |
| Experience ledgers | `src/data/experience.yaml` |
| Education (one row per degree) | `src/data/education.yaml` |
| Blog posts | `src/content/blog/*.md(x)` |
| Colors, type, layout | `src/styles/global.css` |
| Paper texture (grain tiles; the double frame and the shaded margins are CSS) | `public/tex/` |
| Portrait | `src/assets/portrait.jpg` |
| Link preview cards (drawn by `scripts/og_cards.py`) | `public/og.png`, `public/og/` |

**Blog**
- **Pages:** every post gets its own page at `/blog/<file-name>/`. `/blog/` lists them all, newest first, and the home page shows the latest three. There is also an RSS feed at `/rss.xml`.
- **Drafts:** a post with `draft: true` shows in `npm run dev` only. The `example-*` files are worked examples; copy one to start, then delete them.
- **Before the first post:** the home page leaves out its Blog section, and `/blog/` says that posts will appear there.
- **Contents:** on windows 1100px and wider, the left margin lists the page's sections (on a post, its title and `##` headings) and marks the one being read; the right margin shows reading progress, the minutes left and Back to top. A post needs two or more `##` headings for the list; below 1100px the list sits under the post's summary instead.
- **Preview cards:** when you publish a post, run `npm run build && npm run cards`, commit the new `public/og/<file-name>.png`, and the post's links show its own card. Until then they show the site's card.

**In MDX**, two components are available without importing them:
- `<Note n={1}>…</Note>` puts a red-ink margin note beside the sentence it follows.
- `<Figure src={shot} alt="…" caption="…" n={2} />` sets a framed, numbered figure. Import the picture at the top of the MDX file (`import shot from '../../assets/…/shot.png'`) and number figures with `n`.

## Still to write

The site went live without these, so add them when you have the words:

- **About** (`src/data/about.md`): what you work on at NVIDIA, in plain words; what teaching taught you about building things; and a few lines on what you do away from work.
- **NVIDIA role** (`src/data/experience.yaml`): the optional `note` line under it.
- **Blog posts**: copy an `example-*` file in `src/content/blog/` to start.

## Link preview cards

LinkedIn, Slack, iMessage and others show a card for a shared link: `public/og.png` for every page, and `public/og/<post>.png` for a post that has one. `scripts/og_cards.py` draws them from the built pages (name, tagline, the `role` in `site.ts`, the portrait, and each post's title and date), so run it again after changing any of those:

```bash
npm run build && npm run cards   # then build again and commit public/og*
```

It needs Playwright for Python (`pip install playwright && python3 -m playwright install chromium`). Sites cache cards, so after changing one, refresh it with LinkedIn's Post Inspector.

## Checks

`npm run build` runs two checks after Astro:

- **`scripts/check-placeholders.mjs`** lists copy still in [square brackets]. Locally it only warns. In GitHub Actions it stops the deploy, so placeholders never go live. Set `ALLOW_PLACEHOLDERS=1` to override.
- **`scripts/check-glyphs.mjs`** fails if a page uses a Chinese character that is missing from the subset font.

## Fonts

All fonts are self-hosted from `src/assets/fonts/`, under the SIL Open Font License (licence texts alongside):

- **Crimson Pro:** a 300 display cut for the name and large headings, and 400 roman and italic for text.
- **Xuandong Kaishu (玄冬楷书):** a brush regular script for the Chinese section labels and the closing 卷终, cut to the characters the site uses (about 6 KB).
- **IBM Plex Mono:** weights 400 and 500, copied unmodified from Google Fonts because its licence reserves the name "Plex".

After you add a new Chinese character, re-cut the subset (requires `pip install "fonttools[woff]"` and the Xuandong Kaishu release file):

```bash
python3 scripts/subset_fonts.py --zh XuandongKaishu.ttf
```

## Email address

The address never appears in the page, so address harvesters can't pick it up:
- **What visitors see:** "[first_name][last_initial] at cs.stanford.edu", as plain text (not a link). Screen readers hear "first name and last initial at cs.stanford.edu".
- **Where it lives:** `src/data/site.ts` holds that pattern and the domain only; the real address is no longer kept in the source. `src/components/Email.astro` sets it.

## Deploy

`.github/workflows/deploy.yml` builds and publishes on every push to `main`. In the repository settings, Pages must use **GitHub Actions** as its source. `.github/workflows/ci.yml` checks pull requests.
