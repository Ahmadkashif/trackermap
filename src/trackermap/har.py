"""Read the outside hosts from a HAR file, the network log any browser can save.

Only page and request addresses are read. Cookies, headers and bodies in the file are never looked at or printed.
"""

import json
from pathlib import Path
from urllib.parse import urlsplit

from .core import registered


class HarError(ValueError):
    pass


def host(url) -> str:
    try:
        u = urlsplit(url if isinstance(url, str) else "")
        return (u.hostname or "") if u.scheme in {"http", "https", "ws", "wss"} else ""
    except ValueError:
        return ""


def read(path: Path, site: str | None = None) -> tuple[str, dict[str, int]]:
    """The site's own domain, and how many requests went to each outside domain."""
    try:
        log = json.loads(Path(path).read_text(encoding="utf-8-sig"))["log"]
        hosts = [h for e in log["entries"] if (h := host(e["request"]["url"]))]
    except (ValueError, KeyError, TypeError) as e:
        raise HarError(f"{path} is not a HAR file") from e
    if not hosts:
        raise HarError(f"{path} has no web requests in it")
    pages = log.get("pages")
    title = host(pages[0].get("title")) if isinstance(pages, list) and pages and isinstance(pages[0], dict) else ""
    own = registered(site or title or hosts[0])
    out: dict[str, int] = {}
    for h in hosts:
        d = registered(h)
        if d != own:
            out[d] = out.get(d, 0) + 1
    return own, out
