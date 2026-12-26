"""Sets HeavyMusix's own Bluesky banner and bio (Dec 26, 2026: the page had no banner). Run by the "Bluesky profile" workflow."""
import json, os, urllib.request
API = "https://bsky.social/xrpc/"
BIO = ("Where every Band and MetalHead belongs. Free metal radio 24/7, metal news and shows near you, worldwide. "
       "Real music only. 🤘\n\nListen free: heavymusix.com\nOne metal email a week: heavymusix.com/join")


def call(path, data=None, headers=None, raw=None, ctype="application/json"):
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    r = urllib.request.Request(API + path, data=body, headers={"Content-Type": ctype, "User-Agent": "HeavyMusix", **(headers or {})})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.loads(x.read())


ses = call("com.atproto.server.createSession", {"identifier": os.environ["BLUESKY_HANDLE"].strip().lstrip("@"),
                                                "password": os.environ["BLUESKY_APP_PASSWORD"].strip()})
auth = {"Authorization": "Bearer " + ses["accessJwt"]}
old = call(f"com.atproto.repo.getRecord?repo={ses['did']}&collection=app.bsky.actor.profile&rkey=self", headers=auth)
rec = old["value"]   # keeps the name, picture and anything else already there
rec["description"] = BIO
rec["banner"] = call("com.atproto.repo.uploadBlob", headers=auth, raw=open("/tmp/bsky-banner.jpg", "rb").read(), ctype="image/jpeg")["blob"]
call("com.atproto.repo.putRecord", {"repo": ses["did"], "collection": "app.bsky.actor.profile", "rkey": "self", "record": rec, "swapRecord": old["cid"]}, auth)
print("Bluesky profile updated")
