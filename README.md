# zhenglian99.github.io

Zheng Lian's personal site. It is a static [Astro](https://astro.build) site with no client-side JavaScript beyond a few lines for the theme switch, and GitHub Pages serves it.

The design is 书斋, "Scholar's study": a Western fine-press page with the proportions of a thread-bound Chinese book.
- **Margins and section marks:** a tall top margin, a double frame rule, and ink fishtail marks with vertical Song labels on each section.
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
| Name, tagline, links, the NOW / BEFORE / TAUGHT / STUDIED facts, Tools | `src/data/site.ts` |
| About text | `src/data/about.md` |
| Experience ledgers | `src/data/experience.yaml` |
| Education and courses | `src/data/education.yaml` |
| Projects | `src/content/projects/*.md(x)` |
| Essays | `src/content/writing/*.md(x)` |
| Colors, type, layout | `src/styles/global.css` |
| Paper texture (乌丝栏 ruled columns: grain tiles; the rules are CSS) | `public/tex/` |
| Portrait | `src/assets/portrait.jpg` |

**Projects and essays**
- **Order:** projects sort by `order`; plate I is the featured one on the home page. Essays sort by `date`.
- **Drafts:** an entry with `draft: true` shows in `npm run dev` only. The `example-*` files are worked examples of each page; copy one to start, then delete the examples.
- **Hidden sections:** the Projects and Writing sections, and their links in the menu, appear once at least one entry is published.

**In MDX**, two components are available without importing them:
- `<Note n={1}>…</Note>` puts a red-ink margin note beside the sentence it follows.
- `<Figure src={shot} alt="…" caption="…" n={2} />` sets a framed, numbered figure. Import the picture at the top of the MDX file (`import shot from '../../assets/…/shot.png'`) and number figures with `n`. On a project page with a cover, the cover is already FIG. 1.
- A published project needs `cover` and `coverAlt`; keep `draft: true` until it has a picture.

## Still to write

The site went live without these, so add them when you have the words:

- **About** (`src/data/about.md`): what you work on at NVIDIA, in plain words; what teaching taught you about building things; and a few lines on what you do away from work.
- **Now** (`src/data/site.ts`): an optional `note`, such as the team you're on.
- **NVIDIA role** (`src/data/experience.yaml`): the optional `note` line under it.
- **Projects and essays**: copy an `example-*` file in `src/content/` to start.

## Checks

`npm run build` runs two checks after Astro:

- **`scripts/check-placeholders.mjs`** lists copy still in [square brackets]. Locally it only warns. In GitHub Actions it stops the deploy, so placeholders never go live. Set `ALLOW_PLACEHOLDERS=1` to override.
- **`scripts/check-glyphs.mjs`** fails if a page uses a Chinese character that is missing from the subset font.

## Fonts

All fonts are self-hosted from `src/assets/fonts/`, under the SIL Open Font License (licence texts alongside):

- **Crimson Pro:** a 300 display cut for the name and large headings, and 400 roman and italic for text.
- **Xuandong Kaishu (玄冬楷书):** a brush regular script for the Chinese section labels, cut to the characters the site uses (about 10 KB).
- **IBM Plex Mono:** weights 400 and 500, copied unmodified from Google Fonts because its licence reserves the name "Plex".

After you add a new Chinese character, re-cut the subset (requires `pip install "fonttools[woff]"` and the Xuandong Kaishu release file):

```bash
python3 scripts/subset_fonts.py --zh XuandongKaishu.ttf
```

## Email address

The address never appears in the page, so address harvesters can't pick it up:
- **What visitors see:** "[first_name][last_initial] at cs.stanford.edu".
- **Where it lives:** `src/data/site.ts` holds the real address in two halves, plus that pattern.
- **How it works:** `src/components/Email.astro` puts the halves, reversed, in data attributes. A few lines at the end of `src/layouts/Base.astro` open a mail to the real address when someone clicks.

## Deploy

`.github/workflows/deploy.yml` builds and publishes on every push to `main`. In the repository settings, Pages must use **GitHub Actions** as its source. `.github/workflows/ci.yml` checks pull requests.
