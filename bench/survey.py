"""Compare all sites. Writes bench/results/summary.json (no site names) and data/pairs.json (for the hand check)."""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
from trackermap.core import LINKED, MISSING, NAMED, Policy, compare, owners

FLOOR = 0.10  # below this share of visits, many "services" are the visitor's own browser add-ons
ADDONS = {"kaspersky-labs.com", "joinhoney", "google_translate"}
FAMILY = {"Google": "google.com mandiant.com youtube.com", "Meta (Facebook)": "facebook.com instagram.com whatsapp.com", "Microsoft": "microsoft.com linkedin.com github.com", "LinkedIn (Microsoft)": "microsoft.com linkedin.com github.com",
          "Amazon": "amazon.com amazon.co.uk imdb.com goodreads.com", "Cloudflare": "cloudflare.com", "Pinterest": "pinterest.com", "TikTok": "tiktok.com", "The Trade Desk": "thetradedesk.com",
          "Automattic (Gravatar)": "tumblr.com wordpress.org"}

def run(floor=FLOOR):
    d, table = json.loads((ROOT / "data/joined.json").read_text()), owners()
    for s in d["sites"]:
        p = Policy([x["text"] for x in s["policies"]])
        seen = {k: v for k, v in s["trackers"].items() if v >= floor and k not in ADDONS}
        own = {o for o, sites in FAMILY.items() if s["site"] in sites.split()}
        found, unknown = compare(seen, p, table, own)
        yield s, p, found, unknown

if __name__ == "__main__":
    rows = list(run()); good = [r for r in rows if not r[1].too_short]
    c, by, job = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for s, p, found, unknown in good:
        c["unknown services"] += len(unknown); c["points elsewhere"] += bool(p.points_elsewhere)
        for f in found: c[f.status] += 1; by[f.owner][f.status] += 1; job[f.job][f.status] += 1
        ads = [f for f in found if f.job == "ads and analytics"]
        c["sites with an ad or analytics owner"] += bool(ads); c["of those, one or more not named"] += any(f.status == MISSING for f in ads)
        c["not named, but points elsewhere"] += sum(f.status == MISSING for f in found) if p.points_elsewhere else 0
    print(len(rows), "sites;", len(good), "with a full policy text"); print(dict(c))
    for k, v in job.items(): print(k, dict(v))
    for k, v in sorted(by.items(), key=lambda t: -sum(t[1].values())): print(" ", k, dict(v))
    ad = lambda r: [f for f in r[2] if f.job == "ads and analytics"]
    missing = lambda rs: sum(any(f.status == MISSING for f in ad(r)) for r in rs)
    withad = [r for r in good if ad(r)]; strict = [r for r in withad if not r[1].points_elsewhere]
    companies = collections.defaultdict(lambda: [0, 0])
    for r in withad:
        for f in ad(r): companies[f.owner][0] += 1; companies[f.owner][1] += f.status == NAMED
    floors = []
    for fl in (0.05, 0.1, 0.2, 0.5):
        rs = [r for r in run(fl) if not r[1].too_short and ad(r)]; floors.append([fl, missing(rs), len(rs)])
    out = {"month": "November 2026", "policies": "30 December 2026", "sites": len(good), "elsewhere": c["points elsewhere"], "ad_sites": len(withad), "ad_missing": missing(withad),
           "strict_sites": len(strict), "strict_missing": missing(strict), "floors": floors,
           "companies": sorted(([k, *v] for k, v in companies.items() if v[0] >= 5), key=lambda x: (-x[1], x[0])),
           "jobs": {k: [v[NAMED], sum(v.values())] for k, v in job.items()},
           "heldout": json.loads((ROOT / "bench/heldout.json").read_text())}
    (ROOT / "src/trackermap/survey.json").write_text(json.dumps(out, indent=1) + "\n"); print({k: v for k, v in out.items()})
    (ROOT / "data/pairs.json").write_text(json.dumps([{"site": s["site"], **f.__dict__} for s, p, fs, _ in good for f in fs], indent=1))
