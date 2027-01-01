"""Deletes, for good, only the posts listed "to delete" in social/taken_down.json (Heavy sees the exact list first).
    python3 scripts/take_down.py check     looks each one up and says what it would do
    python3 scripts/take_down.py delete    deletes the ones that match
A post is skipped when its words don't match the saved copy or it has passed 150 views (Instagram, Threads)."""
import json, os, sys, urllib.error, urllib.parse, urllib.request

LOG, mode = "social/taken_down.json", sys.argv[1]
G, T = "https://graph.facebook.com/v21.0/", "https://graph.threads.net/v1.0/"


def req(url, method="GET", **q):
    tok = (os.environ["THREADS_TOKEN"].strip().strip('"') if url.startswith(T) else os.environ["META_PAGE_TOKEN"].strip())
    r = urllib.request.Request(url + "?" + urllib.parse.urlencode({**q, "access_token": tok}), method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as e:
        try: why = json.loads(e.read())["error"]["message"]
        except Exception: why = ""
        raise RuntimeError(f"HTTP {e.code} {why}"[:220]) from None


d = json.load(open(LOG, encoding="utf-8"))
for p in d["posts"]:
    if p["status"] != "to delete":
        continue
    k, pid = p["platform"], p["id"]
    base = T if k == "threads" else G
    field = {"instagram": "caption", "facebook": "message", "threads": "text"}[k]
    name = f"{k} {pid} {p['text'][:45]!r}"
    try:
        now = req(base + pid, fields=field + (",permalink" if k != "facebook" else ",permalink_url"))
        if (now.get(field) or "")[:40] != p["text"][:40]:
            print("SKIP, words differ:", name); continue
        if k != "facebook":
            v = req(base + pid + "/insights", metric="views")["data"][0]
            v = (v.get("values") or [{}])[0].get("value", 0)
            if v > 150:
                print(f"SKIP, {v} views now:", name); continue
        if mode == "delete":
            req(base + pid, "DELETE")
            try: req(base + pid, fields="id"); gone = False
            except RuntimeError: gone = True
            p["status"] = "deleted 2027-01-01" if gone else "delete sent, still visible"
            print(p["status"], name)
        else:
            print("ok to delete:", name)
    except RuntimeError as e:
        p["last_error"] = str(e); print("NOT done:", name, e)
json.dump(d, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
