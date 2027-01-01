"""Looks at every new Instagram Reel the way a stranger's phone shows it (Heavy, Dec 30, 2026: "Yes. Has to be flawless. Be creative").
Why: the Blue Oyster Cult Reel passed every check on our side, but Instagram's phone preview zoomed into it and cut our logo and both
sides of the headline. A robot saying "posted" is never proof, so this opens the real public page signed out, on an iPhone-sized
browser, photographs the Reel the way Instagram shows it, and checks the picture:
  - words cut at the left or right edge, or at the top (bright pixels touching the edge of the picture) = FAIL
  - our horns-hand logo not found on it (shape matching at many sizes) = FAIL
  - the band or story name readable on it (text recognition, when tesseract is installed) = noted, as a second sign
  - no picture at all (a login wall, a page that would not load) = "unreadable", tried again on the next run
Runs in .github/workflows/ig-preview.yml after each Instagram slot. Results: social/ig_preview.json (newest first), pictures: shots/ig/
on the "reports" branch. scripts/health_check.py 9g2 flags any FAIL from the last 3 days.
Usage: python3 scripts/ig_preview_check.py [outdir]      python3 scripts/ig_preview_check.py --file picture.png   (checks one picture)"""
import datetime, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "social", "ig_preview.json")


def edges(img):
    """Share of 'bright' pixels touching the left, right and top edges. Instagram dims its preview, so bright is measured against
    the picture itself: halfway-plus between its typical shade and its brightest. A clean Reel has 0 at the sides."""
    import numpy as np
    a = np.asarray(img.convert("L")).astype(float)
    h, w = a.shape
    med, hi = float(np.median(a)), float(np.percentile(a, 99.5))
    if hi - med < 25:   # a blank or nearly flat picture: nothing to judge
        return None
    thr = med + 0.55 * (hi - med)
    sw, th = max(3, int(w * .025)), max(3, int(h * .015))
    return {"left": round(float((a[int(h * .1):int(h * .9), :sw] > thr).mean()), 4),
            "right": round(float((a[int(h * .1):int(h * .9), -sw:] > thr).mean()), 4),
            "top": round(float((a[:th, int(w * .15):int(w * .85)] > thr).mean()), 4)}


def logo_score(img):
    """How surely our horns-hand logo is on the picture (0-1), by matching the logo's shape at many sizes in the top half.
    Tested Dec 30, 2026: 0.93-0.96 on clean Reels and the cover card, about 0.5 on the Blue Oyster Cult preview that lost it."""
    try:
        import cv2, numpy as np
        from PIL import Image
    except ImportError:
        return None
    lg = np.asarray(Image.open(os.path.join(ROOT, "images", "doors", "logo.webp")).convert("RGBA"))
    t0 = np.where(lg[..., 3] > 0, cv2.cvtColor(np.ascontiguousarray(lg[..., :3]), cv2.COLOR_RGB2GRAY), 0).astype(np.uint8)
    a = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2GRAY)
    h, w = a.shape
    reg = cv2.normalize(a[:int(h * .55)], None, 0, 255, cv2.NORM_MINMAX)
    best = 0.0
    for fr in np.linspace(.2, .85, 27):
        tw = int(w * fr); th = int(t0.shape[0] * tw / t0.shape[1])
        if 0 < th < reg.shape[0] and tw < w:
            best = max(best, float(cv2.matchTemplate(reg, cv2.resize(t0, (tw, th), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED).max()))
    return round(best, 3)


def verdict(e, logo=None):
    if e is None:
        return "unreadable", "the picture was blank"
    bad = [f"words cut at the {k}" for k, lim in (("left", .01), ("right", .01), ("top", .03)) if e[k] > lim]
    if logo is not None and logo < .7:
        bad.append("our logo is not on it")
    return ("fail", "; ".join(bad)) if bad else ("ok", "")


def ocr(path, words):
    if not shutil.which("tesseract") or not words:
        return None
    try:
        txt = subprocess.run(["tesseract", path, "-", "--psm", "11"], capture_output=True, text=True, timeout=60).stdout.lower()
    except Exception:
        return None
    return [w for w in words if w.lower() in txt]


def todo():
    """Instagram Reels from the last 2 days that have no 'ok' yet."""
    log = json.load(open(LOG, encoding="utf-8")) if os.path.exists(LOG) else {}
    since = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()
    out = []
    for f in ("posted.json", "rock_social.json"):
        p = os.path.join(ROOT, "social", f)
        for k, v in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}).items():
            url = v.get("instagram", "")
            if k[:10] >= since and "/reel/" in url and log.get(k, {}).get("verdict") != "ok" and (log.get(k, {}).get("tries", 0) < 4 or log.get(k, {}).get("on_heavys_list")):
                # A fail handed to Heavy ("on_heavys_list") keeps being re-checked, so his re-cover turns it "ok" (auditor, Jan 1, 2027).
                name = re.sub(r"^ROCK:\s*", "", str(v.get("what", ""))).split(":")[0].strip()
                out.append((k, url, [x for x in re.findall(r"[A-Za-zÀ-ÿ]{4,}", name)][:3]))
    return log, out


