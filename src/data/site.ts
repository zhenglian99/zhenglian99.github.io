// Who the site is about, and the short facts on the title page.
// Copy in [square brackets] is a placeholder: the deploy build stops until it is filled in.
// Optional: give the Now fact a `note`, e.g. note: ', on the … team'.

export const site = {
  name: 'Zheng Lian',
  title: 'Zheng Lian · Software Engineer',
  description: 'Zheng Lian is a software engineer at NVIDIA. Before that, computer science at Stanford.',
  tagline: 'I like building things.',
  // Never shown whole: the page shows `pattern`, and a click opens a mail to user@domain (see Email.astro).
  email: {
    user: 'zhengl',
    domain: 'cs.stanford.edu',
    pattern: { shown: '[first_name][last_initial]', spoken: 'first name and last initial' },
  },
  github: { url: 'https://github.com/zhenglian99', handle: 'zhenglian99' },
  linkedin: { url: 'https://www.linkedin.com/in/zheng-lian', handle: 'in/zheng-lian' },
};

/** NOW / BEFORE / TAUGHT / STUDIED beside the name. `note` is set in the lighter label ink. */
export const facts: { label: string; text: string; note?: string }[] = [
  { label: 'Now', text: 'Software engineer at NVIDIA since 2023' },
  { label: 'Before', text: 'Internships at Meta, NVIDIA and Goldwind; research in the Stanford Vision and Learning Lab' },
  { label: 'Taught', text: 'Head TA for CS 103 and CS 106A at Stanford' },
  { label: 'Studied', text: 'Computer science at Stanford, B.S. 2021 and M.S. 2022' },
];

/** Tools 文房, three to a row. */
export const tools = ['Python', 'C++', 'C', 'PyTorch', 'TensorFlow', 'NumPy', 'Bazel', 'JavaScript', 'React'];
