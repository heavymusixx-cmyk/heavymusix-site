"""TikTok posting for the HeavyMusix robots (owner, Dec 19, 2026: "fix TikTok so we can post it automatically").

How it works:
- Heavy connects his TikTok account once on heavymusix.com/tiktok-connect.html (a hidden page). TikTok hands back a
  one-time code; the "TikTok connect" workflow trades it for a refresh token (good for a year).
- The refresh token is kept in the repo only encrypted (social/tiktok.enc), locked with the TIKTOK_CLIENT_SECRET
  GitHub secret, so nobody reading the public repo can use it. Each run refreshes it and saves the new one.
- Videos are sent as a file upload (TikTok can't fetch from GitHub's address).
- Until TikTok approves the app, TikTok only allows private posts. Then this skips the post (no private clutter)
  and reports "waiting for TikTok approval".
"""
import json, os, subprocess, urllib.parse, urllib.request

SANDBOX = os.getenv("TIKTOK_MODE") == "sandbox"   # TikTok's test mode, used for the review demo video
# Client keys are not secret: they show in the sign-in link.
CLIENT_KEY = "sbawqzh8xqp57d23m9" if SANDBOX else os.getenv("TIKTOK_CLIENT_KEY", "awb8f9yfzgck0rni")
REDIRECT = "https://heavymusix.com/tiktok-connect.html"
ENC = "social/tiktok-sandbox.enc" if SANDBOX else "social/tiktok.enc"
API = "https://open.tiktokapis.com/v2/"


def _secret():
    name = "TIKTOK_SANDBOX_SECRET" if SANDBOX else "TIKTOK_CLIENT_SECRET"
    s = (os.getenv(name) or "").strip().strip('"').strip("'")
    if not s:
        raise RuntimeError(name + " secret is missing")
    return s


def _crypt(data, decrypt=False):
    args = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-a", "-A", "-pass", "env:TT_PASS"]
    if decrypt:
        args.append("-d")
    env = dict(os.environ, TT_PASS=_secret())
    r = subprocess.run(args, input=data.encode(), capture_output=True, env=env, check=True)
    return r.stdout.decode()


def _token_call(fields):
    body = urllib.parse.urlencode(dict(fields, client_key=CLIENT_KEY, client_secret=_secret())).encode()
    req = urllib.request.Request(API + "oauth/token/", data=body,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.loads(r.read())
    if not out.get("access_token"):
        raise RuntimeError(f"TikTok sign-in refused: {out.get('error')} {out.get('error_description', '')}"[:300])
    return out


def save(tok):
    keep = {"refresh_token": tok["refresh_token"], "open_id": tok.get("open_id", "")}
    with open(ENC, "w") as f:
        f.write(_crypt(json.dumps(keep)) + "\n")


def connect(code):
    """One-time: trade the code from the connect page for tokens and save them (encrypted)."""
    tok = _token_call({"code": code.strip(), "grant_type": "authorization_code", "redirect_uri": REDIRECT})
    save(tok)
    return tok.get("scope", "")


def access_token():
    if not os.path.exists(ENC):
        raise RuntimeError("TikTok is not connected yet (no social/tiktok.enc)")
    saved = json.loads(_crypt(open(ENC).read().strip(), decrypt=True))
    tok = _token_call({"grant_type": "refresh_token", "refresh_token": saved["refresh_token"]})
    if tok.get("refresh_token") and tok["refresh_token"] != saved["refresh_token"]:
        save(tok)
    return tok["access_token"]


def _api(path, tok, data):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode(), headers={
        "Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.loads(r.read())
    except urllib.error.HTTPError as e:
        out = json.loads(e.read() or b"{}")
    err = out.get("error", {})
    if err.get("code") not in (None, "", "ok"):
        raise RuntimeError(f"{err.get('code')}: {err.get('message', '')}"[:300])
    return out.get("data", {})


class WaitingForApproval(Exception):
    pass


def post_video(path, caption, privacy="PUBLIC_TO_EVERYONE"):
    """Direct-post one video file. Returns TikTok's publish id. (Test mode: privacy="SELF_ONLY".)"""
    import video_check   # Dec 30, 2026 (Heavy): no video posts anywhere without passing the check
    _vbad = video_check.problems(path)
    if _vbad:
        raise RuntimeError("Video NOT posted, it failed its check: " + "; ".join(_vbad))
    tok = access_token()
    info = _api("post/publish/creator_info/query/", tok, {})
    levels = info.get("privacy_level_options", [])
    size = os.path.getsize(path)
    try:
        init = _api("post/publish/video/init/", tok, {
            "post_info": {"title": caption[:2200], "privacy_level": privacy,
                          "disable_duet": False, "disable_comment": False, "disable_stitch": False},
            "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}})
    except RuntimeError as e:
        if privacy == "PUBLIC_TO_EVERYONE" and ("unaudited" in str(e) or "private" in str(e).lower() or "PUBLIC_TO_EVERYONE" not in levels):
            raise WaitingForApproval(str(e))
        raise
    req = urllib.request.Request(init["upload_url"], data=open(path, "rb").read(), method="PUT", headers={
        "Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size - 1}/{size}"})
    urllib.request.urlopen(req, timeout=180).read()
    return init.get("publish_id", "ok")


def status(publish_id):
    """What TikTok did with a post: PROCESSING_UPLOAD, PUBLISH_COMPLETE or FAILED (with a reason)."""
    return _api("post/publish/status/fetch/", access_token(), {"publish_id": publish_id})


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "connect":
        print("Connected. Scopes:", connect(sys.argv[2]))
    else:
        print("usage: tiktok.py connect CODE")
