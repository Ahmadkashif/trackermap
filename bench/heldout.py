"""List every policy and company pair outside the survey where any loose search finds something, for reading by hand."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from survey import ROOT, run
from trackermap.core import MISSING, NAMED, owners

LOOSE = {}
for o in owners():
    LOOSE.setdefault(o.owner, set()).update(re.sub(r"[^a-z]", "", w.lower()) for w in (*o.words, o.owner.split(" (")[0]))

def simple(name, text):
    """The baseline: search for the company's main name, ignoring capitals."""
    return name.split(" (")[0].lower() in text.lower()

def pairs():
    table = {}
    for o in owners():
        w, d = table.setdefault(o.owner, ([], [])); w += o.words; d += o.domains
    for s, p, found, _ in run():
        if p.too_short: continue
        used = {f.owner for f in found}
        for name, (w, d) in table.items():
            if name in used: continue
            status, quote = p.names(w, d)
            squeezed = re.sub(r"[ \-.]", "", p.text.lower())
            yield {"site": s["site"], "owner": name, "tool": status == NAMED, "simple": simple(name, p.text), "loose": any(x in squeezed for x in LOOSE[name]), "quote": quote, "text": p.text}

if __name__ == "__main__":
    rows = list(pairs())
    print(len(rows), "pairs;", sum(r["loose"] for r in rows), "loose hits;", sum(r["tool"] for r in rows), "tool;", sum(r["simple"] for r in rows), "simple")
    k = 0
    for r in rows:
        if r["loose"] and not (r["tool"] and r["simple"]):
            t = r["text"]; q = r["quote"]
            if not r["tool"]:
                for w in sorted(LOOSE[r["owner"]], key=len, reverse=True):
                    m = re.search(r"[ \-.]?".join(map(re.escape, w)), t, re.I)
                    if m: q = " ".join(t[max(0, m.start() - 45):m.end() + 35].split()); break
            print(f'{r["site"]}|{r["owner"]}|tool={int(r["tool"])} simple={int(r["simple"])}|{q[:150]}')
