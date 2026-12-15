# zhenglian99.github.io

Zheng Lian's personal site. It is a static [Astro](https://astro.build) site, and GitHub Pages serves it. Its only JavaScript is a few small inline scripts: two in `src/layouts/Base.astro`, one that applies the chosen theme before the page paints and one that runs the theme switch, opens an Experience row from its date as well as its role and unfolds it smoothly, and, on wide screens, runs the margin contents, reading thread and contacts; and on the home page, its opening (`src/components/Unroll.astro`). The page reads the same without them.

The design is 书斋, "Scholar's study": a Western fine-press page with the proportions of a thread-bound Chinese book.
- **Margins and section marks:** a tall top margin, a double frame rule, and ink fishtail marks with vertical labels on each section, in a brush regular script (Xuandong Kaishu).
- **Opening:** the home page opens as a hanging scroll is opened and sealed. Its roll lies across the top of the window and rolls down it, leaving the leaf behind it, then rolls out at the foot, or comes to rest as the page's own roll where the page's end is in view; on a phone it lies across the window, its knobs at the edges. The contents, the reading thread, the seals and the address in the margins are set down once it has passed them. Then the name's seal is pressed beside the name as the roll goes (`intro` on `Base` in `src/pages/index.astro`). It is over in about two seconds. It plays when the page is opened from elsewhere or reloaded, not on Back or Forward or from the site's own pages. A click, a key, the wheel or a touch ends it at once; a click on what it has not shown yet only ends it. With reduced motion, or without JavaScript, the page simply shows.
- **The ending:** the page closes as it opened: 卷终 ("end of the volume") and an upturned fishtail stand on the closing double rule. On wide screens the printed border then closes, and the leaf ends as a hanging scroll does: its paper winds round the bottom rod, so only the roll and the two ink knobs show, lying on the desk.
- **The desk:** on wide screens an inkstone lies in the left margin under the GitHub and LinkedIn seals, a brush resting across it and the seals' hairline running down into its ink. In the right margin the email address is set vertically as a signature, with a small envelope seal under it; it is a mail link. In a window tall enough, the seals with the stone and the address with its seal stay in place as the page scrolls, the two seals level. In a short window the address keeps to the window's foot instead, its seal coming level with the LinkedIn seal only at the page's end; in a shorter one still, or beside a long contents list, the seals do too, and the stone shows only as the page ends.
- **Paper:** the leaf is Xuan paper, as it lies under a low light from the upper left: faint clouds where the sheet is thinner, the tooth of its surface, and a sparse scatter of fibres lying on it; by night the same sheet in the night's tones. On wide screens the desk around it stays flat, so the leaf reads as a sheet laid on it. On paper it prints plain.
- **Color:** a five-tone ink scale taken from the favicon, with cinnabar kept for seals, margin notes and the links you point at (links are ink, underlined in grey).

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
| Name, tagline, role, links, the search description | `src/data/site.ts` |
| Contacts (in the side margins from 1100px, on the title page below that) | `src/components/MarginContacts.astro`, with `Email.astro`, `Seal.astro` and the inkstone in `WenFang.astro`; links from `site.ts` |
| About text | `src/data/about.md` |
| Experience ledgers (a role with `points` or a `link` opens under its row when clicked, its role underlined with dots; on paper the rows stay shut: `src/components/Ledger.astro`) | `src/data/experience.yaml` |
| Education (one row per degree) | `src/data/education.yaml` |
| Blog posts | `src/content/blog/*.md(x)` |
| Colors, type, layout | `src/styles/global.css` |
| Paper texture: the leaf's Xuan paper, three tiles by day and three by night (`xuan-*.webp`, drawn by `scripts/xuan_paper.py`), and the desk's faint grain (`silan-*.webp`); the double frame and the shaded margins are CSS | `public/tex/` |
| Portrait | `src/assets/portrait.jpg` |
| Link preview cards (drawn by `scripts/og_cards.py`) | `public/og.jpg`, `public/og/` |
| What search engines read (structured data) | `src/lib/ld.ts`, the home page and `src/pages/blog/[slug].astro` |

**Blog**
- **Pages:** every post gets its own page at `/blog/<file-name>/`. `/blog/` lists them all, newest first, and the home page shows the latest three. There is also an RSS feed at `/rss.xml`, with each post in full.
- **Drafts:** a post with `draft: true` shows in `npm run dev` only. The `example-*` files are worked examples; copy one to start, then delete them.
- **Before the first post:** the home page leaves out its Blog section, and `/blog/` says that posts will appear there.
- **The end of a post:** the seal, the tags (and "Updated …" if the post has an `updated` date), then links to the previous and next posts, All posts and RSS.
- **Contents:** on windows 1100px and wider, the left margin lists the page's sections (on a post, its title and `##` headings; below 1240px, where that margin is narrow, the headings only) and marks the one being read; the right margin shows reading progress, the minutes left and Back to top. On a post, keyboards and screen readers reach the list before the text (on the home page it repeats the header's links, so it comes after). A post needs two or more `##` headings for the list; below 1100px the list sits under the post's summary instead.
- **Preview cards:** when you publish a post, run `npm run build && npm run cards`, commit the new `public/og/<file-name>.jpg`, and the post's links show its own card. Until then they show the site's card, and the build warns.

**In any post**, Markdown footnotes (`[^1]`) are set at the foot of the post, under a hairline; `**bold**` uses Crimson Pro's own semibold (there is no semibold italic, so bold inside italic is drawn by the browser); tables are set as the ledgers.

