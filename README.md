# trackermap

Most websites contact outside companies while you read them, and a privacy policy should help you learn which ones. trackermap lists the companies a page contacted and shows which of them the policy text never names.

![The demo page: a made-up shop checked line by line, then results for real sites](demo/screenshot.png)

## Quick start

You need Python 3.12 and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run trackermap demo        # works offline, writes demo/index.html
```

To check a site of your own:

1. Open the browser's developer tools, go to the Network tab, load the page, and save the log as a HAR file. A HAR file can hold cookies, so keep it private. trackermap reads only the addresses in it.
2. Save the policy as a text or Markdown file. If the site has a cookie page or a partner list, save that too.

```sh
uv run trackermap check site.har --policy privacy.md --policy cookies.md
uv run trackermap check after.har --before before.har --policy privacy.md
```

`--before` takes a second log, saved before you answered the cookie banner. Companies already in it are marked. The command ends with code 1 if a company is not named, 0 if all are named, and 2 if a file cannot be read.

## How it works

1. It takes the outside domains from the log and looks up who owns each one. The built-in list has 42 companies and 63 domains. Each owner was confirmed on the company's own page, and `src/trackermap/owners.json` has the link.
2. It looks for the company in the policy text by its name, its older names, its products or its domain. Capitals count, so "Stripe" is a company and "stripe" is not, and "metadata" is not Meta.
3. It answers `named`, `only a link` or `not named`, and quotes the line it found.
4. It warns when the policy is very short, or sends readers to a cookie page or another list.

These are plain rules. No language model is used.

## Results on real sites

We joined two open archives: services seen by real browsers (WhoTracks.me, November 2026) and policy texts (Open Terms Archive, copy of 30 December 2026). 134 sites are in both with a full text. We count a service when it was seen on at least 10% of visits, because rarer ones are often the visitor's own browser add-ons.

| | Sites with an ad or analytics company we know | At least one is not named |
|---|---|---|
| All policies | 97 | 65 |
| Only policies that do not mention a cookie page, cookie settings or another list | 24 | 17 |

The second row is the fairer one, and it is small. 94 of the 134 policies point somewhere we did not look. For that reason no site is named in this project. With other cut-offs the first row is 78 of 107 (5% of visits), 55 of 90 (20%) and 38 of 70 (50%).

**Does the name check work?** We tested 5,185 pairs of a policy and a company that were not used to write the rules.

| | Right "named" | Wrong "named" | Missed |
|---|---|---|---|
| trackermap | 206 | 0 | 2 |
| Search for the company's main name, ignoring capitals | 167 | 11 | 41 |

The AI coding assistant that helped build this did the reading, once, with no second reader. It read every match, and every pair where a looser search found something. A name that no search could find would not be counted as missed. One of the two misses, "Critéo" with an accent, was fixed after the test.

**A name is a low bar.** We read 60 passages that counted as "named". Only 28 say that the company does a job for the site or gets data from it. Many of the others are about signing in with Google or Facebook.

## Limits

- "Not named" is about the text you gave. It does not show that a law was broken. Many laws let a policy describe kinds of partners.
- A service behind the site's own address, or data sent on by the site's server, does not show in a browser log.
- Domains outside the 42 companies are listed as "owner not in our list".
- The browser data is worldwide. A service may load only in some countries, or only after a visitor agrees.
- Registered domains are worked out with a short rule, not the full public suffix list.
- The survey ships as summary figures. To run it again: `python bench/fetch.py`, then `uv run python bench/survey.py`.

## A longer owner list, for non-commercial use

`uv run trackermap radar` downloads the owner list from DuckDuckGo Tracker Radar (38,371 domains) and `check --radar FILE` uses it. That list is under CC BY-NC-SA 4.0, so it is **not** part of this project and you may use it only for non-commercial work. As a cross-check, 62 of our 63 domains are in it, and each has the same company, its parent or its legal name there.

## Data and licence

Code: MIT. Data: see [DATA_LICENSES.md](DATA_LICENSES.md).
