"""Do the privacy page and terms still match what the site does? (Heavy, Dec 28, 2026: "something to audit and review as we build",
after the privacy page still described one email list when we had two.) Notes every box a visitor can fill in, every sign-up form and every
outside service our pages talk to. When one is new or gone since the last review, the nightly health check lists it until someone reads
privacy.html and terms.html, corrects them if needed, and runs:  python3 scripts/legal_check.py --reviewed "what was checked"
Facts only: what is collected and where it goes. New promises, rights or contract wording are Heavy's and the attorney's."""
import datetime, glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = "social/legal_review.json"


def found():
    out = set()
    pages = [f for f in glob.glob("*.html") + glob.glob("rock/*.html") if not re.search(r"preview|announcement", f)]
    for f in pages + ["radio.js", "hmx.js", "doors.js", "rock/radio.js"]:
        if not os.path.exists(f):
            continue
        t = open(f, encoding="utf-8").read()
        side = "rock" if f.startswith("rock/") else "metal"
        for tag in re.findall(r"<(?:input|select|textarea)\b[^>]*>", t):
            n = re.search(r'\bname="([^"$\'+]+)"', tag)
            if n and 'type="hidden"' not in tag and n.group(1) != "email_address_check":
                out.add(f"visitors can fill in: {n.group(1)}")
        for u in re.findall(r"""SIGNUP\s*=\s*["'](https://[^"']+)""", t):
            out.add(f"{side} email sign-up form {u.rsplit('/', 1)[-1][:14]}")
        for h in re.findall(r"""(?:<script[^>]*\bsrc=|<iframe[^>]*\bsrc=|\bfetch\(|\.src\s*=\s*)["'](?:https?:)?//([a-z0-9.\-]+)""", t):
            out.add(f"outside service: {h}")
    return sorted(out)


def problems():
    seen = json.load(open(LOG, encoding="utf-8")) if os.path.exists(LOG) else {}
    now, old = set(found()), set(seen.get("found", []))
    p = [f"new since the last privacy review: {x}" for x in sorted(now - old)] + [f"gone since the last privacy review: {x}" for x in sorted(old - now)]
    for page in ("privacy.html", "terms.html"):
        t = open(page, encoding="utf-8").read()
        for w in ("HeavyMusix Rock", "Last updated"):
            if w not in t:
                p.append(f"{page} no longer mentions {w}")
    if "metal or rock" not in open("privacy.html", encoding="utf-8").read():
        p.append("privacy.html no longer covers both email lists")
    return p


if __name__ == "__main__":
    if "--reviewed" in sys.argv:
        json.dump({"_about": "What the site collects and which outside services it uses, as of the last time privacy.html and terms.html were read against it (scripts/legal_check.py).",
                   "reviewed": datetime.date.today().isoformat(), "note": sys.argv[-1], "found": found()}, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    r = problems()
    print("\n".join("- " + x for x in r) or "Legal pages: match what the site does.")
    sys.exit(1 if r else 0)
