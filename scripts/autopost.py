"""HeavyMusix auto-poster: posts to HeavyMusix's OWN accounts only (Threads, Instagram, Facebook Page).
Never posts in groups or other people's spaces. Runs on GitHub twice a day.

Morning slot (8:41 AM Arizona): today's lead story.   Evening slot (5:41 PM): today in metal history.
Text comes from social/queue.json (written by the daily social review) when it has an entry for today and the slot;
otherwise it is built from news.js / history.js. Each platform is skipped quietly until its secrets exist:
  THREADS_TOKEN (+ THREADS_USER_ID, optional) (Threads API)
  IG_USER_ID + META_PAGE_TOKEN             (Instagram professional account linked to the Facebook Page)
  META_PAGE_TOKEN (+ FB_PAGE_ID, optional)  (Facebook Page; a Page token posts as the Page)
Never posts the same thing twice: social/posted.json remembers what went out."""
import datetime, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

SITE = "https://heavymusix.com/"
AZ = datetime.timezone(datetime.timedelta(hours=-7))
now = datetime.datetime.now(AZ)
today = now.date().isoformat()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import social_plan
slot = sys.argv[1] if len(sys.argv) > 1 else social_plan.slot_now(now)
# GitHub's timers can start hours late: a timed start only posts inside its windows (morning 8 AM-1 PM, afternoon
# 1-5 PM, evening after 5 PM Arizona), so an evening start that arrives before dawn doesn't send the morning story early.
# Starts by hand always go ahead.
if os.getenv("GITHUB_EVENT_NAME") == "schedule" and not (now.hour >= 8):
    print(f"Late timer ({now:%H:%M} Arizona), outside the posting windows. Nothing to do."); sys.exit(0)


def js(file, var):
    code = f"eval(require('fs').readFileSync({json.dumps(file)},'utf8')+';process.stdout.write(JSON.stringify({var}))')"
    return json.loads(subprocess.check_output(["node", "-e", code], text=True))


def slug_of(n):
    return n["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", n["title"].lower()).strip("-")[:60]


def clip(s, n):
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return default


# ---------- what to post (owner, Dec 19, 2026: every post sells heavymusix.com; plan in scripts/social_plan.py)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import social_plan
# "rock" slot (Heavy, Dec 28, 2026: one HeavyMusix account for metal and rock, "One so everyone knows"): the day's rock video, marked ROCK,
# made by scripts/rock_short.py. It has its own list of what went out, so it never touches the metal plan.
ROCK = slot == "rock"
POSTED = "social/rock_social.json" if ROCK else "social/posted.json"
if ROCK:
    item = load("social/rock_today.json", {})
    if item.get("date") != today:
        print("No rock video for today yet."); sys.exit(0)
else:
    item = social_plan.plan(now.date(), slot)
# The daily social review may hand-write a slot in social/queue.json ({"date","slot", and any of kicker, big, body,
# hook, text, ask, page, more, tags}): a better hook, a band-focused post, or a repost of a past winner. Its fields
# replace the planned ones; anything left out keeps the plan's version (owner, Dec 19, 2026: "adjust posts").
for q in load("social/queue.json", []):
    if q.get("date") == today and q.get("slot") == slot:
        item.update({k: v for k, v in q.items() if k in ("kicker", "big", "body", "hook", "text", "ask", "page", "more", "tags", "video", "music_credit", "credit_on_screen", "collabs", "slides", "third_short") and v})
        # Dec 28, 2026: "third_short" was dropped here, so a queued 1:41/3:41 PM story marked for a Short (Slayer Dec 30,
        # DIO Dec 29) went out as a picture with no video, and yt_short.py then found no video to upload.
        print("Using the hand-written post from social/queue.json")
        break
item["link"] = social_plan.link(item, "facebook")

# "METAL TRUTH #N" on every true-story video (Dec 30, 2026; Heavy: "It's your job to learn and adjust and find out what works"):
# research on Shorts says a named, numbered series brings viewers back and converts more of them to subscribers. Only stories
# (news, history, hand-written band stories) get a number; ads, questions, tips and site promos do not. A redone post keeps
# its number. Check Jan 13: subscribers per 1,000 views vs 0.8 before (growth_log.json). Undo: make truth_label return "".
TRUTH = "social/metal_truth.json"
NOT_STORY = {"MetalHeads, tell us", "Bands ask", "Tip for bands", "Got a band?", "One free email", "Never miss a show",
             "Request Friday", "Tired of searching?"}


