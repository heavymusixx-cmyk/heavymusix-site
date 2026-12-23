# HeavyMusix growth playbook

Every robot that posts, captions, makes videos or reads social stats follows this file.
The weekly growth deep dive rewrites the "This week" section. Everything here stays inside
CLAUDE.md's rules (real music only, no hate, no genre labels, never "exclusive", Phil Anselmo
never featured, outreach messages shown to the owner first).

Goal, in order: people listening on heavymusix.com, email sign-ups, then followers.
Judge every change by site visits and email sign-ups, not likes.

## What the platforms reward (researched Dec 20, 2026)

- **Instagram Reels reach new people; sends (DM shares) matter most for that.** Likes matter
  more for followers. Make Reels people want to send to a metal friend: a surprising fact,
  "on this day" history, a band most people haven't heard, an Arizona show worth going to.
- **Original content only.** Accounts that mostly repost get pushed less. No other app's
  watermark on any video. Our own logo is fine.
- **The first second decides it.** Every platform shows a new video to a small test group
  first and stops pushing it if they swipe away. Hook on screen in the first ~0.5 s
  (make_reel.py and make_clip_hook.py already do this). Keep Reels/Shorts 15-30 s.
- **Consistency beats volume.** Two strong posts a day are better than five weak ones.
- **No engagement bait.** Never "tag 3 friends", "comment YES", "share if you agree".
  Ask real questions instead ("First metal show you ever went to?").
- **Threads runs on replies.** Posts that start a conversation get shown more, and replying
  to replies lifts engagement a lot. Short, opinion-starting metal posts work best there.
- **YouTube Shorts:** a small test audience first; retention and swipe-away rate decide.
  Clear, niche-consistent titles under ~60 characters.
