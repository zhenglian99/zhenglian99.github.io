// Who the site is about: name, tagline and links for the title page.
// Copy in [square brackets] is a placeholder: the deploy build stops until it is filled in.

export const site = {
  name: 'Zheng Lian',
  title: 'Zheng Lian',
  // The search snippet and the description shared links carry: one sentence of about 150 characters, facts from the page only.
  description:
    'Zheng Lian is a software engineer at NVIDIA who studied computer science at Stanford (B.S. 2021, M.S. 2022) and was a head TA for CS 103 and CS 106A.',
  tagline: 'I like building things.',
  role: 'Software engineer at NVIDIA', // under the tagline on the link preview card (scripts/og_cards.py), and its alt text
  // What the blog is: the description of /blog/ and of the RSS feed.
  blog: { description: 'Essays and notes by Zheng Lian, a software engineer at NVIDIA.' },
  // Never shown whole: the page shows `pattern` at `domain`, as plain text (see Email.astro).
  email: {
    domain: 'cs.stanford.edu',
    pattern: { shown: '[first_name][last_initial]', spoken: 'first name and last initial' },
  },
  github: { url: 'https://github.com/zhenglian99', handle: 'zhenglian99' },
  linkedin: { url: 'https://www.linkedin.com/in/zheng-lian', handle: 'in/zheng-lian' },
};
