import json
import re
import socket
from importlib.resources import files

import pytest

from trackermap import har, radar
from trackermap.cli import check, main
from trackermap.core import LINKED, MISSING, NAMED, Policy, compare, owners, registered

EX = files("trackermap") / "example"


def status(text, name="Google"):
    o = [x for x in owners() if x.owner == name]
    return Policy([text]).names([w for x in o for w in x.words], [d for x in o for d in x.domains])[0]


def log(tmp_path, *urls, name="x.har", title=None):
    d = {"log": {"entries": [{"request": {"url": u}} for u in urls]}}
    if title:
        d["log"]["pages"] = [{"title": title}]
    p = tmp_path / name
    p.write_text(json.dumps(d))
    return p


# 1. Outside hosts from a HAR file
def test_only_outside_web_hosts_are_kept(tmp_path):
    p = log(tmp_path, "https://www.shop.example/", "https://img.shop.example/a.png", "data:text/plain,hi", "blob:https://shop.example/1", "https://CDN.Stripe.com/x", "wss://a.sentry.io/s", "http://[bad")
    assert har.read(p) == ("shop.example", {"stripe.com": 1, "sentry.io": 1})


def test_a_look_alike_domain_is_outside(tmp_path):
    p = log(tmp_path, "https://shop.example/", "https://notshop.example/", "https://shop.example.evil.test/")
    assert set(har.read(p)[1]) == {"notshop.example", "evil.test"}


def test_page_address_wins_over_a_first_request_to_somebody_else(tmp_path):
    p = log(tmp_path, "https://www.googletagmanager.com/gtm.js", "https://shop.example/", title="https://shop.example/")
    assert har.read(p)[0] == "shop.example"


def test_registered_domains():
    assert [registered(h) for h in ("a.b.example.co.uk", "Example.com.", "10.0.0.1", "x.io")] == ["example.co.uk", "example.com", "10.0.0.1", "x.io"]


