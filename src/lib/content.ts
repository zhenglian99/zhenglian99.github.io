import { getCollection, type CollectionEntry } from 'astro:content';

const visible = ({ data }: { data: { draft: boolean } }) => import.meta.env.DEV || !data.draft;

/** Published blog posts, newest first (drafts too while developing). */
export async function posts(): Promise<CollectionEntry<'blog'>[]> {
  const all = await getCollection('blog', visible);
  return all.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** "2023 – now", "Jun – Sep 2022", "Jun 2020 – Jun 2021". */
export function dateRange(start: string, end?: string): string {
  const [sy, sm] = start.split('-').map(Number);
  if (!end) return `${sy} – now`;
  const [ey, em] = end.split('-').map(Number);
  // No-break spaces keep a month with its year, so a range only ever breaks at the dash.
  if (sy === ey) return `${MONTHS[sm - 1]} – ${MONTHS[em - 1]}\u00a0${ey}`;
  return `${MONTHS[sm - 1]}\u00a0${sy} – ${MONTHS[em - 1]}\u00a0${ey}`;
}

const fmt = (opts: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-US', { ...opts, timeZone: 'UTC' });
export const monthYear = (d: Date) => fmt({ month: 'long', year: 'numeric' }).format(d);
export const longDate = (d: Date) => fmt({ month: 'long', day: 'numeric', year: 'numeric' }).format(d);
/** A date for machines (ISO 8601). A post dated by the day alone stays a day, so no time zone can move it to the day before. */
export const isoDate = (d: Date) => (d.toISOString().endsWith('T00:00:00.000Z') ? d.toISOString().slice(0, 10) : d.toISOString());

/** About 230 words a minute. */
export const readingTime = (body = '') => Math.max(1, Math.round(body.split(/\s+/).filter(Boolean).length / 230));

/** Keep course codes from breaking across lines: "CS 106A" stays together. */
export const keepCodes = (s: string) => s.replace(/\b(CS|EE|ME) (\w)/g, '$1 $2');
