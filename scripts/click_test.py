"""Click test: opens heavymusix.com in a real browser like a fan would, phone and computer sizes,
with the radio off and with the radio playing (pages then load in place so the music keeps going).

It taps every hamburger menu link, every shortcut address (radio/, az/, join/ ...) and works the
Fair Deal calculator. Added Dec 9, 2026 after the owner found the calculator broken from the menu
while music played; the link and data checks in health_check.py could not see that kind of problem.

Usage: python scripts/click_test.py [base_url]   (default https://heavymusix.com)
Writes problems to health_report.md (appends) and exits 1 if anything is wrong.
"""
import os
import shutil
import sys

from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://heavymusix.com").rstrip("/")
HOST = BASE.split("//", 1)[1].split("/", 1)[0]
SHORTCUTS = {"radio/": "/index.html", "az/": "/arizona-metal-shows.html", "join/": "/newsletter.html",
             "submit/": "/submit.html", "today/": "/index.html", "week/": "/this-week-in-metal.html"}
# Pretend the radio is playing: the player box counts as "on" once it is not "warm".
PLAYING = """() => { var d = document.getElementById('hmx-dock');
  if (!d) { d = document.createElement('div'); d.id = 'hmx-dock'; document.body.appendChild(d); }
  d.classList.remove('warm'); }"""
PAGE_OK = """() => ({u: location.pathname, h1: document.querySelectorAll('h1').length,
  main: !!document.getElementById('main'),
  wide: document.documentElement.scrollWidth > innerWidth + 1})"""

problems = []


def settle(pg, want=None):
    """Wait (up to 8 s) for the new page to show its h1 and main, instead of a fixed pause.
    A fixed 1.2 s wait gave false alarms when the live site was slow (Dec 13, 2026)."""
    cond = "document.querySelector('h1') && document.getElementById('main')"
    if want:
        cond += f" && location.pathname === '{want}'"
    try:
        pg.wait_for_function("() => " + cond, timeout=8000)
    except Exception:
        pass
    pg.wait_for_timeout(300)


def chrome():
    for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        p = shutil.which(c)
        if p:
            return p
    return None


def new_page(b, w):
    pg = b.new_page(viewport={"width": w, "height": 850})
    pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)[:120]))
    # Only our own site: skip YouTube, fonts and counters so the test is fast and steady.
    pg.route("**/*", lambda r: r.continue_() if HOST in r.request.url else r.abort())
    return pg


def start(pg, path, live):
    pg.goto(BASE + "/" + path, wait_until="domcontentloaded")
    pg.wait_for_timeout(700)
    if pg.evaluate("() => !!document.getElementById('hmd')"):   # the doors opening (Dec 2026): send him away like a fan's tap
        pg.keyboard.press("Escape")
        if pg.evaluate("() => !!document.getElementById('hmd')"):
            problems.append("The doors opening did not close on the home page.")
    if live:
        pg.evaluate(PLAYING)


def check_calc(pg, where):
    r = pg.evaluate("""() => { var f = document.getElementById('fd-merch'), o = document.getElementById('fd-merch-out');
      return {there: !!f, text: o ? o.textContent : '', round: f ? getComputedStyle(f).borderRadius : ''}; }""")
    if not r["there"] or "you keep" not in r["text"]:
        problems.append(f"Fair Deal calculator shows no numbers ({where}).")
        return
    if r["round"] in ("", "0px"):
        problems.append(f"Fair Deal calculator lost its look ({where}).")
    pg.fill("#fd-merch input[name=price]", "30")
    pg.wait_for_timeout(200)
    if "$18.00" not in pg.evaluate("() => document.getElementById('fd-merch-out').textContent"):
        problems.append(f"Fair Deal calculator did not update when a number changed ({where}).")


def main():
    exe = chrome()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
        pg = new_page(b, 390)
        start(pg, "index.html", False)
        pg.goto(BASE + "/", wait_until="domcontentloaded")
        try:
            pg.wait_for_function("() => !document.getElementById('hmd')", timeout=15000)   # must always finish by itself
        except Exception:
            problems.append("The doors opening covers the home page and never finishes.")
        try:   # open the menu and test only the links a visitor can see (Style C hides the repeated quick buttons)
            pg.click("button.navtoggle")
            pg.wait_for_timeout(250)
        except Exception:
            problems.append("The menu button could not be tapped on the home page.")
        links = pg.eval_on_selector_all("#mainnav a", "els => [...new Set(els.filter(e => e.getClientRects().length).map(e => e.getAttribute('href')))]")
        pg.close()
        if len(links) < 10:
            problems.append(f"The hamburger menu has only {len(links)} links.")
        for live in (False, True):
            mode = "radio playing" if live else "radio off"
            for w in (390, 1280):
                size = "phone" if w == 390 else "computer"
                pg = new_page(b, w)
                for h in links:
                    start(pg, "index.html", live)
                    pg.errs.clear()
                    try:
                        pg.click("button.navtoggle")
                        pg.wait_for_timeout(250)
                        pg.click(f'#mainnav a[href="{h}"]')
                        settle(pg)
                    except Exception as e:
                        problems.append(f"Menu link {h} could not be tapped ({size}, {mode}): {str(e)[:80]}")
                        continue
                    r = pg.evaluate(PAGE_OK)
                    if not (r["h1"] and r["main"]):
                        problems.append(f"Menu link {h} opened a blank or broken page ({size}, {mode}).")
                    if r["wide"]:
                        problems.append(f"Menu link {h}: page scrolls sideways ({size}, {mode}).")
                    if pg.errs:
                        problems.append(f"Menu link {h}: script error ({size}, {mode}): {pg.errs[0]}")
                    if h == "fair-deal.html":
                        check_calc(pg, f"{size}, {mode}")
                pg.close()
        pg = new_page(b, 390)
        for s, want in SHORTCUTS.items():
            start(pg, "fair-deal.html", True)
            pg.evaluate(f"() => {{ var a = document.createElement('a'); a.href = '{s}'; a.id = 'ct-go'; a.textContent = 'go';"
                        " document.querySelector('main').prepend(a); }")
            pg.click("#ct-go")
            settle(pg, want)
            r = pg.evaluate(PAGE_OK)
            if r["u"] != want or not r["h1"]:
                problems.append(f"Shortcut {s} did not reach {want} while the radio played (got {r['u']}).")
        pg.close()
        b.close()

    if problems:
        with open("health_report.md", "a", encoding="utf-8") as f:
            f.write("\n## Click test (a real browser tapping through the site)\n\n")
            f.writelines(f"- {x}\n" for x in problems)
        print("\n".join(problems))
        sys.exit(1)
    print(f"Click test: all {len(links)} menu links, {len(SHORTCUTS)} shortcuts and the calculator work.")


if __name__ == "__main__":
    main()
