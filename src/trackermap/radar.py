"""Optional: the much longer owner list from DuckDuckGo Tracker Radar. It is never bundled with this project."""

import json
import urllib.request
from pathlib import Path

from .core import Owner

COMMIT = "84a6cd7"
URL = f"https://raw.githubusercontent.com/duckduckgo/tracker-radar/{COMMIT}/build-data/generated/domain_map.json"
NOTICE = """DuckDuckGo Tracker Radar, https://github.com/duckduckgo/tracker-radar
Licence: Creative Commons BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/
It is for non-commercial use only. If you share anything made from it, credit it and use the same licence."""


def download(to: Path) -> int:
    part = Path(f"{to}.part")
    req = urllib.request.Request(URL, headers={"User-Agent": "trackermap"})
    with urllib.request.urlopen(req, timeout=120) as r:
        part.write_bytes(r.read())
    n = len(json.loads(part.read_text(encoding="utf-8")))
    part.replace(to)
    return n


def owners(path: Path, domains) -> list[Owner]:
    table = json.loads(Path(path).read_text(encoding="utf-8"))
    names: dict[str, list[str]] = {}
    for d in domains:
        if name := (table.get(d) or {}).get("displayName"):
            names.setdefault(name, []).append(d)
    return [Owner(name, "from Tracker Radar", ds, [name]) for name, ds in names.items()]
