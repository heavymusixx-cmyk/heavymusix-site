"""Longer YouTube videos that tell one band's story (Dec 26, 2026; Heavy sent a creator's post about long videos).
Why: Shorts get views but almost no subscribers (10 from 8,191 views). A story over 3 minutes can earn subscribers, its
description links can be tapped, and Shorts can point to it. No voice, no photos: our own drawings and on-screen words,
filmed frame by frame from scripts/stories/<name>.html, with our two licensed tracks.

Usage: python3 scripts/yt_story.py NAME [--upload | --thumb] [--out FILE]   (--thumb: only set the cover picture of a posted story)
        (needs playwright + ffmpeg; --upload needs YT_TOKEN)
Facts and sources live in scripts/stories/<name>.json. A story already in social/posted.json is never uploaded twice.
"""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24


def page_for(p, name, query=""):
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto("file://" + os.path.join(ROOT, "scripts", "stories", name + ".html") + query)
    pg.evaluate("document.fonts.ready.then(()=>Promise.all([document.fonts.load('20px MM'),document.fonts.load('20px PB')]))")
    return b, pg


def film(job):
    name, first, last, out = job
    from playwright.sync_api import sync_playwright
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg = page_for(p, name)
        for f in range(first, last):
            pg.evaluate("t=>seek(t)", f / FPS)
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    return out


def cover(name, path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, pg = page_for(p, name, "?thumb")
        pg.screenshot(path=path, type="jpeg", quality=92)
        b.close()


def youtube():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build as gbuild
    creds = Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN"]), ["https://www.googleapis.com/auth/youtube"])
    if not creds.valid:
        creds.refresh(Request())
    return gbuild("youtube", "v3", credentials=creds, cache_discovery=False)


def set_cover(yt, key, path, pic):
    from googleapiclient.http import MediaFileUpload
    posted = json.load(open(path, encoding="utf-8"))
    vid = posted[key]["youtube"].split("v=")[1]
    yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(pic, mimetype="image/jpeg")).execute()
    posted[key]["cover"] = True
    json.dump(posted, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("Cover picture set")


def build(name, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, pg = page_for(p, name)
        total, info = pg.evaluate("TOTAL"), pg.evaluate("S.map((s,i)=>[AT[i],s[1],s[3].map(x=>Array.isArray(x)?x[1]:x)])")
        b.close()
    cover(name, out + ".jpg")
    n = int(total * FPS)
    k = max(2, os.cpu_count() or 2)
    cuts = [n * i // k for i in range(k + 1)]
    with ProcessPoolExecutor(k) as ex:
        parts = list(ex.map(film, [(name, cuts[i], cuts[i + 1], f"{out}.part{i}.mp4") for i in range(k)]))
    open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    m = [os.path.join(ROOT, "assets", "music", x) for x in ("dark-wrath.mp3", "insatiable-human.mp3")]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", m[0], "-i", m[1],
                    "-filter_complex", f"[1:a][2:a]acrossfade=d=3,loudnorm=I=-16:TP=-1.5,atrim=0:{total},afade=t=out:st={total - 4}:d=4[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    for x in parts + [out + ".txt"]:
        os.remove(x)
    return total, info


def describe(meta, info):
    site = f"https://heavymusix.com/{meta['page']}?utm_source=youtube&utm_medium=video&utm_campaign=story"
    lines = [f"🤘 Hear {meta['band']} and the rest of your metal free, 24/7, no sign-up: {site}",
             "📬 The week in metal, one free email: https://heavymusix.com/newsletter.html?utm_source=youtube&utm_medium=video&utm_campaign=story",
             "", meta["intro"], "", "0:00 The short version"]
    for at, ch, tx in info:
        if len(ch) == 1:
            lines.append(f"{int(at) // 60}:{int(at) % 60:02d} {tx[1]}")
    lines += ["", "Sources: " + ", ".join(meta["source_names"]) + ".", "Written and drawn by HeavyMusix. No band music, photos or artwork used.",
              *meta["credits"], "", meta["tags_line"]]
    return "\n".join(lines)


def main():
    name = next(a for a in sys.argv[1:] if not a.startswith("--"))
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join("/tmp", f"story-{name}.mp4")
    meta = json.load(open(os.path.join(ROOT, "scripts", "stories", name + ".json"), encoding="utf-8"))
    path, key = os.path.join(ROOT, "social", "posted.json"), f"story-{name}"
    if "--thumb" in sys.argv:
        e = json.load(open(path, encoding="utf-8")).get(key, {})
        if not e.get("youtube") or e.get("cover"):
            print("Nothing to do"); return
        cover(name, out + ".jpg")
        set_cover(youtube(), key, path, out + ".jpg"); return
    if "--upload" in sys.argv and json.load(open(path, encoding="utf-8")).get(key, {}).get("youtube"):
        print("Already on YouTube:", key); return
    total, info = build(name, out)
    desc = describe(meta, info)
    print(f"Built {out} ({total:.0f} s)\n{meta['title']}\n\n{desc}")
    if "--upload" not in sys.argv:
        return
    from googleapiclient.http import MediaFileUpload
    yt = youtube()
    body = {"snippet": {"title": meta["title"], "description": desc[:4900], "categoryId": "10", "tags": meta["tags"], "defaultLanguage": "en"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    r = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(out, mimetype="video/mp4", resumable=True)).execute()
    entry = {"what": meta["title"], "youtube": f"https://youtube.com/watch?v={r['id']}"}
    if r["status"].get("privacyStatus") != "public":
        entry["youtube_note"] = "YouTube set it to " + r["status"]["privacyStatus"]
    posted = json.load(open(path, encoding="utf-8"))   # saved before the thumbnail, so a thumbnail error can't cause a second upload
    posted[key] = entry
    json.dump(posted, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("Uploaded:", entry)
    try:
        set_cover(yt, key, path, out + ".jpg")
    except Exception as e:
        print("::warning::Cover picture not set (run again with --thumb after 1 AM Arizona, when YouTube's daily limit resets):", str(e)[:300])


if __name__ == "__main__":
    main()