- **Collab posts** (one post shown on both accounts' feeds) beat tags for reach. Owner approved
  (Dec 20, 2026) collab invites to any band on our radio, worldwide: autopost.py adds ONE band
  (checked "ig" + "ig_ok") as collaborator on each Reel about that band, so 1-2 invites a day,
  never mass invites. Known Meta bug: API invites may not notify the band, so they sit "Pending";
  the daily manager checks /<media>/collaborators and lists accepted/pending in the report.
  Filling checked Instagram handles for radio bands (2 sources) is a daily job until all are done.
- **Reddit:** at most 1 post in 10 about HeavyMusix; r/Metal is strict. Only with the
  owner's OK, from a real account, following each subreddit's rules. Never spam.
- **Trial Reels** (test a Reel on non-followers first) open at 1,000 followers. Use them then.

## Daily habits for the social manager

1. Reply to every new comment on Instagram, Facebook and Threads, like a real person:
   short, warm, varied wording, no links pasted in replies, never the same reply twice in a row.
2. Read social.json (reports branch): note which post had the best views, sends/shares and
   average watch time; make tomorrow's posts more like the winners and drop what flops.
3. Every caption: one clear reason to tap through (listen free 24/7, Arizona shows this week,
   the band's page). Instagram: max 5 hashtags, specific first. Tag bands only with
   "ig_ok": true.
   Radio hook (owner, Dec 21, 2026, "Great"): when a post or clip points to the radio, use
   the home page promise "Free. No sign-up. Just press play." (in the caption or the end
   card), so the post and the site say the same thing. For bands, the matching line is
   "You make the music. We pick by the music alone, never for money. Free, never exclusive."
   Same lines in video auto-posts (owner, Dec 21, 2026: "Could for video auto posts too"): the
   radio and Got a band? promos in scripts/social_plan.py carry them on screen and in the caption.
   Never promise a band airplay (Heavy reviews every band first). Vary the rest of the wording so it never reads as spam.
   Question-first tips (owner, Dec 21, 2026: "do what you think is best"): tip posts and
   videos open with the question a band would really ask (social/tip_questions.json, by tip
   id; kicker "Bands ask"), and the tip is the answer. Indie-artist educators on Instagram
   get 100K-800K views with this format. Every new tip in tips.js gets a question line too;
   questions only, the facts stay in tips.js. Real questions from comments can become new tips.
   Series hooks to test (Dec 21, 2026, from indie-music creators with 118K-302K views): group
   2-3 tips on one theme as "Part One / Part Two" ("Money bands leave on the table, Part One").
   Curiosity is fine, but the hook must stay true: no "illegal", "secret" or "nobody tells you"
   unless it's literally so. Keep whichever format gets more views and shares in social.json.
   Pain-first hooks for bands (Dec 21, 2026, from band-marketing creators): open on the band's
   real pain, then the free fix we already have. "Playing to half-empty rooms?" / "No one can
   come to a show they don't know about." -> our free show listings in cities worldwide (counts
   only from the build's "Metal shows worldwide:" line) and the tip "Promote your own shows".
   True line bands can act on: we check show dates on the band's own official site, so keep
   your tour page up to date. Story hooks ("I watched a band...") only for things that really
   happened; never invent a story.
4. Put the most shareable item of the day (history, a hidden-gem band, a big show) in the
   evening slot.
5. Report what changed and why in the daily email, owner's actions first.

## Waiting on the owner

- Comment-to-DM ("Comment METAL and we'll DM you the free radio link"): built
  (scripts/comment_dm.py, hourly). Needs instagram_manage_messages on the Page key and
  "Allow access to messages" in the Instagram app (owner, tonight). Owner turned it on Dec 20, 2026
  ("Go live"): Instagram captions carry the "Comment METAL" line. If a DM fails, the robot answers
  the comment publicly with the bio link; the daily report must flag any "last_error"/"failed" in
  social/comment_dm.json so it gets fixed fast.
- Reddit: owner decides whether to make an account.

## This week

Dec 22, 2026 (afternoon), the story to tell. Asked why he built HeavyMusix, Heavy said: "Love of metal one place so I don't have to search." He uses the site and playlist himself to see who's playing Phoenix.
- **Lead with this, not "free 24/7 metal radio"** (people can hear metal anywhere): "I love metal and got tired of searching for it, so I put it all in one place." Shows, news and radio together is the reason to come.
- **Use it in:** promo-type posts, the daily fan-question post when it fits, bios when next edited, and band/media notes. Hooks for people who missed a show: "Ever find out a band played your town the day after?"
- History Shorts stay the lead format on YouTube with the same hooks and the same one ask at the end; this is a wording change for promos, not a new plan. Compare promo views before and after at the Jan 6, 2027 review (promos before: 5-30 views).

Dec 22, 2026, owner's standing direction ("Just keep learning what's working with advertising and posting. What people say, the results ... I will eventually make my videos and I can do the video ads, but let's keep tracking"):
- **Keep tracking, keep learning.** Every daily run and every weekly deep dive records what worked and what didn't, from the numbers AND from what people say (comments, replies, DMs, shares, what fans ask). Quote the real words that show what people care about (no names) in growth_log.json.
- **Hold the big moves.** Our stats and Facebook are new; give the current plan time. Small, logged tweaks only until the Jan 6, 2027 review.
- **Heavy's own videos are coming** (him on camera, and video ads made by him). When they start, track them separately from robot clips (post type "heavy"), and compare: real person vs robot card. Ads are money: Heavy decides every ad buy; we only report what organic posts teach about which hook, length and topic would make a good ad.

Dec 22, 2026 (owner: "Are you ... adjusting based on what you learned with hooks and what people stop to see the attention getters?" Review with him on Jan 6, 2027):
- **Do more of what stopped people.** Only one video broke out: Judas Priest "Live in London, recorded on this day in 2001" (1,343 of 1,486 YouTube views in 14 days). Its hook: a famous band's name and a big moment in the FIRST SECOND, plus the year. Every video's first frame and title now follow that: band name + "on this day" + year, no logo or label first.
- **History is the lead format on YouTube, twice a day if there's a strong moment** (big-name band, round anniversary). News on YouTube works when a known band leads the title (Dec 22 numbers: Soulfly tour 227 views, Leaves' Eyes new singer 152 in its first 4 hours); site promos and the city/hub post stay lowest (7-17), so evenings lead with history and the hub is only a fallback.
- **Name it a series:** start every history Short's title with the band and end the on-screen card with "This day in metal, every day on HeavyMusix" so YouTube groups them and returning viewers recognise it.
- **One ask per video, the same everywhere:** the end card shows "All your metal. One place." + heavymusix.com + "Tap our name, then the link" (changed Dec 23, 2026; was "Free metal radio 24/7"). Pin a comment with the link on each Short.
- **Spend effort where views are:** Facebook (0.3 views/post) and Threads (5.5) get the same clip with no extra work; no hand-written queue posts for them until they show life. Effort goes to YouTube and Instagram Reels.
- **Promo:** V9 (Dec 19) is the only promo. Make the next one in the history style (a famous moment first, then "hear it free 24/7 on HeavyMusix"), not a site-features promo, which got 5-30 views.
- **Judge on Jan 6, 2027:** YouTube views per Short (target: median over 100), subscribers (target: 25+), site visitors from YouTube/Facebook (utm), radio listening hours (target: above 0), email sign-ups.

Dec 21, 2026 (first real numbers, Dec 14-20; small sample, re-check Sunday):
- **Views don't turn into visits yet.** ~1,550 post views in 14 days, ~30 site visitors a day. YouTube Shorts are ~85% of
  all views (one "On this day" history Short: 1,335) but sent 2 visitors on Dec 20. Fixed: the Short's first line now
  points to heavymusix.com (it pointed to the YouTube playlist). Every video ends on one spoken/on-screen reason to visit.
- **Facebook sends the most visitors** (10 of 31 on Dec 20) even with tiny post reach: shares from real people's
  profiles work. Keep the site link in every Facebook post; Heavy sharing a post from his own profile is worth it.
- **History wins, promos lose.** History posts: ~270 views each; news ~1; site promos 5-30. Lead with history and
  "on this day" on YouTube and Instagram; fold the promo into a history/news post's last line instead of a promo post.
- **Real people beat robot cards.** The Meet & Greet photo post was our best on Threads (55) and Instagram (49).
  Ask Heavy for one real photo or 10-second phone clip a week (a show, a record, his setup); post it as is.
- **Email:** sign-ups were 0 because the form sent people off-site and only the menu offered it. Fixed Dec 21: form in
  a box on newsletter.html (radio keeps playing) and an email tile on all 541 story/band/history pages. Judge by
  signup-click/* vs email_subscribers in the scorecard.
- **Fan questions:** Wed, Fri and Sun afternoons (Threads, Facebook, Bluesky) now ask a real fan question
  (QUESTIONS in scripts/social_plan.py) instead of a promo. Measure replies vs the old promos; keep or cut in 2 weeks.

Research, Dec 21, 2026 (what works for small publishers, newsletters and creators in 2025-26; ranked; do in order):
1. YouTube: Shorts links are NOT clickable (YouTube removed them, Aug 2023). Routes that work: the channel link next to
   Subscribe (must be heavymusix.com), and each Short's "related video" pointing to a weekly long "This week in metal
   history" video whose description link IS clickable. Build that weekly video (robot); owner checks advanced features.
2. Facebook: native video/photo posts, site link in the FIRST COMMENT, not the post (link posts get little reach and
   some Pages are capped at 2 link posts a month). Fan and city show groups: owner joins and helps.
3. Instagram: make Reels people SEND to a friend (sends are a top-3 ranking signal). One Story a day with a link sticker
   to the day's page. Trial Reels once allowed.
4. Bluesky clicks far above its size (one publisher: 3,800 visits from 3,300 followers); Threads users barely click.
   Get into metal starter packs; use Threads for talk, Bluesky for links.
5. Google Discover: big real images (max-image-preview:large added Dec 21), plain headlines, fresh stories.
6. Email: a gentle sign-up box after ~30 s or the 2nd page, with a clear gift, roughly doubles sign-ups vs no gift.
   Must be accessible (Esc closes, focus kept) and shown once per visitor.
7. Bands: one personal note per featured band with a ready 1080px image and the page link (owner sends).
8. Real photos and clips from Heavy at shows beat robot cards.
9. Communities (city subreddits, Discords): helpful weekly show roundups, about 9 helpful posts per self-link (owner).
Avoid: link posts on Threads, a link sticker on every Story, pop-ups on arrival, spreading effort evenly over 6 apps.
- **Where visitors come from** is now in reports visitors.json (top_referrers, top_countries): read it before changing posts.

## Posting rhythm (owner, Dec 20, 2026: "post as much as possible ... so we don't look desperate, spamming")
- Threads, Facebook, Bluesky (and Discord once it opens): 3 a day (8:41 AM news, 1:41 PM afternoon post, 5:41 PM evening post).
- Instagram: 2 a day (morning and evening), plus the collab invite on Reels. More feed posts a day cut reach per post there.
- YouTube Shorts: the evening video. TikTok: 1-2 a day, scheduled from Heavy's Chrome after his yes.
- Never the same kind of post twice in one day; the worldwide shows post at most 3 times a week. If reach per post drops for two weeks after a change, cut back.

## Growth deep dive (Dec 20, 2026; owner: "deep deep dive, do everything possible to grow")
What the research says works for a small, new metal brand, in order of payoff for us:
1. Other people's audiences first: band shares (band page emails/notes), Instagram collab Reels (small accounts see the biggest lift), guests on the Radio Show who share their episode.
2. YouTube Shorts is our best channel: keep one a day, hook in the first second, topical (news, anniversaries); point Shorts to longer content once the Radio Show exists.
3. Local search: city show pages with MusicEvent markup (live); win small queries ("<band> <city>", "metal shows <city>"), not "concerts near me".
4. Email: a giveaway (band merch, tickets) is the fastest list builder; needs the giveaway rules OK'd first. Referral programs only after the list has real engagement.
5. Reddit and Facebook groups: helpful first, links rarely (under 10%), each group's rules read first; Friday self-promo threads where allowed.
6. Later, the big moves metal media used: a HeavyMusix showcase night with bands (MetalSucks and Metal Injection did showcases/festivals), partnerships with other sites.
Not worth it now: Mastodon, Tumblr (tiny metal reach). Parked on the After launch list.
