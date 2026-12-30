"""Command line."""

import argparse
import sys
from pathlib import Path

from . import demo, har, radar
from .core import MISSING, NAMED, Policy, compare, owners


def check(site_har, policies, before=None, site=None, radar_file=None):
    own, seen = har.read(site_har, site)
    early = set()
    if before:
        early = set(har.read(before, own)[1])
        for d in early:
            seen.setdefault(d, 0)
    table = owners()
    known = {d for o in table for d in o.domains}
    if radar_file:
        table += radar.owners(radar_file, [d for d in seen if d not in known])
    policy = Policy([Path(p).read_text(encoding="utf-8", errors="replace") for p in policies])
    mine = {o.owner for o in table if own in o.domains}
    found, unknown = compare(dict.fromkeys(seen), policy, table, mine)
    return own, found, unknown, policy, early


def show(own, found, unknown, policy, early, before_given) -> None:
    print(f"{own} contacted {len({f.owner for f in found})} outside companies we know, and {len(unknown)} domains we do not.\n")
    for f in found:
        flag = "  before any choice" if early & set(f.seen) else ""
        print(f"  {f.status.upper():<12} {f.owner:<24} {f.job:<18} {', '.join(f.seen)}{flag}")
        if f.status == NAMED:
            print(f"               \"{f.quote}\"")
    if unknown:
        print("\n  Owner not in our list:", ", ".join(unknown))
    if before_given:
        print("\n  'before any choice' means it was already in the log you saved before clicking the cookie banner.")
    if policy.too_short:
        print("\n  The policy text is very short. Check that it is the whole policy.")
    if policy.points_elsewhere:
        print(f'\n  The policy also sends readers elsewhere: "{policy.points_elsewhere}"\n  Add that page with another --policy before you conclude anything.')
    print("\n  'Not named' means the name is not in the text you gave. It does not mean a law was broken.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="trackermap", description="Compare the outside companies a website contacts with the ones its policy names.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="compare a saved network log with the policy text")
    c.add_argument("har", type=Path, help="HAR file saved from the browser's network panel")
    c.add_argument("--policy", type=Path, action="append", required=True, help="policy or partner list as text or Markdown; repeat for more")
    c.add_argument("--before", type=Path, help="a second HAR, saved before you answered the cookie banner")
    c.add_argument("--site", help="the site's own domain, if the file does not make it clear")
    c.add_argument("--radar", type=Path, help="owner list saved by 'trackermap radar' (non-commercial use only)")
    r = sub.add_parser("radar", help="download DuckDuckGo's longer owner list, for non-commercial use")
    r.add_argument("--out", type=Path, default=Path("tracker-radar-domain-map.json"))
    d = sub.add_parser("demo", help="check a made-up shop, show the survey, write demo/index.html")
    d.add_argument("--out", type=Path, default=Path("demo/index.html"))
    a = ap.parse_args(argv)
    try:
        if a.cmd == "demo":
            return demo.run(a.out)
        if a.cmd == "radar":
            print(radar.NOTICE)
            print(f"\nSaved {radar.download(a.out)} domains to {a.out}")
            return 0
        result = check(a.har, a.policy, a.before, a.site, a.radar)
    except (har.HarError, OSError, ValueError) as e:
        print(f"trackermap: {e}", file=sys.stderr)
        return 2
    show(*result, bool(a.before))
    return 1 if any(f.status == MISSING for f in result[1]) else 0


if __name__ == "__main__":
    sys.exit(main())
