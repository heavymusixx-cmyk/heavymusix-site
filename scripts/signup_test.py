"""Checks the email sign-up form with a broken address (never adds anyone). Fails if the form asks for a box our pages don't send."""
import json, re, sys, urllib.error, urllib.parse, urllib.request
URL = re.search(r"var SIGNUP = '([^']+)'", open("radio.js", encoding="utf-8").read()).group(1)


def post(fields):
    d = {"email_address_check": "", "locale": "en", "html_type": "simple", **fields}
    req = urllib.request.Request(URL + "?isAjax=1", data=urllib.parse.urlencode(d).encode(), headers={"User-Agent": "Mozilla/5.0 (HeavyMusix form check)", "Origin": "https://heavymusix.com"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


res = {}
for name, f in (("email only", {"EMAIL": "not-an-address"}), ("email and blank city", {"EMAIL": "not-an-address", "CITY": ""}), ("email and filler city", {"EMAIL": "not-an-address", "CITY": "Not given"})):
    s, b = post(f)
    print(f"{name}: HTTP {s} {b[:500]}")
    try:
        res[name] = json.loads(b)
    except ValueError:
        res[name] = {}
form = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "replace")
print("fields on the form:", re.findall(r'<(?:input|select)[^>]*name="([A-Z_]+)"[^>]*', form))
print("required:", re.findall(r'data-required="true"[^>]*|name="[A-Z_]+"[^>]*required', form)[:6])
if "CITY" in (res["email and filler city"].get("errors") or {}):
    sys.exit("The form refuses our sign-ups: CITY")