@pytest.mark.parametrize("text", ["", "[]", '{"log": {}}', '{"log": {"entries": []}}', '{"log": {"entries": [{"request": null}]}}', "not json"])
def test_a_broken_file_gives_one_clear_line(tmp_path, capsys, text):
    p = tmp_path / "b.har"
    p.write_text(text)
    assert main(["check", str(p), "--policy", str(EX / "policy.md")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("trackermap: ") and err.count("\n") == 1


# 2. Each owner has a source on its own page
def test_every_owner_has_a_page_and_no_domain_has_two_owners():
    seen = {}
    for o in owners():
        assert o.page.startswith("https://") and o.checked == "2026-12-31" and o.domains and o.words
        for d in o.domains:
            assert registered(d) == d and seen.setdefault(d, o.owner) == o.owner


# 3. Names, not look-alike words
@pytest.mark.parametrize("name,text", [
    ("Meta (Facebook)", "Meta tags and Meta data help search engines. Our metadata is public."),
    ("Amazon", "We follow all privacy LAWS and laws. Prize draws."),
    ("Stripe", "A stripe appears."),
    ("Pendo", "It may depend on you. We may suspend you."),
    ("Snap", "A quick Snapshot from the Snap store."),
    ("Adobe", "We market our services."),
    ("Google", "See [this story](https://news.example/tech/google-changes?veh=www.google.com)."),
])
def test_ordinary_words_do_not_count(name, text):
    assert status(text, name) == MISSING


@pytest.mark.parametrize("name,text", [
    ("Meta (Facebook)", "We use the Facebook pixel."), ("Meta (Facebook)", "Partners: Meta, X."), ("Google", "videos from Youtube"), ("Amazon", "hosted on **AWS**"),
    ("The Trade Desk", "The Trade\nDesk"), ("Comscore", "| scorecardresearch.com | UID |"), ("Criteo", "Critéo : [ici](https://x.example)"),
])
def test_products_older_names_and_domains_count(name, text):
    assert status(text, name) == NAMED


def test_a_bare_link_is_its_own_answer():
    assert status("Read [this notice](https://policies.google.com/privacy).") == LINKED


# 4. Comparison
def test_example_shop():
    own, found, unknown, policy, early = check(EX / "after.har", [EX / "policy.md"], EX / "before.har")
    got = {(f.owner, f.status) for f in found}
    assert own == "cedarlamp.example"
    assert got == {("Contentsquare", MISSING), ("Criteo", MISSING), ("Meta (Facebook)", MISSING), ("Microsoft", MISSING), ("OneTrust", MISSING), ("Sentry", MISSING), ("Google", NAMED), ("Stripe", NAMED)}
    assert unknown == ["criteo.net", "lampwidgets.example"]
    assert "facebook.net" in early and "clarity.ms" not in early


def test_a_second_list_can_supply_the_missing_name(tmp_path):
    extra = tmp_path / "partners.txt"
    extra.write_text("Criteo SA\nMicrosoft Clarity\n")
    found = check(EX / "after.har", [EX / "policy.md", extra])[1]
    assert {f.owner for f in found if f.status == MISSING} == {"Contentsquare", "Meta (Facebook)", "OneTrust", "Sentry"}


def test_a_company_is_not_an_outsider_on_its_own_site(tmp_path):
    p = log(tmp_path, "https://www.pinterest.com/", "https://s.pinimg.com/a.js")
    assert check(p, [EX / "policy.md"])[1] == []


# 5. Warnings that stop an unfair reading
def test_pointers_to_other_lists_and_short_texts_are_flagged(tmp_path, capsys):
    p = tmp_path / "p.md"
    p.write_text("For more, see our [Cookie Policy](https://shop.example/cookies).")
    assert main(["check", str(EX / "after.har"), "--policy", str(p)]) == 1
    out = capsys.readouterr().out
    assert "sends readers elsewhere" in out and "very short" in out and "does not mean a law was broken" in out
    assert not Policy(["We bake cookies. Our policy is kindness."]).points_elsewhere


# 6. Tracker Radar stays optional
def test_radar_file_names_unlisted_owners(tmp_path):
    f = tmp_path / "radar.json"
    f.write_text(json.dumps({"lampwidgets.example": {"displayName": "Lamp Widgets"}, "facebook.net": {"displayName": "Somebody Else"}}))
    _, found, unknown, *_ = check(EX / "after.har", [EX / "policy.md"], radar_file=f)
    assert unknown == ["criteo.net"]
    assert "Lamp Widgets" in {x.owner for x in found} and "Somebody Else" not in {x.owner for x in found}


def test_radar_command_prints_the_licence_first(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(radar, "download", lambda to: 3)
    assert main(["radar", "--out", str(tmp_path / "r.json")]) == 0
    out = capsys.readouterr().out
    assert "BY-NC-SA 4.0" in out and "non-commercial" in out


# 7. Demo
def test_demo_is_offline_and_self_contained(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(socket, "socket", lambda *a, **k: pytest.fail("network used"))
    out = tmp_path / "demo/index.html"
    assert main(["demo", "--out", str(out)]) == 0
    page = out.read_text(encoding="utf-8")
    assert "/*DATA*/null" not in page and not re.search(r"<(?:script|link|img)[^>]+(?:src|href)=|@import|url\(", page)
    s = json.loads((files("trackermap") / "survey.json").read_text(encoding="utf-8"))
    assert f"{s['ad_missing']} of {s['ad_sites']}" in capsys.readouterr().out


def test_packed_survey_holds_no_site_names():
    s = json.loads((files("trackermap") / "survey.json").read_text(encoding="utf-8"))
    names = {o.owner for o in owners()}
    assert all(c[0] in names for c in s["companies"]) and all(c[2] <= c[1] for c in s["companies"])
    assert not re.search(r"\w\.(?:com|org|net|io)\b", json.dumps(s))


def test_html_in_a_policy_cannot_break_the_page(tmp_path, monkeypatch):
    from trackermap import demo
    root = tmp_path / "pkg"
    (root / "example").mkdir(parents=True)
    for n in ("page.html", "survey.json", "example/after.har", "example/before.har"):
        (root / n).write_bytes((files("trackermap") / n).read_bytes())
    (root / "example/policy.md").write_text("Stripe </script><script>alert(1)</script>")
    monkeypatch.setattr(demo, "HERE", root)
    demo.run(tmp_path / "i.html")
    assert (tmp_path / "i.html").read_text(encoding="utf-8").count("</script>") == 1
