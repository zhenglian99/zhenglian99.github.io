// Who the site is about: name, tagline and links for the title page.
// Copy in [square brackets] is a placeholder: the deploy build stops until it is filled in.

export const site = {
  name: 'Zheng Lian',
  title: 'Zheng Lian',
  description: 'Zheng Lian is a software engineer at NVIDIA. Before that, computer science at Stanford.',
  tagline: 'I like building things.',
  role: 'Software engineer', // the foot of the link preview card (scripts/og_cards.py)
  // Never shown whole: the page shows `pattern` at `domain`, as plain text (see Email.astro).
  email: {
    domain: 'cs.stanford.edu',
    pattern: { shown: '[first_name][last_initial]', spoken: 'first name and last initial' },
  },
  github: { url: 'https://github.com/zhenglian99', handle: 'zhenglian99' },
  linkedin: { url: 'https://www.linkedin.com/in/zheng-lian', handle: 'in/zheng-lian' },
};
