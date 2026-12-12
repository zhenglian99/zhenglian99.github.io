// Structured data (schema.org JSON-LD; Base.astro writes it into the head). The things that recur get one id each,
// so what the home page says about the person joins up with each post's author.
import { site } from '../data/site';

export function ld(siteUrl: URL) {
  const home = new URL('/', siteUrl).href;
  const id = { website: `${home}#website`, page: `${home}#page`, person: `${home}#person`, blog: `${home}blog/#blog` };
  return {
    home,
    id,
    /** The person, as an author: enough to stand alone on a page that does not carry the full Person. */
    author: { '@type': 'Person', '@id': id.person, name: site.name, url: home },
    /** The blog, for a post's isPartOf. */
    blog: { '@type': 'Blog', '@id': id.blog, url: `${home}blog/`, name: `Blog · ${site.name}`, isPartOf: { '@id': id.website } },
  };
}