def truth_label(key, item):
    try:
        k = str(item.get("kicker", ""))
        if ("press play" in str(item.get("big", "")).lower() or k in NOT_STORY or social_plan._is_promo(item)
                or k.startswith(("From the HeavyMusix family", "From HeavyMusix", "You said it", "You asked"))):
            return ""
        t = load(TRUTH, {"next": 1, "posts": {}})
        if key not in t["posts"]:
            t["posts"][key] = t["next"]; t["next"] += 1
            json.dump(t, open(TRUTH, "w", encoding="utf-8"), indent=1)
        return f"Metal truth #{t['posts'][key]}"
    except Exception as e:
        print("No series label:", str(e)[:120])
        return ""

key = f"{today}-{slot}"
posted = load(POSTED, {})
done = posted.get(key, {})
# Afternoon slot (owner, Dec 20, 2026: "post as much as possible" without looking spammy): a third post only where
# more posts a day help (Threads, Facebook, Bluesky, Discord). Instagram stays at 2 a day and TikTok is posted by hand.
EXTRA = slot in social_plan.EXTRA_SLOTS   # the three added Dec 26, 2026: picture posts, no video
NO_VIDEO = EXTRA and not item.get("third_short")   # Dec 26, 2026: the 3:41 PM "press play" post is a video on famous-band days
SKIP = {"instagram", "tiktok"} if slot == "afternoon" or EXTRA else set()
# Dec 28, 2026 (Heavy: "Do what's best"): Facebook (1 follower) and Threads (about 10 views a post) get only the two
# video slots, morning and evening; the other four slots went where nobody looked. Effort goes to YouTube Shorts
# (about 700 views a post). Bluesky and Discord keep every slot (no cost). Undo: delete these two lines. Check Jan 17.
if slot not in ("morning", "evening", "special", "rock"):
    SKIP |= {"facebook", "threads"}


