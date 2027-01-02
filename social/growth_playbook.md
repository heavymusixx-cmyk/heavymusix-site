# HeavyMusix growth playbook

Every robot that posts, captions, makes videos or reads social stats follows this file.
The weekly growth deep dive rewrites the "This week" section. Everything here stays inside
CLAUDE.md's rules (real music only, no hate, no genre labels, never "exclusive", outreach messages shown to the owner first).

Goal, in order: people listening on heavymusix.com, email sign-ups, then followers.
Judge every change by site visits and email sign-ups, not likes.

## What the platforms reward (researched Dec 20, 2026)

- **Instagram Reels reach new people; sends (DM shares) matter most for that.** Likes matter
  more for followers. Make Reels people want to send to a metal friend: a surprising fact,
  "on this day" history, a band most people haven't heard, an Arizona show worth going to.
- **Original content only.** Accounts that mostly repost get pushed less. No other app's
  watermark on any video. Our own logo is fine.
- **"Weird but true" metal life and true short metal stories, once a week each (Heavy's sister's
  idea, Dec 24, 2026; Heavy added "And true short metal stories").** Fans DM-share odd, human
  stories about metal musicians (example: a Slayer singer raising cattle on a Texas ranch) and
  short true stories (how a famous song or band name came about, a legendary show, a band's
  hard road before the break), told in 4-6 short lines or a 20-30 s Reel. Make our OWN card instead of reposting a fan page: the fact in our
  words, checked on two independent sources (fan pages and meme accounts never count), our own
  art (no band photos), source named in the caption, and a real question ("Which metal musician
  would you trust with your farm?"). About the band or musician's life, never gossip, health,
  money trouble or anything that mocks them; never about Phil Anselmo. Fan-page posts may be
  shared to our Story now and then (credited), never to the grid. Never repost other shops'
  merch ads: that's free ad space for someone else (Decision test 7). Check sends and site
  visits after 4 weeks; keep, fix or drop.
- **The first second decides it.** Every platform shows a new video to a small test group
  first and stops pushing it if they swipe away. Hook on screen in the first ~0.5 s
  (make_reel.py and make_clip_hook.py already do this). Keep Reels/Shorts 15-30 s.
- **Consistency beats volume.** Two strong posts a day are better than five weak ones.
- **Tagging a BAND is fine (Dec 26, 2026):** "Tag a metal band the world should hear" is a real question and helps the band. Reply to the band when it shows up. Tagging friends for reach is still out.
- **No engagement bait.** Never "tag 3 friends", "comment YES", "share if you agree".
  Ask real questions instead ("First metal show you ever went to?").
- **Threads runs on replies.** Posts that start a conversation get shown more, and replying
  to replies lifts engagement a lot. Short, opinion-starting metal posts work best there.
- **YouTube Shorts:** a small test audience first; retention and swipe-away rate decide.
  Clear, niche-consistent titles under ~60 characters.
- **Sharing one post with others, used wisely (Heavy, Dec 26, 2026).** (1) Invite accounts likely to say yes: small bands on our radio first; giants almost never answer, but the invite is free. (2) Only a Reel that is about them and makes them look good; never a promo of ours. (3) Tell them the day before, in the one note, so the invite isn't a surprise. (4) One invite per band a month at most, so it stays a gift and not spam. (5) Several bands on one Reel once a month (first: Jan 31, four bands), never strangers just for their followers. (6) Never a band from outside the radio, a label's artists we don't play, or anyone who said no. (7) social.json now shows "collabs" with accepted or pending for each post: check it every Sunday, and stop inviting an account after 3 with no answer.
- **Collab posts** (one post shown on both accounts' feeds) beat tags for reach. Owner approved
  (Dec 20, 2026) collab invites to any band on our radio, worldwide: autopost.py adds ONE band
  (checked "ig" + "ig_ok") as collaborator on each Reel about that band, so 1-2 invites a day,
  never mass invites. Known Meta bug: API invites may not notify the band, so they sit "Pending";
  the daily manager checks /<media>/collaborators and lists accepted/pending in the report.
  Filling checked Instagram handles for radio bands (2 sources) is a daily job until all are done.
- **Reddit:** at most 1 post in 10 about HeavyMusix; r/Metal is strict. Only with the
  owner's OK, from a real account, following each subreddit's rules. Never spam.
- **Trial Reels** (shown only to people who don't follow us) open at 200 followers for a business or
  creator account like ours (1,000 is for personal accounts; corrected Dec 26, 2026; we had 17). The day we
  pass 200, post them ourselves for free through Meta's API (`trial_params`, graduation_strategy
  SS_PERFORMANCE, media_type REELS), re-edits of our best Reels with a new opening, 1 a day, never plain copies.
  Don't pay for Buzzfy ($19-39 a month): it does this same thing, and some reviewers report
  Instagram warnings or blocks for duplicate content.

## Daily habits for the social manager

1. Reply to every new comment on Instagram, Facebook and Threads, like a real person:
   short, warm, varied wording, no links pasted in replies, never the same reply twice in a row.
   Heavy, Dec 25, 2026: "Can you monitor comments so I know to respond": the "HeavyMusix comment alerts" task
   sends each new comment to his phone with a suggested reply. YouTube and Threads replies are his, by hand:
   never queue those. Instagram and Facebook comments he hasn't answered by the evening run get the usual reply.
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

- **STOPPED Dec 26, 2026 (Heavy: "that type metal thing I don't think works"): no caption asks for "Comment METAL" any more.** 0 messages sent since it started, 1 comment in all on 19 Instagram posts, and it pushed "link in bio" down. Off switch: "invite" in social/comment_dm.json. The robot still answers anyone who types it on older posts. Look again at 1,000+ followers.
- Comment-to-DM ("Comment METAL and we'll DM you the free radio link"): built
  (scripts/comment_dm.py, hourly). Needs instagram_manage_messages on the Page key and
  "Allow access to messages" in the Instagram app (owner, tonight). Owner turned it on Dec 20, 2026
  ("Go live"): Instagram captions carry the "Comment METAL" line. If a DM fails, the robot answers
  the comment publicly with the bio link; the daily report must flag any "last_error"/"failed" in
  social/comment_dm.json so it gets fixed fast.

## Research is Claude's job (Heavy, Dec 26, 2026: "Who am I researching and providing when you can do this yourself")

- **Never ask Heavy for a number, screenshot or link we can get ourselves.** Short views, watch time and subscribers are in social.json, visitors and plays in visitors.json (reports branch), and the public channel page is open to read. Ask him only for what truly needs his hands or his yes.
- **Bring him findings, not homework.** When he sends an idea, check it, use what fits, then tell him what was done.
- **The Wed/Sat deep dive adds focus (f): video ideas and tools.** Each run, before the other research, look at which recent Shorts are winning for 3 metal or music channels (first second, title, length, topic) and at new creator tools or methods worth using. Copy the method, never their words, art or clips. Try at most one, logged in growth_log.json with its number and check date. Never install a stranger's skill or tool pack. Dec 26: Heavy found a "12 YouTube skills" post before we did; this is so we find them first.
- **Tools checked, so nobody researches them twice.** "YouTube agent skill" (github.com/pedrambuilds/youtube-agent-skill, 12 skills; Heavy sent the superclaudee reel Dec 29, 2026): code read, not run. Free, MIT license, no hidden sends found. Not installed: it is made for long talking videos and for a person clicking through YouTube Studio in Chrome, and our robots already write Shorts titles, descriptions and hooks. One idea worth keeping for when Heavy records: note the second where viewers leave each video, name why, and read those notes before the next script. Motion Reel (motionreel.app; Heavy sent it Dec 26, 2026): schedules and posts Reels, TikToks and Shorts and sends comment DMs. Paid after a 7-day card trial. Our robots already do all of it except TikTok, so Claude advised no for now; paying is Heavy's call. Look at it again if TikTok starts sending visitors.
- **Tease, then answer (live Dec 26, 2026; check % watched Jan 9).** The title and hook hold back the answer ("They played a gig with no amps. Guess where."), the first line of the body gives it. Write the body as 2-3 short sentences: each one appears on its own. make_reel.py prints a WARNING when the words run too long. Never tease something untrue. Birthdays stay plain ("Lars Ulrich turns 63"): they already work.
- **Rising bands beat giants on Instagram (Dec 26, 2026).** Bloodstain reposted our Reel about them: 432 views against 36 to 128 for Metallica and Iron Maiden posts, because a smaller band shares and a giant never answers. Recipe: one band already on the radio, a surprising true hook, its confirmed handle so the invite goes out, morning slot. When a band shares, thank them the same day: one comment under our own post through social/comment_replies.json with "new": true and the post's id. Giants still win on YouTube.
- **Swipe-through slides on Instagram (Dec 26, 2026).** The two most shared posts Heavy sent were slides (one had 3,376 comments and 3,343 sends). Add "slides": [[big, short text], ...] (5-7, hook first, one idea each, the ask last) to a queue.json entry: Instagram gets the slides, everything else gets the video. Use them for lists and how-tos, at most one a week, not for band stories (Reels win there). First: Jan 5. **What that post teaches:** a comment word works when the prize is worth it (a paid job). A free radio link wasn't, which is why "Comment METAL" got nothing. Don't bring a comment word back without a real prize.
- **Curiosity on top of names (Heavy, Dec 26, 2026: "We need our name everywhere is the point and creating curiosity in addition to specific like we are doing").** About 2 posts a week open a gap without giving the answer: 'This classic came out with the wrong name', 'Your band could look very different a year from now'. His example (@disc.live) had 783 sends against 489 likes: people pass on what helps a friend, so band posts end with 'save this'. The answer always follows in the same post and is always true: no fake urgency, no 'link in bio to find out'. The other posts keep leading with the band's name, and our name stays on screen in every video. Tests: Jan 5 and Jan 9 evenings; compare sends, saves and views with that week's band-name posts on Jan 16.
- **Let's make metal fair, on video once a week (Heavy, Dec 26, 2026: "Not on yt, fb, tix, inst?").** Wednesday evenings Jan 13, 20 and 27 (queue.json) go to Instagram, YouTube, Facebook, Threads and Bluesky. TikTok refill task: schedule each of the three on TikTok too, for its own date. Only one a week: our plain promos got 8-55 views on YouTube and famous-band stories 1,000+. Check Jan 28, 2027: 100+ YouTube views = keep going; under 100 twice = back to Threads, Facebook and Bluesky only.
- **Long video ideas with proof (YouTube, Dec 26):** "What Your Favorite Metal Band Says About You" 45K views in 2 days, "The Early Days of Metal's Most Legendary Bands" 122K in 2 months. Origin stories are the best fit for a long video once Heavy is recording.
- **Story videos (test started Dec 26, 2026; check Jan 9):** one band's story in about 4 minutes, no voice (scripts/yt_story.py; facts and sources in scripts/stories/<name>.json). The winners' pattern: famous band + one bold true claim in the title, 3-5 huge words on the thumbnail. razvanpb (Instagram, sells a YouTube course) was checked: his prompts are ordinary research steps we already do; don't buy the course or sign up for the PDF.

## Review schedule: when we look, when we decide (Heavy, Dec 25, 2026: "We have to have stat review and analysis of site and adjust. You come up with a real review schedule that make sense for decisions")

One number decides: **people pressing play on HeavyMusix Radio** (listeners and listening hours; Heavy agreed Dec 25, 2026), then email sign-ups, then followers. Views only count when they bring people to the radio at heavymusix.com.

| When | Who | What it may do |
| --- | --- | --- |
| Daily | site caretaker, social manager | WATCH and FIX only: broken things, alarms (0 listeners 2 days running while people visit = radio broken). No strategy changes on one day's numbers. |
| Wed and Sat | growth deep dive | TACTICS: hooks, titles, post mix, queue. One change per number, each with a check date. |
| Sunday evening | back office, then the weekly decision review | DECIDE: the week's 5 numbers vs last week, keep / fix / stop on every test whose check date came, at most 3 decisions, one note to Heavy (his weekly planning time). |
| 1st Sunday of the month | weekly decision review, monthly part | STRATEGY: platforms, big features, money readiness; 4-week trends only. |

Decision rules:
- Wait for enough data: a post or hook 3 days, a site or player change 7 days, a test 14 days, dropping or adding a platform 30 days.
- One change per number at a time, written in growth_log.json with the number it should move and its check date.
- Too little data to tell = say so and wait; never call a winner on tiny numbers (under about 30 visitors or 10 plays).
- Keep what moved the number, fix once what didn't, then fold it in or stop it.
- Design, money, deals and radio songs stay Heavy's: the review recommends, he decides.

Decision calendar (Heavy, Dec 25, 2026: "Keep moving forward but making decisions at the right times. Not too early or late give time to grow"):
- **Build now, no data needed:** Radio Show #1 (Heavy records after Christmas), then the same show time every week with shout-outs and requests; a weekly story video in Heavy's voice (no songs) as the related video on every Short, once he's ready. These are the product, not tests.
- **Jan 3, 2027 (first monthly review):** first read of the 5-minute listening counts and the Dec 23 iPhone sound fix. Report only; no platform calls yet.
- **Jan 7, 2027:** the path to Play. If visitors keep growing and listening stays under 10 hours a week, recommend play-button design options to Heavy (design freeze). The fans' email gift waits for this call too: no reason to push sign-ups before people listen.
- **Jan 24, 2027 (30 days):** Instagram, Facebook and Threads: keep, cut back or drop, by visits and plays they sent, not views.
- **4 weeks after Show #1 and the weekly video start:** keep, fix or change the show time, the format and the Shorts-to-video mix.
- **100 listening hours a week, held a month:** only then our own stream and sponsors (plan A).

## This week

- **Jan 2, 2027 (auditor):** AIR Media-Tech's look at 18,000 channels (correlational) says Shorts convert best with the Related Video field set, a spoken ask near the end, and an ending that leaves a question open; they put Short-to-long conversion at 0.04% without and about 0.5% with. Backs the Related Video item still waiting on Heavy's Studio sign-in, and suggests testing a story Short whose last line teases tomorrow's story. Source: air.io/en/audience-growth/do-youtube-shorts-help-your-long-form-videos-grow-data-from-18000-channels
- **Jan 1, 2027 (daily growth):** ad Shorts still lose (Happy New Year 55, Overkill tour news 54) while every story Short lands near 1,000 (Megadeth 1,080 in 8 hours). Jan 12's last plain ad in a video slot is now an At the Gates story; the remaining plain promos in evening slots (Jan 5 and Jan 14 "Bands, save this", Jan 13 "Let's make metal fair") are next for the story hunt. Free newsletter directories (Ghost's list) are waiting in places.json for a run with a browser.
- **Jan 1, 2027 (outreach auditor):** band notes at a band's own address keep winning (18 sent, 2 shares) over label and management addresses (22 sent, 0 shares, 3 bounces), but Jan 1 delivered only 1 note because the run spent its tries on giants that publish no address. One change: band notes now start with bands whose official site is confirmed ("official_ok"), mid-size first. Number: notes delivered per run; check Jan 8, 2027.
- **Jan 1, 2027 (Claude with Heavy, vidIQ, 10 credits):** (1) **When:** for English Shorts the strong hours are 5 to 9 PM Arizona, best Friday and Saturday around 6 PM; about 7 AM to 3 PM is below average (benchmark of other channels, not ours). Our 5:41 PM slot sits right on it, our 8:41 AM slot does not. Test from Jan 4: the best story of the day goes at 5:41 PM, the second best at 8:41 AM; compare views per Short with Dec 24-Jan 1 (morning stories about 1,000 to 1,470, evening about 930 to 1,600). Check Jan 18. (2) **What breaks out on small channels (under 50,000 subscribers, last 3 months):** "He missed an Iron Maiden concert for his wedding... so they came to HIM" 193K, "James Hetfield wrote Seek & Destroy in a van on the way to work" 143K, "How heavy music listeners go shopping" 785K. Pattern: one person, one odd human moment, the twist held back in the title. Leads only: confirm every fact on two sources first. Most of them have a voice or moving pictures; ours are words on black. Heavy's own voice over our stories is the biggest thing we haven't tried. (3) Rising searches this month: "slayer full" has high demand and low competition; "unforgiven" and "grim reaper" are too broad to trust.

- **Dec 31, 2026 (growth):** checked mornings confirm it again: the Dec 28 Trivium story morning got 1,031 YouTube / 87 Instagram vs a news-headline morning's 143 / 83. Bluesky's biggest starter-pack directory (blueskystarterpack.com) has no metal or rock pack at all: a HeavyMusix metal pack would be first there, a new project for Heavy after Jan 31.
- **Dec 30, 2026 (auditor, night; Metricool 'How to Grow on YouTube in 2026', metricool.com/how-to-grow-on-youtube):** about 6 in 10 organic YouTube views now come from the Shorts feed, and average Shorts watch time fell by about two-thirds in a year, so the first second matters even more; more Shorts keep adding monthly views, but the lift Shorts give a channel's long videos levels off past about 35 a month. For us: volume is not the lever (we post more than that), the hook and turning viewers into subscribers are. A tool vendor's study, not YouTube's: judge on our own subscribers per 1,000 views.
- **Dec 30, 2026 (growth, Wednesday):**
  - **TikTok is a fault, not a slow start.** Buffer numbers refreshed Dec 30: the 9 newest TikTok posts have 0-1 views each (Lars 0, Judas Priest 1, Lemmy 1, Cozy Powell 1), 0 likes, 0 followers; the same stories got 1,000+ on Shorts. The likely cause: a new account that only ever posted through a scheduling app and never used the app like a person gets held back (OneUp help center, 'Why are my TikTok videos getting 0 views'; the fix it gives is a week of posting and liking in the TikTok app). Robots can't do that part. Heavy's call (note sent).
  - **Threads had no topic.** Our Threads posts carried no hashtag, so no topic feed ever saw them (about 10 views a post). From the next morning post they carry the topic "Heavy Metal" (rock posts "Hard Rock"); if Threads refuses it, the post goes out without it. Check Jan 13: Threads views per post vs about 10.
  - **Ads still lose on Shorts:** Dec 26-30 'New on HeavyMusix Radio' and 'N songs, free, press play' Shorts got 32-291 views; story Shorts 1,024-2,270. Today's tour-news Short (Overkill) had 32 in 8 hours. For the social manager: every open matinee or morning ad in the next 10 days gets a checked famous-band story when one is ready (Jan 9 matinee is now Pantera's No. 1 debut).
  - **Site path is still the weakest step:** Dec 29 had 31 visitors, 0 play taps, 0 listeners, 0 email starts. The page-matched email box (live Dec 30) is the test on that step; don't stack a second site change on it before Jan 13.

- **Studied (2026-12-30): the rest of the music industry, first round (Heavy: "examine what other sites do so we are maximizing all areas", "Everyone on the music industry").**
  - *Show apps (Bandsintown):* bands and venues promote it because it does something for THEM: free listings, fans near each tour stop get alerted, free data on where their fans are. Source: hypebot.com "why every musician should use Bandsintown" (written by a Bandsintown adviser, so promotional). Lesson for us: a band or venue shares us when we give them something useful about their own shows; keep every band and venue note pointing at their own page and its dates, never at us.
  - *Newsletters (publishers):* the biggest signup gains come from asking at the right moment, tied to what the reader is looking at (one publisher +150% signups in 12 months with prompts matched to content), and from peer recommendations and referral rewards. Sources: piano.io "3 tactics leading publishers use for their newsletter strategy in 2026"; beehiiv.com "5 tactics for gaining more subscriber signups". Lesson: our sign-up box says the same thing on every page; a version matched to the page (band page, shows page) is worth testing, but only with wording that promises what the Tuesday email really holds. Swapping recommendations with other metal newsletters is a partnership-type idea: Heavy's yes first.
  - *Metal YouTube (who is big):* the largest metal channels are media with lists and interviews (Loudwire about 2M) and personalities (Rick Beato, Jared Dines, the Punk Rock MBA's band-history explainers); labels outgrow bands because the big videos live there. Source: streamndestroy.substack.com "YouTube subs for 600 metal channels" (March 2024 snapshot, no causes given). Lesson: story explainers about famous bands are a proven lane (ours already win on views); a real face and voice is what the personality channels have and we don't yet; Heavy's own recordings are the long-term edge.

- **Views to subscribers (Dec 30, 2026; Heavy: "turn views to audience subscribers ... This should be ongoing and recurring job").** Our numbers: 26 Shorts, ~18,000 views, 14 subscribers gained (about 0.8 per 1,000 views; guides put the average near 1.7-2.3 per 1,000). Shorts are ~12 s and watched 75-96%, so people DO reach the end card: the ask was the weak part. Best converters: Judas Priest "Live in London" (4 subs / 1,385 views) and Schmier turns 60 (3 / 485); worst for subs: the most-viewed (AC/DC 2 / 2,267, Dave Murray 0 / 1,468). What guides agree on (marketing blogs, loose numbers): a named recurring series, a CTA that says what comes next ("subscribe for tomorrow's story") shown as text, a pinned comment, and a "start here" playlist or longer video. Sources: ytshark.com/youtube-shorts-viewers-to-subscribers, fluxnote.io/guides/youtube-shorts-to-subscribers-strategy-2026, virvid.ai/blog/turning-shorts-views-into-subscribers-2026. Test 1 (live Dec 30): end card "WANT MORE?" became "A TRUE METAL STORY / EVERY DAY" above "TAP OUR NAME" (scripts/make_reel.py). Check Jan 13: subscribers per 1,000 views on Shorts made after Dec 30 vs 0.8 before. Waiting on Heavy: a named series title on the Shorts (new series = his OK until Jan 31), pinned comments (need the YouTube sign-in redo), YouTube "Related video" on Shorts (Studio only).
- **Dec 29, 2026 (auditor, night; Chartlex 'YouTube Shorts for Music Promotion: What Works (2026)', chartlex.com):** music Shorts under 15 seconds are often skipped by the algorithm, 30-45 seconds does best, and an average view duration of 80%+ is strong (under 50% means people leave early). Ours run about 12 seconds. A test for the growth task, one number: make the next few famous-band story Shorts 25-35 seconds (hook in the first second as now, the story told in 2-3 beats) and compare average view duration and views with the 12-second ones; same blog says 3-5 Shorts a week spaced out beats bursts, so keep our steady daily pace rather than adding more. A blog's claim, not YouTube's: judge it on our own numbers.
- **Dec 29, 2026 (growth): the hook goes in "big", the band name in "kicker".** "big" is the video's first frame AND the YouTube title. Praetor's Short with only its name there ('New on HeavyMusix Radio: Praetor') got 32 views; story Shorts with the hook there got 1,002-1,234 the same week (Trivium, Lemmy, Judas Priest). Whoever writes queue.json: a new-band post puts the band in kicker and its hook in big; `python3 scripts/social_plan.py <date>` now warns on a 3-word morning or evening big. Check Jan 4 (Blue Medusa Dec 31, Entheos Jan 2).
- **Dec 29, 2026 (outreach auditor): band notes, own address first.** At 30 band notes, both shares came from bands written at their own address (2 of 15); label, management and booking addresses got 0 shares and 1 polite reply from 15, with 2 dead addresses. band_notes.json now says: when a band publishes its own address, use it before label or management. Number: shares per 10 band notes, check Jan 12, 2027.
- **Dec 29, 2026 (auditor, from YouTube's own Shorts guide for artists, artists.youtube/resources/shorts-for-artists):** use 2-3 relevant hashtags in the title and description and skip #shorts; add on-screen text for people watching muted; many different Shorts per song beat one. Ours still put "#Shorts #metal" in every description (scripts/yt_short.py): the daily growth task tries dropping "#Shorts" for a band hashtag, one change, number: median views per Short over 7 days, check Jan 6.
- **Dec 28, 2026 (growth): ad Shorts lose, stories win.** YouTube, Dec 26-28: "<band>: N songs, free, press play" Shorts got 7-60 views, band-story Shorts 959-2,234. Whoever fills queue.json replaces a morning or evening ad with a checked band story first (four done for Jan 1-4; check Jan 7). Also: from Feb 1, 2027 Shorts revenue needs 10M Shorts views in 90 days (YouTube help 12843009, via vidio.ai); we have 16K, so Shorts are for reach, not money.
- **Dec 27, 2026 (research: how metal accounts grew; doc https://claude.ai/artifact/MxWZTWCMFzgDLJjeEMaVrL).** Growth in metal comes from other people's audiences sharing you. Findings with sources: Loudwire 2.11M YouTube subscribers from steady list/countdown videos about famous bands (us.youtubers.me/loudwire); Nik Nocturnal 600k+ from fair reaction videos, labels now send reactors music (rocksins.com, 2022); Metal Injection built trust by going to 4-5 shows a week and covering big bands to afford small ones (urm.academy podcast 314); premieres: band sends an unlisted YouTube link, a color photo 1000px+ and a ~100-word quote, 24h exclusive, promote the premiere page (metalsucks.net 12 tips); Instagram Collab posts show on both profiles and both followers' feeds (help.instagram.com); Full Metal Jackie: Instagram most undervalued for metal, YouTube the "quiet heavyweight" (barrettmedia.com, Dec 2025). Tests to run: (1) every post about one band goes out as an Instagram Collab invite to that band (number: Instagram reach on Collab vs non-Collab band posts, check Jan 10, 2027); (2) offer free "First listen on HeavyMusix" premieres to small bands in band notes once a band engages (number: premiere page visitors and the band's shares, check Jan 17, 2027). Never copy: charging bands to submit, snark about popular bands, covers, off-topic clickbait.
- **Dec 27, 2026 (weekly decision review): famous band first on YouTube Shorts, then hold.** Dec 20-26 Shorts with a famous metal band's true moment got 1,105-2,069 views; promo, hub and "new on the radio" Shorts got 1-206. Site: 140 visitors, 5 play taps, 0.0 listening hours, 0 sign-up taps. Weakest step: Short viewer to listening. Every number already has one running test (checks Dec 28-Jan 10), so no second change this week. Fixed: a used-up YouTube allowance had wiped every Short's numbers from social.json; social_stats.py now keeps the last good read.
- **Dec 27, 2026 (weekly back office): the week in numbers.** Fans 22 -> 33 (YouTube subscribers 5 -> 13, Instagram 17 -> 20; email 2 -> 0 only because the owner's test addresses came off). YouTube views 1,328 -> 9,733; the 24/7 playlist gained about 71 views on Dec 27. Last 14 days per post: Instagram 80 views, Threads 10, Facebook 3; news/story posts 31, promos 15, shows 13, history 8, tips 3. Site: 140 visitors in 7 days, 0 sign-up taps, 0 listening hours. **For the social manager:** Instagram gets the best true band story every day, promos are the first slot to swap. **For the site manager:** visits are not turning into email fans (0 of 140); newsletter.html had 4 visitors on Dec 26 and none tapped, so that page's ask is the weakest step. **Change made:** YouTube Shorts descriptions now open with the one-tap 24/7 playlist (Play), the site second. Number: youtube_radio_views per day (about 71), check Jan 10.
- **Dec 27, 2026 (growth): on Facebook, video or photo, never a bare link.** Since the Page went live (Dec 26) Reels got 8-128 views and all 5 link posts got 0. Socialinsider's 2026 benchmarks agree: small Pages average 60 views on image posts, 20 on links (socialinsider.io/blog/facebook-benchmarks). autopost.py now posts a photo card when a slot has no video; check Jan 3.
- **Dec 27, 2026: look at frame 0 of a new video look before it posts.** The new quiet-black look drew its divider through the big hook for the first second ("Trivium" looked crossed out). Fixed in make_reel.py; any later change to the video look renders one and checks frames 0, 1 and 9 s.
- **Dec 27, 2026 (outreach auditor): media notes, 24 sent, 0 real replies, 2 bounced.** Every subject so far was a generic offer ("Free list of every Arizona metal show, for your readers"). One change: from Dec 28, every other media note leads its subject with the outlet's city and its biggest checked show ("Meshuggah, Nile and 8 more Baltimore metal shows, free list"); the rest keep the old style, logged as "subject_style": "show" or "offer" in media_outreach.json. Number: replies and links per 10 notes, check Jan 18 (editors are back from Jan 11; the holiday week can't judge). Early sign for bands: both band shares (Savage Lands, Bloodstain) came from bands reached at their own address (2 of 13), 0 of 6 via label or management so far; compare at 20 each before changing the order.
- **Dec 27, 2026 (auditor): posting more does not cut reach on Instagram.** Buffer's study of 2.1 million feed posts (102K accounts) found reach per post about 24% higher at 10+ posts a week than at 1-2, and follower growth highest at 10+; gains shrink as volume rises, and quality still decides. So keep Instagram at 2 a day (14 a week) and spend effort on hooks, not on cutting back; the spam risk is repeats, which the health check now catches (same post within 3 days). Source: buffer.com/resources/how-often-to-post-on-instagram. Number: Instagram reach per post, check Jan 10.
- **Dec 27, 2026: how people listen now, and what makes them press play (Heavy: "Also on web. How people are listening and what makes them do it"). Research, with sources:**
  - **YouTube is the No. 1 discovery place (52% name it in their top three), then streaming apps (40%), then TikTok (37%)** (MIDiA Research, 10,000 people, Sep 2025). That matches us: the 24/7 YouTube playlist (4,740 views) beats the site. Keep YouTube first.
  - **A snippet seldom makes a listener; hearing the whole song does.** Almost half never stream a song they heard on social, and only 26% of people who follow an artist from TikTok listen to more. Of people who discover in a streaming app, 74% go on to stream more (MIDiA). So a post's job is one tap to the full song or playlist, not more clips. Number: youtube_radio_views.
  - **People who listen more find music through recommendations (59%), social and blogs (52%), friends and family (48%), radio (43%)** (YouGov, US, 2026). Friends are a top-3 door: the "share" ask (send it to a MetalHead) is worth testing hard. Number: song_shares.
  - **Metal fans are the most loyal listeners on Spotify** (Spotify data, Louder and Metal Injection): once they find a band they stay. A famous band gets the first tap; staying comes from more of the same band. The famous-band posts link to that band's songs, not just the home page.
  - **People press play for a reason in their day: gym, drive, work, mood.** A playlist named for the moment (January gym month, the drive home, Friday night) gives them that reason; our gym playlist (show/gym.json) is the first. Test one moment playlist at a time.
  - Sources: midiaresearch.com/blog/new-midia-research-data-shows-why-virality-is-not-building-fandom; yougov.com/en-us/articles/55506; loudersound.com/news/metal-fans-most-loyal-say-spotify. The daily growth task and the auditors add to this every week (how people listen, what makes them press play) and turn each finding into one test.
- **Dec 27, 2026: Heavy: "We need clicks emails listeners." Every robot that posts, emails or edits a page works to these three numbers first, in this order of where people already are:**
  - **Listeners live on YouTube, not the site** (24/7 playlist 4,740 views vs 0 site listening hours, Dec 26). Every post's one ask is "press Play": the YouTube 24/7 playlist where a link is clickable (YouTube long videos and descriptions, Bluesky, Threads, Facebook link comments), heavymusix.com where it isn't. Number: youtube_radio_views per day (from about 4,740 total; check Jan 10).
  - **Clicks come from famous-band moments** (Instagram: Bloodstain/Entombed 432 views, Iron Maiden x3 about 125; news average 23, promos 19, history 6, tips 2). Mornings and evenings lead with a famous band and a fact people share. Number: visitors from utm_source social per day (from 0-5; check Jan 10).
  - **Emails: 0 sign-ups in 7 days from 136 visitors.** The Join box works (tested Dec 27, 390px and 1280px: opens, email field shows). The ask is missing, not the box: the evening post's ask is the Tuesday email with its one real reason ("shows near you" for show posts, "the week in 2 minutes" for news), never on the same post as the Play ask. Number: signup_clicks per day (from 0; check Jan 10).
  - **Waiting on Heavy's 2 minutes:** the YouTube Shorts "related video" link to the radio (reminder set for Dec 27 evening); it puts a tappable Play under every Short.
- **Links: one job per post (Heavy asked, Dec 26, 2026).** A band story links to that band's page (Play is on top); a news post to the story;
  a shows post to the shows page; an email post to the sign-up. Never a pile of links in one post. Where links can't be tapped
  (Instagram, TikTok, YouTube Shorts) use words people can type: heavymusix.com, and **heavymusix.com/join** for the email.
- **Count listening in both places (Dec 26, 2026):** our site AND the YouTube 24/7 playlist (youtube_radio_views in scorecard.json). Lesson from the day the radio was missing from our YouTube page while a robot said "done": open the real page and look. Spotify: not now (needs a paid app owner; plays there don't reach our site or email).
- **Being found on Google (Dec 26, 2026).** A search for site:heavymusix.com showed about 11 of our 620 pages: no band page and
  no city show page. Causes: the page list dated 436 pages "today" every day (Google ignores dates it can't trust), Bands and
  News had no plain links, city titles had no year, city pages never went to Bing. All fixed (site_log). Google takes days to
  weeks. **Check Jan 9 and Jan 23:** search site:heavymusix.com, site:heavymusix.com/bands/ and /metal-shows/ and write
  the counts here. A new kind of page always gets a plain link from another page and an entry in the page list.

Dec 26, 2026 (Heavy: "Why are we not posting more"): **a third Short, only for a famous band.** The 1:41 PM post also goes to YouTube when today has a famous band's moment the other two posts don't use (automatic; a hand-written afternoon queue entry opts in with `"third_short": true`). No filler Shorts: more posts only when the band's name can carry them. Lead with the name plus a surprising fact, never a bare year. Check Jan 9, 2027.
**No anniversary? Tell a true story.** A famous band's surprising true story (two sources) works any day, so never let an evening fall back to a promo. Keep 7 days of evenings and at least 3 afternoons a week filled in queue.json (Dec 27-Jan 2 done Dec 26; Jan 3 on is next). Good shape: name, then the twist in under 45 letters.

Dec 24, 2026 (Heavy: "That's the first goal. Adjust plan to get there"): **FIRST GOAL: 100 radio listening hours a week, held for a month.** It unlocks the rest (our own licensed stream, Radio Show sponsors, label later; Road to Launch, "First goal"). Until we reach it, every robot works for this one number:
- **One ask: press Play.** Every post, Short, caption, band note and the fan email ends on listening ("Hear <band> free, 24/7, on HeavyMusix Radio"), linking the band's page (it has a Listen box) or the home page. Follow and email asks come second, never instead.
- **Measure it right:** from Dec 25 the radio counts every 5 minutes of listening (radio.js v101, `listen-5min/<n>`), so short listens show up; before that only full half hours counted. Read `listening_hours` in visitors.json daily; the weekly report shows the 7-day total against the goal.
- **The 90-day plan** (Dec 24, 2026; research and partner list: https://claude.ai/artifact/G3SDZG2gwGFbCP1yguNKjk): January = band shares (every band that answers is asked to share its page with a tag) and every Short links to the band's page and the weekly Radio Show video; February = the local scene (email the busiest Arizona clubs their listings page and ask them to share it; media outreach adds metal podcasts, zines and ASU/UA/NAU college radio); March = keep what moved the number. Free swaps (shares, listings, links) are ours to run; money, contracts and offers are Heavy's.
- **Steps on the way:** 10 hours a week, then 25, 50, 100. Name the step we're on in every daily report.
- **Share ask, once a week (Heavy, Dec 24, 2026: "Share with your friends MetalHeads"):** the one exception to "one ask". Each week the strongest known-band song clip (Short or Reel) ends with "Send this to a MetalHead friend who needs it 🤘" instead of the Play line (sends between friends are one of Instagram's biggest reach signals). Never "tag a friend" (Facebook demotes tag-bait). Every Radio Show close also asks it: "Got a MetalHead buddy? Hit Share on the player and send them a song." Measure: song_shares and share-open/share-play events in visitors.json; check Jan 7, 2027.
- **Listener plan (Dec 24, 2026): "HeavyMusix: how we get listeners" doc, https://claude.ai/artifact/1jmLGAuQYgoBpNy7kNiTuS.** Sunday evenings now upload a long "This week in metal" video (scripts/yt_weekly.py) instead of a Short; its description links every band page. The daily report's "Heavy, 2 minutes" line gives him (1) the newest weekly video link to set as "Related video" on new Shorts in YouTube Studio (robots can't set it) and (2) one band-page link for an Instagram Story link sticker. Partnership ideas there (band takeover hour, label showcase, promo swaps, Wacken Metal Battle USA) wait for Heavy's yes.
- **Heavy isn't recording or going public until after Christmas (Heavy, Dec 24, 2026: "I'm not recording yet or ready for public. That's after Christmas").** No Radio Show episode, talk break, voice clip, Story or anything in his voice or with his face goes out, and the daily report doesn't ask him for any, until he says he's ready. The robots' own posts, the weekly YouTube video (no voice) and outreach about the site carry on. Then the Radio Show and band takeover hour come first.
- **Fair to bands, weekly (Heavy, Dec 24, 2026: "Add that for auto posting ideas for bands and fans know").** One afternoon post a week (Thursdays from Dec 31; Dec 28 and 29 are queued) speaks up for bands getting paid: buy merch at the show, venue merch cuts, the no-merch-cut pledges, a money tip from the new tips (merch math, tour budgets), and, once 10+ venues carry the Club info mark "Merch: Bands keep 100% of their merch", a fair-venue shout-out naming them. Facts on two sources, our own words, no artist quotes, never shaming a named venue. Fans: "buy the shirt"; bands: link the tips (series.html). Measure shares and comments vs other afternoons; check Jan 14, 2027.
- **Never pay or reward for listening or views** (no points, prizes or giveaways tied to plays): YouTube's fake engagement policy bans content that exists to reward people for views, and the radio plays through YouTube. Giveaways wait for our own stream, real merch and attorney-approved rules.
- **Check Jan 7, 2027:** if listening hours stay under 10 a week by Jan 7, 2027 while visitors grow, the problem is the site's path to Play: say so in the daily report (design changes are Heavy's call under the freeze; the Dec 24 ideas in social/design_ideas.json).

Dec 23, 2026 (Heavy: "Keep learning how to get people attention and get them to listen and sign up. Adjust and add to improve all the time on posting and forums"; "always learning and adjusting so we master this"):
- **The learning loop, every day:** read the numbers -> name ONE thing that worked and ONE that didn't -> change one thing -> write it in growth_log.json with the number to check and the date to check it -> on that date keep it, fix it or undo it. No change without a number. The weekly growth deep dive (Wednesdays) does the outside research.
- **Results come before tasks.** First thing every run: read any open GitHub issue titled "Results problem" (gh issue list) and fix its cause before anything else. "The robots ran" is not a result; people listening and signing up is. Never report a zero without saying what you tested and what you did about it.

## When a band answers us, above all a big name or a popular band (owner, Dec 23, 2026: "add this process if other big names come around or popular bands")

First run: Savage Lands (Megadeth drummer Dirk Verbeuren's band), Dec 23, 2026. Check how it did on Jan 2, 2027 (growth_log.json) and adjust this list.
1. **Answer the same day,** in our email template, signed Heavy: point them to their HeavyMusix band page (it's about them, and the radio is one tap away) and ask them to tag @heavymusix so we can share it back. No promises of coverage, no deals. If they ask anything beyond "what should we share?", it goes to Heavy under "Needs you".
2. **Fill their page:** one song looks thin. Ask Heavy in the daily report whether to add the band's most-played songs. Robots never add songs to the radio on their own. On his word, run "Owner: add band's top songs" (rotator/owner_add.py: dry run first, then apply; one version of each song), then the "Radio Show" workflow so the band page updates.
3. **Check their official Instagram** on two sources (their own site plus their label or another) and set `ig` + `ig_ok` in show/bands.json, so posts tag them and offer a collab.
4. **One clip, the biggest name first:** lead with the name people know (for Savage Lands, "Megadeth's drummer's band"), then the band, then the hook. Use the next free MORNING slot (it reaches Instagram, where the collab is); never bump a post tied to an anniversary. Our licensed video music only: their recording needs written OK from whoever owns it (often the label), and that is Heavy's call.
5. **A second angle on an EVENING slot** within a few days, so it also goes out as a YouTube Short (our strongest platform).
6. **Tell them once it's live, never before:** one short email with the links and the collab note (a one-time scheduled check that sends only if the post really went up). No second email for the second post.
6a. **Who does the share-back (Dec 27, 2026, Heavy: "Let's do what will work"):** the daily "HeavyMusix follow list and share-back" task owns it: it logs every share or tag in social/follow_list.json "shared_us" and queues ONE thank-you post tagging them. Nobody else queues a second thank-you for the same share (check "shared_us" first). The story reshare below stays a quick optional tap for Heavy.
6b. **When they share us** (story mention lands in @heavymusix's Instagram DMs): put it at the top of Heavy's report under "Your actions": reshare it (Add to your story, their own song on it if Instagram offers it, plus our own Link sticker to their heavymusix.com band page, because the band's link sticker usually can't be tapped in a reshare), send a one-line thank-you in that chat, follow them if we don't (and once they've shared us, the next message softly asks for a follow back: "a follow for @heavymusix would mean a lot"; never in a first note, which asks only for a share and a tag; Heavy, Dec 23, 2026: "We should ask for that too ... When more happens"), and add the story to the "Bands" Highlight on our profile so the proof stays (Savage Lands, Dec 23, 2026, was the first). Robots can't do these; Heavy does them in the app.
7. Log it in growth_log.json with the check date: post views vs. our usual, collab accepted?, band page visitors and plays.

## Forums (Dec 23, 2026)

Robots never post, comment, vote or sign up on forums, groups or Reddit. Claude finds the thread and writes the words; Heavy reads it, changes it to sound like him, and posts it himself from u/HeavyMusix or his own account. Never pretend not to own the site: when HeavyMusix comes up, say "my site" or "I run it".

**Forum pack, in every daily report (right after the band notes): "Forums, 5 minutes", at most 2 items:**
1. One helpful or fun reply with NO link and no mention of HeavyMusix, on a live metal discussion: name the community, the thread or topic, and a 1-3 sentence starter.
2. Only when there's a real fit, one share with a link, in a place whose own rules allow it that day. At most 1 in 10 of everything he posts, never the same text in two places, never two communities the same day.
Before anything goes in the pack, check that community's rules again; if they can't be read, say so and give item 1 only. If a post gets removed or a mod complains, stop there and log it.

Where (what search showed Dec 23, 2026; check rules live before each use):
- r/phoenix: its weekly events thread welcomes sharing local music and small businesses. Best use: the week's checked Arizona metal shows, with the Arizona shows page. Only in weeks we have real shows.
- Metal Threads (Threads community, about 63.5K members; @heavymusix joined Dec 23, 2026): busy talk threads (a "best of 2026" post had 68 replies) and "The band that got me into metal" cards. Take part as a fan: real picks, no links; Threads users barely click anyway.
- r/MetalForTheMasses (discussion and favorites) and r/Metal (weekly recommendation threads): take part, no links.
- r/MetalAsylum: self-promotion rules are mainly for bands; it has a monthly promotion thread with looser rules.
- r/listentothis and r/Music: no self-promotion. Never post HeavyMusix there.
- r/HeavyMusix (ours): post freely, but an empty room doesn't grow by itself; don't spend effort there yet.
- Older boards (Metal Storm, Metal Music Archives, MetalForum, Hard Rock Forums): real metalheads, small. One introduction post each where they have an introductions section, once Heavy has time.
- Station directories: need a direct audio stream. Ours plays through YouTube, so we don't qualify until we have our own licensed stream. Don't submit.
Track it: every shared link carries ?ref=<place> (r-phoenix and so on), so visitors.json shows which places send people. After 10 posts, keep the 2 best places and drop the rest.
Sent so far: none (no ?ref= visits in visitors.json as of Dec 23, 2026; nothing posted yet).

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
- **One ask per video, the same everywhere:** the end card shows "All your metal. One place." + heavymusix.com + "TAP OUR NAME in the bottom left corner" with an arrow to that corner (Dec 29, 2026: Heavy tapped the words in the picture and it paused; never drop WHERE to tap: tapping the video only pauses it, Heavy, Dec 23 and 29; before that "Tap our name to listen free", Dec 26, 2026: our YouTube page now has the radio near the top; before that "Tap our name, then the link", Dec 23, 2026; was "Free metal radio 24/7"). Pin a comment with the link on each Short.
- **Spend effort where views are:** Facebook (0.3 views/post) and Threads (5.5) get the same clip with no extra work; no hand-written queue posts for them until they show life. Effort goes to YouTube and Instagram Reels.
- **Promo:** V9 (Dec 19) is the only promo. Make the next one in the history style (a famous moment first, then "hear it free 24/7 on HeavyMusix"), not a site-features promo, which got 5-30 views.
- **Judge on Jan 6, 2027:** YouTube views per Short (target: median over 100), subscribers (target: 25+), site visitors from YouTube/Facebook (utm), radio listening hours (target: above 0), email sign-ups.

Dec 21, 2026 (first numbers, folded Dec 23; still true):
- History beats promos everywhere; real people (Heavy's Meet & Greet photo) beat robot cards: ask Heavy for one real photo or 10-second clip a week.
- Facebook sends visitors through real people's shares even with tiny reach: keep the site link (first comment) on every Facebook post.
- Fan questions run Wed/Fri/Sun afternoons instead of promos; the email form sits on newsletter.html and on every story/band/history page.

Research, Dec 21, 2026 (what works for small publishers, newsletters and creators in 2025-26; ranked; do in order):
1. YouTube: Shorts links are NOT clickable (YouTube removed them, Aug 2023). An @name in the description, uploaded by our robots, is plain text too (tested Dec 29, 2026). Routes that work: the channel link next to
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
- Threads, Facebook, Bluesky (and Discord once it opens): 6 a day since Dec 26, 2026 (Heavy: "why are you not just blasting every few hours? Sending site promos on rotations"): 8:41 AM news, 11:41 site promo (7 in rotation, each one specific reason), 1:41 PM afternoon post, 3:41 a band to press play on, 5:41 famous-band story, 8:41 fan question or a second promo. Check Jan 9, 2027: total visitors from Threads, Facebook and Bluesky a day, not views per post. If total visitors don't rise, go back to 3.
- Instagram: 2 a day (morning and evening), plus the collab invite on Reels. More feed posts a day cut reach per post there.
- YouTube Shorts: morning and evening videos, plus a third at 1:41 PM when it leads with a famous band. TikTok: 1-2 a day through Buffer's free plan (Heavy connected it Dec 26, 2026; 10 posts can wait at once). 10 stories are scheduled Dec 26 to Jan 2. The "TikTok refill (Buffer)" task tops it up Wed and Sat at 2:26 PM and reads the results. Only TikTok is in Buffer; everything else posts from our own robots, so nothing goes out twice.
- **TikTok reading, Dec 26, 2026 (2:26 PM):** too little data to pick a winner. The only 4 sent posts (from Dec 19-20, before the Buffer plan) all show 0 views, 0 likes, 1 comment in total. TikTok also reports 2.42 minutes watched at 18 seconds each on the first one (about 8 plays), so its "0 views" may not be a full count. Nothing scheduled through Buffer has gone out yet; the first is Lars Ulrich, today 5:41 PM. All 10 free slots are full through Jan 2, no errors, no repeats. **Check Wed Dec 30:** if posts from Dec 26 on still show 0 views after 2 days, the account is the likely problem, not the videos.
- **TikTok reading, Dec 30, 2026 (2:30 PM):** the 4 posts sent Dec 26-29 have 3 views in total: Lars Ulrich 0 (after 4 days), Judas Priest cutlery 1, Lemmy 1, Cozy Powell 1; watched 1.2 to 3.5 seconds; 0 likes, comments or shares. Slayer went out today, no numbers yet. The same kind of story gets hundreds to thousands of views on YouTube Shorts, so the likely problem is the account (TikTok is not showing it to people), not the videos. No winning band or hook can be named, and no rock post has gone out yet, so metal and rock can't be compared. Check Sat Jan 2: ZZ Top is the first rock one, and the posts now use the current look.
- **TikTok line-up, Dec 30 to Jan 5 (10 of 10 slots, 7 metal, 3 rock):** Iron Maiden 747, ZZ Top tour (rock), Anthrax Scott Ian, Megadeth Grammy, Dio horns, Heart and Halestorm (rock), Metallica Antarctica, Black Sabbath 12 hours, Def Leppard tour (rock), Judas Priest tribute singer. The 4 clips left from Dec 26 were remade in the current look. **How to upload from the cloud:** upload_client_file is refused and uploads.buffer.com is blocked; push the clip to social/cards/<date>-tiktok-<name>.mp4 (removed after 7 days) and give upload_asset its raw.githubusercontent.com link.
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
