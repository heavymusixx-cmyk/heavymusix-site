# The blueprint: how everything here runs

Heavy, Jan 2, 2027: "All of it has to be flawless", "the blueprint and process of all our other music sites like az and
others in future", "not only for shows but everything in HM is the blueprint. That's why I say makes it perfect running system."

HeavyMusix is the pattern for AZMusix and every site after it. Every bot, auditor and chat works by this page. Details and
Heavy's own limits stay in CLAUDE.md, which wins wherever the two differ.

## Five steps, for every kind of work

1. **Source first.** Get it from the one it's about: the band, then its label, then the venue, then media.
2. **Check before it goes out.** A test or a second source, every time. Not sure = it waits.
3. **Look at it live.** Open the public page or post as a stranger. "The robot said done" is not proof.
4. **Write it down.** What changed, from which source, why, and how to undo it.
5. **Fix the cause.** A mistake gets fixed, then the gap that let it in gets closed, then every other place with the same
   gap gets checked, the same day.

"Could not read it" is never "there is nothing". Say the number that is still open; never call something perfect while it isn't.

## Each part, its source, its checks and its auditor

| Part | True source | Checked before | Checked after | Auditor |
|---|---|---|---|---|
| Shows and tour dates | The band's own tour page | own_tours.py, tour_check.py | health_check.py, 5 bands a day by hand | Facts |
| Band pages (members, albums, label, bio) | The band's own site, then the label | Two sources a fact | side_test.py | Facts |
| Clubs and festivals | The venue's or festival's own site | Two sources | build_pages.py warnings | Facts |
| News and history | The band, label or interview itself | Two sources, block list | Story opened live | Facts |
| Radio and playlists | Heavy's picks, metal radio, the band's own upload | Lyrics check, block list | rotator log, radio_test.py | Every-robot |
| Posts and videos | A checked story from this site | video_check.py, read_time.py | ig_preview_check.py, opened signed out | Posts |
| Emails and outreach | The address on their own site | Template, opt-outs, never twice | Read back, bounces | Outreach |
| Comment replies | What they really wrote | "How we answer people" | Opened live | Posts |
| Sign-up and follow buttons | Our own forms | signup_test.py | join_reach_test.py on two phones and a computer | Every-robot |
| Legal pages | What we really collect and do | legal_check.py | Read live | Every-robot |
| Numbers and reports | The platform's own count | scorecard.py | Compared with the app | Every-robot |
| The robots themselves | Their own run and its result | Tested on a sample first | health_check.py, last run of every task | Every-robot, second look |

## How we build

- Names, colors, bands, lists and limits live in data files or at the top of a script, never buried in the code.
- Every script says at its top what it does, why, and what it needs. Every check has a test, run on a sample before it runs live.
- A robot is a polite visitor: it obeys a site's robots rules, comes at most every other day, and never pushes past a block.
- A bad visit never wipes a good result. Every save can be undone. Git history is never rewritten.
- A new site starts with all of these checks on, from its first day. Nothing new starts before Heavy says so.

## Kept true

The every-robot auditor takes one row a day, in order, and tests it from source to live page. It writes the result in
social/audit_log.json as {"date", "blueprint": row, "result": "pass" | "fixed" | "open", "what"}. An "open" row comes first the
next day. Sunday's end-of-week report says how many of the 12 rows pass. Add a row when a new part is added.
