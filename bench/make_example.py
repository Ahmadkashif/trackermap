"""Write the made-up shop used by the demo and the tests. Nothing here is a real site."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "src/trackermap/example"
SHOP = "https://www.cedarlamp.example/"
BEFORE = ["", "app.js", "https://www.googletagmanager.com/gtm.js?id=GTM-MADEUP", "https://cdn.cookielaw.org/otSDKStub.js", "https://connect.facebook.net/en_US/fbevents.js", "https://fonts.gstatic.com/s/a.woff2"]
AFTER = BEFORE + ["https://www.google-analytics.com/g/collect?v=2", "https://js.stripe.com/v3/", "https://www.clarity.ms/tag/madeup", "https://t.contentsquare.net/uxa/madeup.js", "https://static.criteo.net/js/ld.js", "https://dynamic.criteo.com/js/ld/ld.js",
                  "https://o1.ingest.sentry.io/api/1/envelope/", "https://cdn.lampwidgets.example/w.js", "wss://live.cedarlamp.example/socket", "data:image/png;base64,AAAA"]
POLICY = """# Cedar Lamp privacy policy (made up for this demo)

Cedar Lamp sells desk lamps. This policy says what we do with data about you. It is not a real policy and Cedar Lamp is not a real shop.

## Payments
Card payments are handled by Stripe. We never see your full card number.

## Measuring our site
We use Google Analytics to count visits and see which pages people read.

## Advertising
We work with selected advertising partners to show you lamps you may like. Meta tags on our pages help search engines, and our metadata is public.

## How we use the site
We record errors so we can fix them, and we look at how people move around our pages. If you hover over a picture, a stripe appears.
"""
def har(urls):
    full = [u if ":" in u else SHOP + u for u in urls]
    return {"log": {"version": "1.2", "creator": {"name": "made up", "version": "1"}, "pages": [{"id": "p1", "title": SHOP}], "entries": [{"pageref": "p1", "request": {"method": "GET", "url": u}} for u in full]}}
(OUT / "before.har").write_text(json.dumps(har(BEFORE), indent=1) + "\n")
(OUT / "after.har").write_text(json.dumps(har(AFTER), indent=1) + "\n")
(OUT / "policy.md").write_text(POLICY)
