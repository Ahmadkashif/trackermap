"""Owners of outside services, and whether a policy names them."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

NAMED, LINKED, MISSING = "named", "only a link", "not named"
ELSEWHERE = re.compile(
    r"[^.\n]{0,90}\b(?:(?:list|table)s? of (?:\S+ ){0,3}?(?:partners|vendors|third[- ]part\w+|cookies|(?:service )?providers|sub-?processors)"
    r"|(?:cookies?|trackers?|tracking technolog\w+)(?: and \S+(?: technolog\w+)?)? (?:policy|notice|statement|settings|preferences|declaration|list|table)"
    r"|sub-?processors? (?:list|page))\b[^.\n]{0,70}", re.I)
SHORT = 3000  # a policy text shorter than this is probably an error page or a stub


@dataclass
class Owner:
    owner: str
    job: str
    domains: list[str]
    words: list[str]
    ids: list[str] = field(default_factory=list)
    page: str = ""
    checked: str = ""


@dataclass
class Finding:
    owner: str
    job: str
    status: str
    seen: list[str]           # domains or service ids
    share: float | None       # share of visits, when known
    quote: str = ""


def owners(path: Path | None = None) -> list[Owner]:
    return [Owner(**o) for o in json.loads((path or Path(__file__).with_name("owners.json")).read_text(encoding="utf-8"))]


def registered(host: str) -> str:
    """shop.example.co.uk gives example.co.uk. A short rule, not the full public suffix list."""
    p = host.lower().rstrip(".").split(".")
    if len(p) < 3 or all(x.isdigit() for x in p):
        return ".".join(p)
    return ".".join(p[-3:] if len(p[-1]) == 2 and p[-2] in {"co", "com", "org", "net", "gov", "ac", "edu"} else p[-2:])


def split_links(text: str) -> tuple[str, set[str]]:
    """What a reader sees, and the hosts the links go to. Text inside a link's query does not count."""
    urls = []
    keep = lambda m: (urls.append(m.group(0)), " ")[1]
    seen = re.sub(r"(?<=\])\([^()\s]*(?:\([^()\s]*\)[^()\s]*)*(?:\s+\"[^\"]*\")?\)", keep, text)
    seen = re.sub(r"(?:https?://|www\.)[^\s)>\]|]+", keep, seen)
    return re.sub(r"[*_\\]+", "", seen), {m.group(1).lower() for u in urls if (m := re.match(r"\(?<?(?:https?:)?(?://)?((?:[\w-]+\.)+[a-z]{2,})", u, re.I))}


def pattern(word: str) -> re.Pattern:
    # Capitals matter: "Stripe" is a company, "stripe" is not. "Meta" must not match "Meta tags" or "Meta data".
    tail = r"(?![\w-])(?!\s+(?:tags?|data|descriptions?|information)\b)" if word == "Meta" else r"(?!\w)"
    return re.compile(r"(?<!\w)" + re.escape(word).replace(r"\ ", r"\s+") + tail)


class Policy:
    def __init__(self, texts: list[str]):
        parts = [split_links(t) for t in texts]
        self.text, self.links = "\n".join(p[0] for p in parts), {registered(h) for p in parts for h in p[1]}

    @property
    def too_short(self) -> bool:
        return len(self.text) < SHORT

    @property
    def points_elsewhere(self) -> str:
        """Words that send readers to a list or cookie page we may not have. A missing name may simply be there."""
        m = ELSEWHERE.search(self.text)
        return " ".join(m.group(0).split()) if m else ""

    def around(self, m: re.Match) -> str:
        """The words near a match, on its own line, cut between words."""
        a, b = self.text.rfind("\n", 0, m.start()) + 1, self.text.find("\n", m.end())
        before, after = self.text[a:m.start()], self.text[m.end():b if b >= 0 else None]
        if len(before) > 90:
            before = "... " + before[-90:].partition(" ")[2]
        if len(after) > 90:
            after = after[:90].rpartition(" ")[0] + " ..."
        return " ".join((before + m.group(0) + after).split())

    def names(self, words: list[str], domains: list[str]) -> tuple[str, str]:
        found = [m for w in words if (m := pattern(w).search(self.text))]
        found += [m for d in domains if (m := re.search(r"(?<![\w-])" + re.escape(d) + r"(?![\w-])", self.text))]
        if found:
            m = min(found, key=lambda m: m.start())
            return NAMED, self.around(m)
        return (LINKED, "") if self.links & set(domains) else (MISSING, "")


def compare(seen: dict[str, float | None], policy: Policy, table: list[Owner], own: set[str] = frozenset()) -> tuple[list[Finding], list[str]]:
    """`seen` maps a domain or a service id to its share of visits. `own` holds owners that run the site themselves."""
    by = {k: o for o in table for k in (*o.domains, *o.ids)}
    words, domains = {}, {}  # one company can have several jobs, but it has one set of names
    for o in table:
        words.setdefault(o.owner, []).extend(o.words)
        domains.setdefault(o.owner, []).extend(o.domains)
    groups, unknown = {}, []
    for k in sorted(seen):
        o = by.get(k)
        if o is None:
            unknown.append(k)
        elif o.owner not in own:
            groups.setdefault((o.owner, o.job), (o, []))[1].append(k)
    out = []
    for (name, job), (o, keys) in groups.items():
        status, quote = policy.names(words[name], domains[name])
        shares = [seen[k] for k in keys if seen[k] is not None]
        out.append(Finding(name, job, status, keys, max(shares) if shares else None, quote))
    order = {MISSING: 0, LINKED: 1, NAMED: 2}
    return sorted(out, key=lambda f: (order[f.status], f.job != "ads and analytics", -(f.share or 0), f.owner)), unknown