**In MDX**, two components are available without importing them:
- `<Note n={1}>…</Note>` puts a red-ink margin note beside the sentence it follows, in windows about 1366px and wider. Narrower, the note runs on inside that sentence, smaller and in red italic.
- `<Figure src={shot} alt="…" caption="…" n={2} />` sets a framed, numbered figure. Import the picture at the top of the MDX file (`import shot from '../../assets/…/shot.png'`) and number figures with `n`.

## Still to write

The site went live without these, so add them when you have the words:

- **About** (`src/data/about.md`): what you work on at NVIDIA, in plain words; what teaching taught you about building things; and a few lines on what you do away from work.
- **NVIDIA role** (`src/data/experience.yaml`): the optional `note` line under it.
- **Experience points** (`src/data/experience.yaml`): a few short `points` under each role, shown when its row is opened. For now only the four Stanford rows with a `link` open, to show it; a role with neither stays a plain row.
- **Blog posts**: copy an `example-*` file in `src/content/blog/` to start.

## Link preview cards

LinkedIn, Slack, iMessage and others show a card for a shared link: `public/og.jpg` for every page, and `public/og/<post>.jpg` for a post that has one. `scripts/og_cards.py` draws them from the built pages (name, tagline, the `role` in `site.ts`, the portrait, and each post's title, date and summary), so run it again after changing any of those:

```bash
npm run build && npm run cards   # then build again and commit public/og*
```

It needs Playwright for Python (`pip install playwright && python3 -m playwright install chromium`). Sites cache cards, so after changing one, refresh it with LinkedIn's Post Inspector. `public/og.png` is the old card, from before the cards were JPEG; nothing links to it now, but it stays so previews shared before the switch keep their picture.

## Search engines

A search for the name should find this site and know it is the same person as the GitHub and LinkedIn profiles:
- **Description:** `description` in `site.ts` is the snippet under the site's name in search results, and the text of a shared link. Keep it one sentence of about 150 characters, with facts the page shows. `/blog/` and the RSS feed use `blog.description`.
- **Structured data:** the home page tells search engines, in schema.org JSON-LD, about the site and the person: name, portrait, job and employer (the current industry row in `experience.yaml`), school (`education.yaml`), and the GitHub and LinkedIn profiles. Each post says it is a BlogPosting by that person, with its dates and tags.
- **Profiles:** the GitHub and LinkedIn links carry `rel="me"`. Put this site's address in the website field of both profiles, so the link runs both ways.
- **Sitemap:** `/sitemap-index.xml` lists the pages search engines may index, and dates each post by `updated`, or else `date`. `/blog/` joins it with the first published post.

## Checks

`npm run build` runs three checks after Astro:

- **`scripts/check-placeholders.mjs`** lists copy still in [square brackets], structured data included. Locally it only warns. In GitHub Actions it stops the deploy, so placeholders never go live. Set `ALLOW_PLACEHOLDERS=1` to override.
- **`scripts/check-glyphs.mjs`** fails if a page uses a Chinese character that is missing from the subset font.
- **`scripts/check-links.mjs`** fails on a link, picture, `#fragment` or preview card that leads nowhere; on a sitemap that lists a page marked noindex, or leaves out one search engines may index; on structured data that is not valid JSON; and on any email address other than the site's own, or a mail link to one. It warns when a published post has no card of its own.

## Fonts

All fonts are self-hosted from `src/assets/fonts/`, under the SIL Open Font License (licence texts alongside):

- **Crimson Pro:** a 300 display cut for the name and large headings, 400 roman and italic for text, and a 600 roman for bold in posts (only a page with bold text fetches it).
- **Xuandong Kaishu (玄冬楷书):** a brush regular script for the Chinese section labels and the closing 卷终, cut to the characters the site uses (about 7 KB).
- **IBM Plex Mono:** weights 400 and 500, copied unmodified from Google Fonts because its licence reserves the name "Plex".

After you add a new Chinese character, re-cut the subset (requires `pip install "fonttools[woff]"` and the Xuandong Kaishu release file):

```bash
python3 scripts/subset_fonts.py --zh XuandongKaishu.ttf
```

## Paper

The leaf's paper is three tiles a theme in `public/tex/` (`xuan-form-*`, `xuan-tooth-*`, `xuan-fibre-*`), drawn by `scripts/xuan_paper.py` and committed, so a build never runs it. To change the paper, edit the script and draw them again (requires `pip install numpy pillow`); `--preview DIR` also writes each tile 3 x 3, to look for seams, and the three laid together:

```bash
python3 scripts/xuan_paper.py --preview /tmp/xuan
```

The tiles' sizes are written out in `src/styles/global.css` too (at `--xf`): change them together.

## Email address

- **Where it lives:** `email` in `src/data/site.ts`. `src/components/Email.astro` sets it as a mail link, on the title page and, on wide screens, in the right margin.
- **Folding:** the address can break only before its "@", so in a short window the margin folds it onto two lines there. Copying it gives the address whole, and screen readers hear it once.
- **The only address:** `scripts/check-links.mjs` stops the build if any other email address, or a mail link to one, appears in a page, the feed or the sitemap. The structured data and the feed leave the address out.

## Deploy

`.github/workflows/deploy.yml` builds and publishes on every push to `main`. In the repository settings, Pages must use **GitHub Actions** as its source. `.github/workflows/ci.yml` checks pull requests.