def main():
    if "--file" in sys.argv:
        from PIL import Image
        im = Image.open(sys.argv[sys.argv.index("--file") + 1])
        e, lg = edges(im), logo_score(im)
        print(e, "logo", lg, *verdict(e, lg)); return
    outdir = next((a for a in sys.argv[1:] if not a.startswith("-")), "shots/ig")
    os.makedirs(outdir, exist_ok=True)
    log, items = todo()
    if not items:
        print("No new Instagram Reels to check."); return
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(**p.devices["iPhone 13"], locale="en-US")
        pg = ctx.new_page()
        for key, url, words in items:
            rec = log.get(key, {})
            rec.update({"url": url, "checked": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "tries": rec.get("tries", 0) + 1})
            shot = os.path.join(outdir, f"{key}.png")
            try:
                pg.goto(url, wait_until="domcontentloaded", timeout=45000)
                pg.wait_for_timeout(6000)
                # the Reel's own picture: the biggest image or video on the screen
                el = pg.evaluate_handle("""() => { let best = null, area = 0;
                    for (const n of document.querySelectorAll('img, video')) { const r = n.getBoundingClientRect();
                      const a = Math.max(0, r.width) * Math.max(0, r.height); if (r.width > 150 && a > area) { area = a; best = n; } }
                    return best; }""")
                # what a stranger SEES: the picture's box clipped by every parent that hides overflow and by the screen
                # (Dec 30, 2026: the picture itself was whole; Instagram's frame around it is what cut our words)
                box = pg.evaluate("""(n) => { if (!n) return null; let r = n.getBoundingClientRect();
                    let x0 = r.left, y0 = r.top, x1 = r.right, y1 = r.bottom;
                    for (let p = n.parentElement; p; p = p.parentElement) { const st = getComputedStyle(p);
                      if (st.overflow !== 'visible' || st.overflowX !== 'visible' || st.overflowY !== 'visible') {
                        const q = p.getBoundingClientRect(); x0 = Math.max(x0, q.left); y0 = Math.max(y0, q.top);
                        x1 = Math.min(x1, q.right); y1 = Math.min(y1, q.bottom); } }
                    x0 = Math.max(x0, 0); y0 = Math.max(y0, 0); x1 = Math.min(x1, innerWidth); y1 = Math.min(y1, innerHeight);
                    return (x1 - x0 > 100 && y1 - y0 > 100) ? {x: x0, y: y0, width: x1 - x0, height: y1 - y0} : null; }""", el)
                if box:
                    # 2% in from each side, past the rounded corners and the frame's own border: cut words run inward from the edge
                    ix, iy = box["width"] * .02, box["height"] * .02
                    pg.screenshot(path=shot, clip={"x": box["x"] + ix, "y": box["y"] + iy, "width": box["width"] - 2 * ix, "height": box["height"] - 2 * iy})
                    pg.screenshot(path=shot.replace(".png", "-page.png"))
                    im = Image.open(shot)
                    e, lg = edges(im), logo_score(im)
                    v, why = verdict(e, lg)
                    rec.update({"edges": e, "logo": lg, "verdict": v, "why": why, "shot": shot, "seen": ocr(shot, words)})
                else:
                    pg.screenshot(path=shot.replace(".png", "-page.png"))
                    rec.update({"verdict": "unreadable", "why": "no picture on the public page (login wall?)"})
            except Exception as ex:
                rec.update({"verdict": "unreadable", "why": str(ex)[:150]})
            log[key] = rec
            print(key, rec.get("verdict"), rec.get("why", ""), rec.get("edges", ""), "seen:", rec.get("seen"))
        b.close()
    log = dict(sorted(log.items(), reverse=True)[:60])
    json.dump(log, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
