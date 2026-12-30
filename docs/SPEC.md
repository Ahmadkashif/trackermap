# trackermap: spec

**User:** a person who looks after a website's privacy page, or anyone who wants to compare a site's policy with what the site does.

## Acceptance criteria
1. Given a HAR file, the tool lists each outside web domain once and leaves out the site's own domains. A broken file gives one clear line and code 2.
2. Every owner in the built-in list has a link to that company's own page, and no domain has two owners.
3. A policy counts as naming a company by name, product, older name or domain. Ordinary words that look alike ("metadata", "laws", "stripe") do not count.
4. The result separates `named`, `only a link` and `not named`. Several texts can be given, and companies contacted before the cookie choice are marked.
5. The tool warns when the policy is very short or sends readers elsewhere, and never says that a law was broken.
6. Tracker Radar is never bundled. The download command prints its licence and the non-commercial limit.
7. The demo runs offline from a clean copy in under 60 seconds and writes one self-contained page. No real site is named in it.

## Out of scope
Visiting or crawling sites, legal judgement, services hidden behind the site's own address, and reading what was sent in each request.
