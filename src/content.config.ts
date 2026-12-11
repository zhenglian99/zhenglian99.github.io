import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import { z } from 'astro/zod';

const month = z.string().regex(/^\d{4}-(0[1-9]|1[0-2])$/, 'use "YYYY-MM"');

const experience = defineCollection({
  loader: file('src/data/experience.yaml'),
  schema: z.object({
    group: z.enum(['industry', 'teaching']),
    role: z.string(),
    org: z.string(),
    start: month,
    end: month.optional(),
    note: z.string().optional(),
  }),
});

const education = defineCollection({
  loader: file('src/data/education.yaml'),
  schema: z.object({
    school: z.string(),
    degrees: z.array(z.object({ degree: z.string(), year: z.number() })),
    courses: z.array(z.object({ code: z.string(), title: z.string() })),
  }),
});

// Files starting with _ are ignored. Entries with draft: true show in `npm run dev` only.
const projects = defineCollection({
  loader: glob({ pattern: '**/[^_]*.{md,mdx}', base: './src/content/projects' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      summary: z.string(),
      year: z.union([z.number(), z.string()]),
      role: z.string().optional(),
      stack: z.array(z.string()).default([]),
      links: z
        .object({ code: z.url().optional(), demo: z.url().optional(), paper: z.url().optional() })
        .default({}),
      cover: image().optional(),
      coverAlt: z.string().optional(),
      caption: z.string().optional(),
      /** Plate order: 1 is the featured project. */
      order: z.number().default(99),
      draft: z.boolean().default(false),
    })
      .refine((d) => d.draft || (d.cover && d.coverAlt?.trim()), {
        message: 'A published project needs cover and coverAlt (keep draft: true until it has a picture)',
        path: ['cover'],
      }),
});

const writing = defineCollection({
  loader: glob({ pattern: '**/[^_]*.{md,mdx}', base: './src/content/writing' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    updated: z.coerce.date().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { experience, education, projects, writing };
