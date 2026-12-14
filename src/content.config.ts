import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import { z } from 'astro/zod';

const month = z.string().regex(/^\d{4}-(0[1-9]|1[0-2])$/, 'use "YYYY-MM"');

const experience = defineCollection({
  loader: file('src/data/experience.yaml'),
  schema: z.object({
    group: z.enum(['industry', 'research', 'teaching']),
    role: z.string(),
    org: z.string(),
    start: month,
    end: month.optional(),
    note: z.string().optional(),
    /** What the role was, a few short lines; shown when the row is opened. */
    points: z.array(z.string()).optional(),
    /** A page about the team, project or course. */
    link: z.url().optional(),
  }),
});

const education = defineCollection({
  loader: file('src/data/education.yaml'),
  schema: z.object({
    school: z.string(),
    degrees: z.array(z.object({ degree: z.string(), year: z.number() })),
  }),
});

// Files starting with _ are ignored. Entries with draft: true show in `npm run dev` only.
const blog = defineCollection({
  loader: glob({ pattern: '**/[^_]*.{md,mdx}', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    updated: z.coerce.date().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { experience, education, blog };
