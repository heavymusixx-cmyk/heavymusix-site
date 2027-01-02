#!/usr/bin/env python3
"""Tests scripts/own_tours.py on sample pages (tests/own_tours/) before it opens a real band site.
Each sample is a trap the reader fell into once. Run: python3 scripts/own_tours_test.py   (own-tours.yml runs it first)"""
import asyncio, functools, http.server, os, sys, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_tours as o

WANT = {"widget": 5, "paragraph": 5, "home": 0, "old": 0}
DATES = {"27 Jan 17": "2017-01-27", "13-15 Aug 2027": "2027-08-13", "29.04-01.05.2027": "2027-04-29", "2027 May 6": "2027-05-06", "January 20, 2028": "2028-01-20"}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def main():
    from playwright.async_api import async_playwright
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=os.path.join(o.ROOT, "tests/own_tours")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    o.robots = lambda u: True
    bad = [f"{s!r} read as {o.day(s)[0]}, not {w}" for s, w in DATES.items() if str(o.day(s)[0]) != w]
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context()
        for name, n in WANT.items():
            _, r = await o.read(ctx, name, {"official": f"http://127.0.0.1:{srv.server_port}/{name}/", "tour": []})
            if len(r["shows"]) != n:
                bad.append(f"sample '{name}': {len(r['shows'])} shows, not {n}: {[s['text'][:40] for s in r['shows']][:3]}")
        await br.close()
    print("Own tour reader test:", "all good" if not bad else "FAILED\n" + "\n".join(bad))
    sys.exit(1 if bad else 0)

asyncio.run(main())