def call(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:   # keep the platform's own reason (never includes the token)
        try:
            msg = json.loads(e.read()).get("error", {})
            why = f"{msg.get('type', '')} {msg.get('code', '')}/{msg.get('error_subcode', '')}: {msg.get('message', '')}"
        except Exception:
            why = ""
        raise RuntimeError(f"HTTP {e.code} {why}".strip()) from None


def permalink(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read()).get("permalink", "")
    except Exception:
        return ""


def image_ok(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


# ---------- the picture: a tall HeavyMusix card with the horns-hand logo, pushed to the repo so Instagram and
# Threads can fetch it from a public address (owner, Dec 19, 2026: "add the logo with the hand").
img = vid = cover_url = None
try:
    import ig_card
    # CARD_SUFFIX: a redone post gets a new file name, because the old video's address stays cached for minutes (Dec 29, 2026)
    card_path = f"social/cards/{key}{os.getenv('CARD_SUFFIX', '')}.jpg"
    reel_path = f"social/cards/{key}{os.getenv('CARD_SUFFIX', '')}.mp4"
    cover_path = f"social/cards/{key}{os.getenv('CARD_SUFFIX', '')}-cover.jpg"
    # A finished promo video named in the queue (owner, Dec 19, 2026: "I am ok with you creating videos like V9 and
    # posting") is posted instead of the daily reel; its music credit comes from the queue entry.
    if item.get("video") and os.path.exists(item["video"]) and not os.path.exists(reel_path):
        import shutil
        shutil.copyfile(item["video"], reel_path)
        json.dump({"credit": item.get("music_credit", ""), "credit_on_screen": bool(item.get("credit_on_screen"))}, open(reel_path + ".json", "w"))
    if not os.path.exists(card_path) or not (NO_VIDEO or os.path.exists(reel_path)):
        ig_card.make(card_path, item["kicker"], item["big"], item["body"])
        if item.get("slides"):
            try:
                ig_card.slides(f"social/cards/{key}", item["slides"])
            except Exception as e:
                print("Slides not made:", str(e)[:200])
        # The daily video (owner, Dec 19, 2026: "3 and 1 only, choose the heaviest parts"): approved tracks with
        # "video": true in social/free_music.json, rotating through their heaviest parts.
        try:
            import make_reel
            tracks = [t for t in load("social/free_music.json", {}).get("tracks", []) if t.get("video") and t.get("file") and os.path.exists(t["file"])]
            parts = [(t, st) for t in tracks for st in t.get("clip_starts", [0])]
            if parts and not item.get("video") and not NO_VIDEO:   # a queued promo video already sits at reel_path
                t, st = parts[(now.toordinal() * 2 + (slot == "evening")) % len(parts)]
                label = truth_label(key, item)
                # Crowd photo behind the words (Heavy, Dec 31, 2026: "I like 3. Real simple"): free stock crowds, stages and
                # gear with no band in them, images/bg/ (licenses in images/bg/LICENSES.json). A test: odd-numbered story
                # Shorts get a photo, even ones stay plain; compare views and subscribers on Jan 14 (social/growth_log.json).
                bgs = sorted(f for f in os.listdir("images/bg") if f.endswith(".jpg")) if os.path.isdir("images/bg") else []
                num = int(re.search(r"#(\d+)", label).group(1)) if re.search(r"#(\d+)", label or "") else 0
                bg = os.path.join("images/bg", bgs[(num // 2) % len(bgs)]) if bgs and num % 2 == 1 else ""
                os.environ["HMX_BG_PHOTO"] = bg
                try:
                    make_reel.make(reel_path, item["kicker"], item["big"], item["body"], t["file"], st, t["credit"], label)
                finally:
                    os.environ.pop("HMX_BG_PHOTO", None)
                item["music_credit"] = t["credit"]
                json.dump({"credit": t["credit"], "credit_on_screen": True, "bg_photo": os.path.basename(bg)}, open(reel_path + ".json", "w"))
        except (Exception, SystemExit) as e:   # a refused clip (too long for the safe area) posts the picture card instead
            print("Video not made:", str(e)[:200])
        for old_card in os.listdir("social/cards"):   # keep two weeks of pictures, one week of videos
            days = 7 if old_card.endswith((".mp4", ".json")) else 14
            if old_card[:10] < (now.date() - datetime.timedelta(days=days)).isoformat():
                os.remove(os.path.join("social/cards", old_card))
        # Reel cover (posts auditor, Dec 31, 2026): the 4:5 story card used as cover failed the signed-out phone check on the
        # Blue Medusa Reel (words cut left, right and top, logo gone): Instagram zooms a cover into the middle of a 9:16 frame.
        # The cover is now the Reel's own hook frame at 0.6 s, which keeps every word and the logo inside x 285-795, y 460-1365
        # (video_check.py HOOK_ZONES). Undo: delete this block and the cover_path lines below.
        if os.path.exists(reel_path) and not os.path.exists(cover_path):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.6", "-i", reel_path, "-frames:v", "1", "-q:v", "2", cover_path], check=False)
        subprocess.run(["git", "config", "user.name", "HeavyMusix Social Bot"], check=False)
        subprocess.run(["git", "config", "user.email", "social-bot@users.noreply.github.com"], check=False)
        subprocess.run(["git", "add", "-A", "social/cards"], check=True)
        if os.path.exists(TRUTH):
            subprocess.run(["git", "add", TRUTH], check=False)
        subprocess.run(["git", "commit", "-qm", f"Social card and video {key}"], check=False)
        for _ in range(4):
            if subprocess.run(["git", "push", "-q"]).returncode == 0:
                break
            subprocess.run(["git", "pull", "-q", "--rebase", "--autostash"], check=False)
    if os.path.exists(reel_path + ".json") and "music_credit" not in item:
        item["music_credit"] = load(reel_path + ".json", {}).get("credit", "")
    url = f"https://raw.githubusercontent.com/heavymusixx-cmyk/heavymusix-site/main/{card_path}"
    for _ in range(12):   # the public copy can take a few seconds to appear
        if image_ok(url):
            img = url
            break
        time.sleep(5)
    cover_url = None
    if os.path.exists(cover_path):
        _cu = f"https://raw.githubusercontent.com/heavymusixx-cmyk/heavymusix-site/main/{cover_path}"
        for _ in range(6):
            if image_ok(_cu):
                cover_url = _cu
                break
            time.sleep(5)
    # Dec 30, 2026 (Heavy: "Make that a requirement before postings on any platform"): every video is checked again right before
    # it goes anywhere, queued promo videos included. A clip that fails is not posted; the slot falls back to the picture card.
    if os.path.exists(reel_path):
        import video_check
        _vbad = video_check.problems(reel_path)
        if _vbad:
            print("Video NOT posted, it failed the check:", "; ".join(_vbad))
            os.rename(reel_path, reel_path + ".failed")
    if os.path.exists(reel_path):
        vurl = f"https://raw.githubusercontent.com/heavymusixx-cmyk/heavymusix-site/main/{reel_path}"
        for _ in range(12):
            if image_ok(vurl):
                vid = vurl
                break
            time.sleep(5)
except Exception as e:
    print("Card not made:", str(e)[:200])


def wait_ready(url, field, done=("FINISHED",), bad=("ERROR", "EXPIRED")):
    """Videos need processing before they can be published; wait up to about 5 minutes."""
    for _ in range(30):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                st = json.loads(r.read()).get(field)
        except Exception:
            st = None
        if st in done:
            return True
        if st in bad:
            return False
        time.sleep(10)
    return False

def ig_location(tok):
    """Phoenix, Arizona as the Reel's location, so Instagram shows it to people nearby (owner, Dec 19, 2026).
    Looked up once through Meta's place search and saved in social/ig_location.json; never guessed. If Meta won't
    answer, it tries again a week later and the Reel simply goes out without a location."""
    saved = load("social/ig_location.json", {})
    if saved.get("id"):
        return saved["id"]
    if saved.get("tried", "") > (now.date() - datetime.timedelta(days=7)).isoformat():
        return None
    found = {"tried": today}
    try:
        q = urllib.parse.urlencode({"type": "place", "q": "Phoenix, Arizona", "fields": "id,name,location", "access_token": tok})
        with urllib.request.urlopen(f"https://graph.facebook.com/v21.0/search?{q}", timeout=30) as r:
            for pl in json.loads(r.read()).get("data", []):
                l = pl.get("location", {})
                if pl.get("name", "").lower().startswith("phoenix") and l.get("state") in ("AZ", "Arizona") and not l.get("street"):
                    found = {"id": pl["id"], "name": pl["name"], "found": today}
                    break
    except Exception as e:
        found["error"] = str(e)[:150]
    json.dump(found, open("social/ig_location.json", "w"), indent=1)
    return found.get("id")


results = {}

# ---------- Threads (500 characters max)
if os.getenv("THREADS_TOKEN") and "threads" not in done and "threads" not in SKIP:
    tl = social_plan.link(item, "threads")
    head = item["hook"] + "\n\n"
    tail = "\n\n" + item["more"] + "\n👉 " + tl + (("\n\n" + item["music_credit"]) if vid and item.get("music_credit") else "")
    text = head + clip(item["text"], 500 - len(head) - len(tail)) + tail
    tok = os.environ["THREADS_TOKEN"].strip().strip('"')
    try:
        uid = (os.getenv("THREADS_USER_ID") or "").strip()
        if not uid:   # only the token was added: look up the account id from it
            try:
                with urllib.request.urlopen(f"https://graph.threads.net/v1.0/me?fields=id,username&access_token={urllib.parse.quote(tok)}", timeout=30) as r:
                    uid = json.loads(r.read())["id"]
            except urllib.error.HTTPError as e:   # say why Threads refused the key (never prints the key)
                try:
                    m = json.loads(e.read()).get("error", {})
                except Exception:
                    m = {}
                raise RuntimeError(f"Threads refused the key (HTTP {e.code} {m.get('code', '')}: {m.get('message', '')})") from None
        base = f"https://graph.threads.net/v1.0/{uid}"
        # Dec 30, 2026 (growth task): a topic tag puts the post in Threads' topic feed for people who follow that topic.
        # Our Threads posts had none (no hashtags in the text) and get about 10 views. If Threads refuses the tag, post
        # without it. Undo: set TOPIC = {}. Check Jan 13: Threads views per post vs about 10 before.
        TOPIC = {"topic_tag": "Hard Rock" if ROCK else "Heavy Metal"}

        def container(fields):
            try:
                return call(f"{base}/threads", {**fields, **TOPIC})
            except Exception as te:
                results["threads_topic_note"] = str(te)[:200]
                return call(f"{base}/threads", fields)
        if vid:
            c = container({"media_type": "VIDEO", "text": text, "video_url": vid, "access_token": tok})
            wait_ready(f"https://graph.threads.net/v1.0/{c['id']}?fields=status&access_token={urllib.parse.quote(tok)}", "status")
        else:
            c = container({"media_type": "IMAGE" if img else "TEXT", "text": text, **({"image_url": img} if img else {}), "access_token": tok})
            time.sleep(30)
        p = call(f"{base}/threads_publish", {"creation_id": c["id"], "access_token": tok})
        results["threads"] = permalink(f"https://graph.threads.net/v1.0/{p['id']}?fields=permalink&access_token={tok}") or p.get("id", "ok")
    except Exception as e:
        results["threads_error"] = str(e)[:300]

# ---------- Instagram (needs a picture)
if os.getenv("META_PAGE_TOKEN") and os.getenv("IG_USER_ID") and (img or vid) and "instagram" not in done and "instagram" not in SKIP:
    cap = social_plan.caption(item, "instagram") + (("\n\n" + item["music_credit"]) if vid and item.get("music_credit") else "")
    base = f"https://graph.facebook.com/v21.0/{os.environ['IG_USER_ID']}"
    tok = os.environ["META_PAGE_TOKEN"]
    try:
        c = None
        # Slides (Dec 26, 2026): a queue entry with "slides" goes up as a swipe-through post on Instagram; every other platform
        # still gets the video. If any slide fails, the normal Reel goes up instead, so the post is never lost.
        n = len(item.get("slides") or [])
        if n > 1:
            try:
                kids = []
                for i in range(1, n + 1):
                    u = f"https://raw.githubusercontent.com/heavymusixx-cmyk/heavymusix-site/main/social/cards/{key}-s{i}.jpg"
                    for _ in range(6):
                        if image_ok(u):
                            break
                        time.sleep(5)
                    kids.append(call(f"{base}/media", {"image_url": u, "is_carousel_item": "true", "access_token": tok})["id"])
                who = social_plan.collab_handles(item)
                c = call(f"{base}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": clip(social_plan.caption(item, "instagram"), 2100),
                                           **({"collaborators": json.dumps(who)} if who else {}), "access_token": tok})
                wait_ready(f"https://graph.facebook.com/v21.0/{c['id']}?fields=status_code&access_token={tok}", "status_code")
                results["instagram_slides"] = n
                if who:
                    results["instagram_collab"] = ", ".join(who)
            except Exception as e:
                c = None
                results["instagram_slides_note"] = "posted as a Reel instead: " + str(e)[:200]
        if c:
            pass
        elif vid:
            loc = ig_location(tok)
            reel = {"media_type": "REELS", "video_url": vid, "share_to_feed": "true", "caption": clip(cap, 2100), "access_token": tok}
            # Collab invite (owner, Dec 20, 2026: "all bands on our radio"): the Reel is offered to the band
            # it's about, so it can show on their profile too. One band per post; only checked handles.
            # Dec 26, 2026: several bands can be invited on one Reel ("collabs" in social/queue.json).
            collab = social_plan.collab_handles(item)
            # Cover picture (Heavy, Dec 30, 2026: "Other posts I see it work fine"): accounts whose Reels look right in the grid and
            # the phone preview pick a cover; ours used the first frame, which Instagram crops. The 4:5 story card is our cover.
            # If Instagram refuses it, the Reel goes out without one rather than not at all.
            cover = {"cover_url": cover_url} if cover_url else {}   # never the 4:5 card: Instagram crops it (Dec 31, 2026)
            tries = [({"location_id": loc, **cover} if loc else dict(cover), collab)] + [(dict(cover), [h]) for h in collab[:5] if len(collab) > 1] + [(dict(cover), [])] + ([({}, [])] if cover else [])
            for place, who in tries:   # a location, cover or account Instagram won't take never stops the post
                try:
                    c = call(f"{base}/media", {**reel, **place, **({"collaborators": json.dumps(who)} if who else {})})
                    if who:
                        results["instagram_collab"] = ", ".join(who)
                    if place.get("cover_url"):
                        results["instagram_cover"] = True
                    break
                except Exception:
                    if not who and not place:
                        raise
            wait_ready(f"https://graph.facebook.com/v21.0/{c['id']}?fields=status_code&access_token={tok}", "status_code")
        else:
            c = call(f"{base}/media", {"image_url": img, "caption": clip(cap, 2100), "access_token": tok})
            time.sleep(30)
        p = call(f"{base}/media_publish", {"creation_id": c["id"], "access_token": tok})
        results["instagram"] = permalink(f"https://graph.facebook.com/v21.0/{p['id']}?fields=permalink&access_token={tok}") or p.get("id", "ok")
    except Exception as e:
        results["instagram_error"] = str(e)[:300]

# ---------- Instagram Story (Dec 26, 2026; Heavy: "These are good for stories too right?"): every daily video also goes up
# as a Story, up to 3 a day, for people who already follow us. Only videos that show the music credit on screen (a Story has
# no caption). Tried once; a refusal is written down but never stops or fails the post.
if (os.getenv("META_PAGE_TOKEN") and os.getenv("IG_USER_ID") and vid and not any(k.startswith("instagram_story") for k in done)
        and load(f"social/cards/{key}.mp4.json", {}).get("credit_on_screen")):
    try:
        base, tok = f"https://graph.facebook.com/v21.0/{os.environ['IG_USER_ID']}", os.environ["META_PAGE_TOKEN"]
        c = call(f"{base}/media", {"media_type": "STORIES", "video_url": vid, "access_token": tok})
        if not wait_ready(f"https://graph.facebook.com/v21.0/{c['id']}?fields=status_code&access_token={tok}", "status_code"):
            raise RuntimeError("Instagram did not finish processing the video")
        results["instagram_story"] = call(f"{base}/media_publish", {"creation_id": c["id"], "access_token": tok}).get("id", "ok")
    except Exception as e:
        results["instagram_story_note"] = "not posted: " + str(e)[:200]

# ---------- Facebook Page
if os.getenv("META_PAGE_TOKEN") and "facebook" not in done and "facebook" not in SKIP:
    try:   # a Page token speaks for the Page itself, so "me" works when FB_PAGE_ID isn't set
        page = (os.getenv("FB_PAGE_ID") or "").strip() or "me"
        ftok = os.environ["META_PAGE_TOKEN"]
        fcap = social_plan.caption(item, "facebook_reel") + (("\n\n" + item["music_credit"]) if vid and item.get("music_credit") else "")
        reel_id = None
        # Facebook barely shows link posts (every link post had 0 views, Dec 19, 2026), so the day's video goes up
        # as a native Facebook Reel, which Facebook shows to people who don't follow the Page yet. The link stays
        # in the description. If the Reel upload fails, it falls back to the old link post.
        if vid:
            try:
                if page == "me":
                    with urllib.request.urlopen(f"https://graph.facebook.com/v21.0/me?fields=id&access_token={urllib.parse.quote(ftok)}", timeout=30) as r:
                        page = json.loads(r.read())["id"]
                s = call(f"https://graph.facebook.com/v21.0/{page}/video_reels", {"upload_phase": "start", "access_token": ftok})
                up = urllib.request.Request(f"https://rupload.facebook.com/video-upload/v21.0/{s['video_id']}", method="POST",
                                            headers={"Authorization": f"OAuth {ftok}", "file_url": vid})
                with urllib.request.urlopen(up, timeout=120) as r:
                    json.loads(r.read() or b"{}")
                f = call(f"https://graph.facebook.com/v21.0/{page}/video_reels",
                         {"upload_phase": "finish", "video_id": s["video_id"], "video_state": "PUBLISHED",
                          "description": clip(fcap, 2000), "access_token": ftok})
                if f.get("success") is not False:
                    reel_id = s["video_id"]
            except Exception as e:
                results["facebook_reel_error"] = str(e)[:200]
        if reel_id:
            results["facebook"] = f"https://www.facebook.com/reel/{reel_id}"
            # Dec 21, 2026: links in a Reel's description can't be tapped, and Facebook favors link-free posts, so the
            # Page adds the site link as the first comment, where it can be tapped. A failure never stops the post.
            try:
                time.sleep(20)
                call(f"https://graph.facebook.com/v21.0/{reel_id}/comments",
                     {"message": "👉 Tap here for more, plus all your " + ("rock" if ROCK else "metal") + " in one place (music, news, shows): " + item["link"], "access_token": ftok})
                results["facebook_link_comment"] = True
            except Exception as e:
                results["facebook_link_comment_error"] = str(e)[:200]
        else:
            # Dec 27, 2026 (growth check): every post without a video went up as a link post and got 0 views (5 of 5
            # since the Page went live on Dec 26, while Reels got 8-128). Post the day's card as a photo instead (the
            # link stays in the text, where it can be tapped); the link post is only the fallback now.
            p = {}
            if img:
                try:
                    p = call(f"https://graph.facebook.com/v21.0/{page}/photos",
                             {"url": img, "caption": social_plan.caption(item, "facebook"), "published": "true", "access_token": ftok})
                    pid = p.get("post_id") or p.get("id")
                    results["facebook"] = f"https://www.facebook.com/{pid}" if pid else "ok"
                    results["facebook_kind"] = "photo"
                except Exception as e:
                    results["facebook_photo_error"] = str(e)[:200]
                    p = {}
            if not p:
                p = call(f"https://graph.facebook.com/v21.0/{page}/feed",
                         {"message": social_plan.caption(item, "facebook"), "link": item["link"], "access_token": ftok})
                results["facebook"] = f"https://www.facebook.com/{p['id']}" if p.get("id") else "ok"
    except Exception as e:
        results["facebook_error"] = str(e)[:300]

def call_json(url, data, headers=None, raw=None, ctype="application/json"):
    body = raw if raw is not None else json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": ctype, "User-Agent": "HeavyMusix-autopost", **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        txt = r.read()
        return json.loads(txt) if txt else {}


title = f"{item['kicker']}: {item['big']}"
blurb = item["body"]

# ---------- Bluesky (300 characters max; link card with the share picture)
if os.getenv("BLUESKY_HANDLE") and os.getenv("BLUESKY_APP_PASSWORD") and "bluesky" not in done:
    try:
        api = "https://bsky.social/xrpc/"
        ses = call_json(api + "com.atproto.server.createSession",
                        {"identifier": os.environ["BLUESKY_HANDLE"].strip().lstrip("@"),
                         "password": os.environ["BLUESKY_APP_PASSWORD"].strip()})
        auth = {"Authorization": "Bearer " + ses["accessJwt"]}
        # Dec 26, 2026: Bluesky's metal feeds only pick up certain words. "Metalsky" (the biggest) takes #metalsky,
        # "Metal Community" takes #HeavyMetal, and two others take the horns emoji already in the line below.
        tags = "#rock #hardrock #HeavyMusix" if ROCK else "#metalsky #HeavyMetal #HeavyMusix"
        tail = "\n\n🤘 heavymusix.com" + ("/rock " if ROCK else " ") + tags
        text = clip(item["hook"] + "\n\n" + item["text"], 300 - len(tail)) + tail
        card = {"uri": social_plan.link(item, "bluesky"), "title": clip(title, 300), "description": clip(blurb + " All your " + ("rock" if ROCK else "metal") + " in one place: music, news and shows.", 300)}
        if img:
            try:
                with urllib.request.urlopen(img, timeout=30) as r:
                    data = r.read()
                if len(data) < 950000:
                    card["thumb"] = call_json(api + "com.atproto.repo.uploadBlob", None, auth, raw=data, ctype="image/jpeg")["blob"]
            except Exception:
                pass
        facets, b = [], text.encode("utf-8")
        for t in tags.split():   # make the hashtags real tags
            i = b.find(t.encode("utf-8"))
            if i >= 0:
                facets.append({"index": {"byteStart": i, "byteEnd": i + len(t.encode("utf-8"))},
                               "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": t[1:]}]})
        rec = {"$type": "app.bsky.feed.post", "text": text, "createdAt": now.astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
               "embed": {"$type": "app.bsky.embed.external", "external": card}, "langs": ["en"]}
        if facets:
            rec["facets"] = facets
        r = call_json(api + "com.atproto.repo.createRecord", {"repo": ses["did"], "collection": "app.bsky.feed.post", "record": rec}, auth)
        results["bluesky"] = f"https://bsky.app/profile/{ses.get('handle', os.environ['BLUESKY_HANDLE'])}/post/{r['uri'].rsplit('/', 1)[-1]}"
    except Exception as e:
        results["bluesky_error"] = str(e)[:300]
        if "401" in str(e):
            results["bluesky_error"] += (" (Bluesky refused the login: check the BLUESKY_HANDLE secret is the full handle,"
                                         " e.g. name.bsky.social, and make a new app password for BLUESKY_APP_PASSWORD)")

# ---------- TikTok (owner, Dec 19, 2026): the same video, uploaded as a file. Needs the one-time
# connect (social/tiktok.enc) and TIKTOK_CLIENT_SECRET. Until TikTok approves the app it only allows private
# posts, so the post is skipped and reported as waiting, not as an error.
if os.getenv("TIKTOK_CLIENT_SECRET") and os.path.exists("social/tiktok.enc") and "tiktok" not in done and "tiktok" not in SKIP and vid:
    try:
        import tiktok
        cap = social_plan.caption(item, "tiktok")
        if item.get("music_credit"):
            cap += "\n" + item["music_credit"]
        results["tiktok"] = "publish id " + tiktok.post_video(f"social/cards/{key}.mp4", cap)
        subprocess.run(["git", "add", "social/tiktok.enc"], check=False)
    except Exception as e:
        if type(e).__name__ == "WaitingForApproval":
            print("TikTok: waiting for TikTok to approve the app (public posts only after approval).")
        else:
            results["tiktok_error"] = str(e)[:300]

# ---------- Discord (HeavyMusix's own server, through a channel webhook)
if os.getenv("DISCORD_WEBHOOK_URL") and "discord" not in done:
    try:
        emb = {"title": clip(title, 250), "url": social_plan.link(item, "discord"), "description": clip(blurb, 1000), "color": 0xA3121B,
               "footer": {"text": "HeavyMusix Rock: Where the Rockers live" if ROCK else "HeavyMusix: Where every Band and MetalHead belongs"}}
        if img:
            emb["image"] = {"url": img}
        m = call_json(os.environ["DISCORD_WEBHOOK_URL"] + "?wait=true",
                      {"username": "HeavyMusix", "content": "", "embeds": [emb], "allowed_mentions": {"parse": []}})
        gid = os.getenv("DISCORD_SERVER_ID", "")
        results["discord"] = f"https://discord.com/channels/{gid}/{m['channel_id']}/{m['id']}" if gid else f"message {m.get('id', 'ok')}"
    except Exception as e:
        results["discord_error"] = str(e)[:300]

if not results:
    print("No accounts connected yet (or already posted). Nothing to do."); sys.exit(0)
done.update({k: v for k, v in results.items() if not k.endswith("_error")})
done["what"] = title[:120]
done["site_link"] = item["link"]
posted[key] = done
cutoff = (now.date() - datetime.timedelta(days=60)).isoformat()
posted = {k: v for k, v in posted.items() if k[:10] >= cutoff}
os.makedirs("social", exist_ok=True)
json.dump(posted, open(POSTED, "w"), indent=1)
print(json.dumps(results, indent=1))
sys.exit(1 if any(k.endswith("_error") for k in results) else 0)
