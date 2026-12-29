"""Keeps the rock confirmation email ("tap to finish your sign-up") a twin of the metal one (Dec 28, 2026).
Copies Brevo template 1 (HeavyMusix double opt-in) into "HeavyMusix Rock double opt-in", with rock wording and rock links.
Run by hand from the "Rock confirmation email" workflow after the metal one is changed. Prints no secrets and no addresses."""
import json, os, re, sys, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fan_email import call
KEY, NAME = os.environ["BREVO_API_KEY"].strip(), "HeavyMusix Rock double opt-in"
try:
    ts = call("GET", "/smtp/templates?limit=50", KEY).get("templates", [])
    src = next(t for t in ts if t["id"] == 1)
    h = src["htmlContent"]
    for a, b in (("Where every Band and MetalHead belongs.", "HeavyMusix Rock &middot; Where the Rockers live."), ("biggest metal news", "biggest rock news"), ("metal shows", "rock shows"),
                 ("https://heavymusix.com/?ref=confirm", "https://heavymusix.com/rock/?ref=confirm")):
        if a not in h:
            print("WARNING: wording not found in the metal email:", a)
        h = h.replace(a, b)
    left = re.findall(r"[^<>]{0,40}\bmetal\b[^<>]{0,40}", h, re.I)
    if left:
        print("Still says metal:", left)
    body = {"templateName": NAME, "subject": src["subject"].replace("HeavyMusix", "HeavyMusix Rock"), "htmlContent": h, "tag": src.get("tag") or "optin", "isActive": True,
            "sender": {"name": "HeavyMusix Rock", "email": "info@heavymusix.com"}, "replyTo": "info@heavymusix.com"}
    old = next((t for t in ts if t["name"] == NAME), None)
    r = call("PUT", f"/smtp/templates/{old['id']}", KEY, body) if old else call("POST", "/smtp/templates", KEY, body)
    print("Rock confirmation email ready:", old["id"] if old else r.get("id"), "| tag:", body["tag"], "| subject:", body["subject"])
except urllib.error.HTTPError as e:
    print("Brevo answered", e.code, e.read().decode(errors="replace")[:200]); sys.exit(1)
