"""The demo: check a made-up shop now, then show the survey of real sites that is packed as summary figures."""

import json
from importlib.resources import files
from pathlib import Path

from .core import owners

HERE = files("trackermap")


def run(out: Path) -> int:
    from .cli import check, show
    ex = HERE / "example"
    result = check(ex / "after.har", [ex / "policy.md"], ex / "before.har")
    print("A made-up shop, checked now:\n")
    show(*result, True)
    s = json.loads((HERE / "survey.json").read_text(encoding="utf-8"))
    print(f"\nReal sites (summary of an earlier run, {s['month']}):")
    print(f"  {s['ad_missing']} of {s['ad_sites']} sites with an ad or analytics company we know leave at least one out of the policy text.")
    print(f"  {s['strict_missing']} of {s['strict_sites']} when we keep only policies that do not send readers to a cookie page or another list.")
    own, found, unknown, policy, early = result
    data = {"survey": s, "owners": len({o.owner for o in owners()}), "shop": {"site": own, "unknown": unknown, "found": [{**f.__dict__, "early": bool(early & set(f.seen))} for f in found]}}
    page = (HERE / "page.html").read_text(encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
    print(f"\nWrote {out}")
    return 0
