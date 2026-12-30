"""Download the two open archives, and keep the sites that are in both. Anonymous, a few minutes.

- WhoTracks.me, one month: which outside services real browsers saw on each site. CC BY 4.0, from its public bucket.
- Open Terms Archive: the text of privacy and cookie policies. ODC-BY 1.0, by git clone.
"""

import csv
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

MONTH = "2026-11"
DATA = Path(__file__).resolve().parent.parent / "data"
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
POLICIES = ("Privacy Policy", "Trackers Policy")


def git(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=stdin, capture_output=True, check=True, env=ENV).stdout


def base(host):
    """The part of a host name that somebody registered: shop.example.co.uk gives example.co.uk."""
    p = host.lower().split(".")
    return ".".join(p[-3:] if len(p) > 2 and len(p[-1]) == 2 and p[-2] in {"co", "com", "org", "net", "gov", "ac"} else p[-2:])


def main():
    DATA.mkdir(exist_ok=True)
    table = DATA / "sites_trackers.csv"
    if not table.exists():
        urllib.request.urlretrieve(f"https://s3.amazonaws.com/data.whotracks.me/{MONTH}/global/sites_trackers.csv", f"{table}.part")
        os.rename(f"{table}.part", table)
    for name, extra in (("contrib-declarations", []), ("contrib-versions", ["--filter=blob:none", "--no-checkout"])):
        if not (DATA / name).exists():
            subprocess.run(["git", "clone", "-q", "--depth", "1", *extra, f"https://github.com/OpenTermsArchive/{name}", str(DATA / name)], check=True, env=ENV)

    seen = {}
    for r in csv.DictReader(table.open()):
        seen.setdefault(r["site"], {})[r["tracker"]] = round(float(r["site_proportion"]), 4)
    wanted = {}
    for f in sorted((DATA / "contrib-declarations/declarations").glob("*.json")):
        if f.name.count(".history") or f.name.count(".filters"):
            continue
        service = json.loads(f.read_text())
        for kind in POLICIES:
            entry = service.get("terms", {}).get(kind) or {}
            url = entry.get("fetch") or next((c["fetch"] for c in entry.get("combine", []) if c.get("fetch")), "")
            site = base(urlparse(url).hostname or "")
            if site in seen:
                wanted.setdefault(site, {}).setdefault(service["name"], {})[kind] = url

    repo = DATA / "contrib-versions"
    tree = {}
    for line in git(repo, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if line:
            head, path = line.split(b"\t", 1)
            tree[path.decode()] = head.split()[2].decode()
    paths = {f"{service}/{kind}.md" for services in wanted.values() for service, kinds in services.items() for kind in kinds}
    oids = sorted({oid for p, oid in tree.items() if p in paths or p.startswith(tuple(x[:-3] + " #" for x in paths))})
    git(repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "origin", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "--stdin", stdin="\n".join(oids).encode() + b"\n")

    out = []
    for site, services in sorted(wanted.items()):
        texts = [{"service": s, "kind": k, "url": u, "text": git(repo, "cat-file", "blob", tree[p]).decode()} for s, kinds in services.items() for k, u in kinds.items()
                 for p in sorted(tree) if p == f"{s}/{k}.md" or p.startswith(f"{s}/{k} #")]
        if texts:
            out.append({"site": site, "trackers": seen[site], "policies": texts})
    (DATA / "joined.json").write_text(json.dumps({"month": MONTH, "versions": git(repo, "rev-parse", "HEAD").decode().strip(), "sites": out}, indent=1))
    print(len(out), "sites in both archives,", sum(len(s["policies"]) for s in out), "policy texts")


if __name__ == "__main__":
    main()
