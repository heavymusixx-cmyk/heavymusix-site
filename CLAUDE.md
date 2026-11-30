# HeavyMusix site: standing rules for anyone working here

The owner's public name is "Heavy". Never put his real name anywhere: site, code comments, commit messages.

## Site quality standard (always)

Keep improving the site. Every page must meet all of these:

- **Current web standards.** Valid, semantic HTML5: one `<h1>`, landmarks (`header`, `nav`, `main id="main"`, `footer`), and a skip link as the first thing in `<body>`. Use modern CSS and no deprecated markup.
- **Accessibility: WCAG 2.2 Level AA (ADA).**
  - Text contrast is at least 4.5:1. Use `--blood-text` for red text on dark backgrounds, never `--blood-hot`.
  - Keyboard focus is always visible, and everything works with a keyboard and a screen reader.
  - Images have alt text, and every form field and button has a label or name.
  - Nothing relies on color alone.
  - Respect `prefers-reduced-motion`.
  - Touch targets are at least 24px, ideally 44px.
- **Responsive and adaptive design.** Pages work on phones, tablets and desktops: fluid layouts, no sideways scrolling, text readable without zooming. The hamburger menu shows on every screen size (owner's choice); on computers it drops down as a panel at the right. The radio player stays usable on small screens.

- **Polished, organized and easy to use (owner's request, Nov 21, 2026).** Pages look attractive and finished, the most useful things come first, related things are grouped, long lists show a sensible amount at a time ("Show more"), and nothing feels cluttered or repeated. Every Saturday review looks for one or two concrete ways to make the site easier and more inviting, and makes them.

Fixes and improvements toward this standard never need approval.

**Standing permission (owner, Nov 21, 2026: "No more asking me permission to do what needs to be done").** Always review, analyze, fix and change the site to make it efficient, attention-getting, organized and polished, without asking: design, layout, page organization, navigation, how content is presented, interactive touches, speed. This overrides any older "new features need approval" wording for site work. Just do it, test it, and log it in the playbook's Work log. Still ask the owner first for: new accounts, anything that brings in money (store, ads, sponsors, prices), anything with legal effect (opening band submissions, terms, collecting personal data), and big new services or whole new sections (a gig board, a store, band sign-ups).

## Real music only (owner, Nov 29, 2026: "a hard rule forever")

No AI-generated music anywhere on HeavyMusix: not in HeavyMusix Radio, the Radio Show, clips, band pages, news features, Band of the day or the store. Songs must be written and performed by real people (normal studio tools are fine; AI-generated songs, vocals, instruments, lyrics and voice clones are not). Robots never queue, feature or write up an AI-generated song or "band"; if one is found, flag it to the owner so he can pull it. The rule is stated on about.html and submit.html and in every band contract (document 1 section 7.4).

## Brand lines (owner, Nov 26, 2026)

- The one brand line is **"Where every MetalHead and Band belongs."** (capital M, H and B), with a ™ after it in the header. It sits under the logo on every page and in the footer.
- **Do not use "Every band gets a turn" anywhere** (owner dropped it). Home page headline is the brand line itself, and the small line under the logo shows on every page, home included (owner, Nov 29, 2026); "Arizona's home for metal." is the headline of the Arizona page (arizona.html).
- Use ™ (never ®) on HeavyMusix and the brand line until the USPTO registers them.

## How the site is built

- Hand-made pages (`index.html`, `news.html` and so on) share the header and footer. **Change the header or footer in every hand-made page AND in `article.html`.** `scripts/build_pages.py` copies its header and footer from `article.html` into every generated story, band, genre, history and episode page, and wraps each page body in `<main id="main">`.
- `radio.js` runs on every page. It is the player, the pop-out player, the hamburger menu and in-place page loading (so the music keeps playing). Bump its `?v=` number in every page when you change it, and do the same for `style.css`.
- Header (Nov 21, 2026): logo, then a **Follow** button and the hamburger. Follow opens a panel built by `radio.js` from its `FOLLOW` list (email sign-up first, then Instagram, Threads, YouTube, Facebook, TikTok, X, Bluesky, Discord, Get the app). To add a link (e.g. the Bluesky profile or Discord invite), fill in that entry's `href` and `note` in `FOLLOW` and bump radio.js's `?v=`; an empty `href` shows "Coming soon". Any button with `data-follow` opens the panel. The menu has search on top and two columns on computers. Unsubscribing must always stay one click and easy to find (owner: "we are honest and fair and love the community").
- **No genre labels anywhere (owner, Nov 21, 2026): it's metal, period.** No subgenre pages, tags, filters, search terms or labels on band pages, Band of the Day, menus or the submit form. News stories and history may still describe a band's style in their own words ("Bay Area thrash legends"); the rule is that the site never sorts, labels, tags or advertises anything by genre. Old /genres/ links redirect to Find a band (404.html).
- **Band pages (owner, Nov 29, 2026): "Bands first with me only."** No outside links on band pages (band site, Bandcamp, socials, stores) unless the band has signed: a band that signed the free permission form (`"permission_signed": true` in `show/bands.json`) gets ONE link to its official site or socials (owner decision, Nov 29, 2026); store, Bandcamp and merch links only for bands with a signed HeavyMusix merch deal (`"merch_deal": true`); heavy hitters who want more get a contract. Only the owner sets these flags, after the signed form is logged in the Band Deals Tracker. "When joined with me, bands first": bands with `"merch_deal": true` lead Find a band (a "HeavyMusix bands" section and badge), come first in band search results and in "More metal from" lists, and their page kicker reads "HeavyMusix Partner" (owner decision #1, Nov 29, 2026: label it openly as a partnership, explained at about.html#partners). Radio airplay, the Radio Show, news coverage, history and Band of the Day must NEVER depend on any deal; robots never favor partner bands there. The deal = HeavyMusix gets a percentage of the band's merch sold through heavymusix.com, so a contracted band's merch button points to the HeavyMusix shop, never the band's own store (shop opens only after launch and attorney sign-off). Each band gets a short bio (`"bio"` in `show/bands.json`, 3-4 sentences in HeavyMusix's own words, every fact confirmed on multiple independent sources (at least two; pages copying each other count as one; if sources disagree, a third must settle it or the fact stays off), style described in words but never a genre label). Album and year show next to a song only when checked against a second source (`"ok": true` in `show/songinfo.json`); the automatic lookup makes mistakes. Every band page also gets (owner, Nov 29, 2026, for all bands): all albums with years in order with the most popular marked "Fan favorite" (`"albums": [{"t","y","top"}]`), upcoming tour dates with no ticket links (`"tour": [{"d","city","venue"}]`, `"tour_checked"`), its metal history moments (today's first, as "On this day") and its news. Album data also feeds album-anniversaries.html (albums turning 10, 15, 20 ... 60 this year; "This week" when the album has a confirmed full release date `"rd": "YYYY-MM-DD"`), and Arizona tour dates feed arizona-metal-tours.html. Both pages build themselves and stay noindex until they have content. The "HeavyMusix band bios" scheduled task adds 20 bands per run, twice a day (1:43 PM and 7:43 PM Arizona), unsigned bands first, until every band is done; then it drops to once a day and re-checks tour dates every 2 weeks.
- Visitors stay on the site: internal links load in place. Outside links open in a new tab on computers; on phones and tablets radio.js strips target="_blank" and lets the phone follow the tap itself in the same tab (never location.href or window.open), so app links open the app and HeavyMusix stays put (a new tab was left as a blank white page when the phone handed the link to an app; owner reported Nov 26, 2026).
- Fan email: when you make a change fans would notice (a new button, page or feature), add one plain, friendly line to `social/updates.json` (date, text, link; newest first, keep about 20). The weekly fan email shows the last 7 days under "New on HeavyMusix". Big moments (launch day, submissions open, merch) get a one-off email: write `social/announcement.json` (id, subject, title, text, link, button), show it to the owner, and only after he approves run the "Weekly fan email" workflow with "announce" on.
- Test before pushing: `node --check` on changed JS, run `python3 scripts/build_pages.py`, and render pages at 390px and 1280px wide.

## Schedule: Eastern time

The site updates by **5 AM Eastern** every day: stories (Claude task, 4:23 AM ET), headlines (4:51 AM ET, then every 4 hours), playlist reshuffle (5:05 AM ET), social clips (5:11 AM ET), Radio Show builder (5:20 AM ET), song info (album and year, 5:40 AM ET). GitHub schedules are in UTC and set for Eastern Standard Time. **On the second Sunday of March, move each of those UTC hours 1 earlier, and on the first Sunday of November, move them back**, so they stay at the same Eastern time. Auto-post times and the nightly Arizona shows roll stay as they are.

## Skins (owner-approved, automatic)

`skin.js` (in every page's head) picks the look by date; `style.css` holds the colors and art. Every skin stays dark, evil and metal, with metal lettering that is easy to read (Metal Mania or Pirata One; no blackletter like UnifrakturCook, owner said it was hard to read, Nov 29, 2026), and must pass AA contrast.
- Weekly rotation every Monday: Blood, Crypt, Toxic, Frost (counted from Mon Nov 16, 2026).
- Holidays override the week: Valentine's (Feb 7-14), St. Patrick's (Mar 14-17), 4th of July (Jun 28-Jul 5), Halloween (Oct 15-31), Thanksgiving (the Sunday before through the Saturday after the 4th Thursday; owner moved the start up a day, Nov 22, 2026), Christmas (the Sunday after Thanksgiving through Dec 26; owner, Nov 29, 2026), New Year's (Dec 27-Jan 2). Holiday skins use the holiday's colors across the whole page, a skull in a holiday hat, and a garland under the banner. Art lives in `images/skins/`.
- Preview with `?skin=<name>` (lasts only while browsing in that tab; a normal visit always follows the schedule). The owner will fine-tune the looks later.
