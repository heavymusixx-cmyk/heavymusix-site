/*
  HEAVYMUSIX: BAND SURVIVAL KIT TIPS
  Three tips a day (change at midnight Arizona time; owner, Nov 30, 2026), shown on series.html and the home page.
  Each tip: id (never reused), cat, title, text (HeavyMusix's own words), src (only when the tip states a fact), added (YYYY-MM-DD).
  Categories: save, make, protect, shows, tour, run.

  QUALITY GATE (owner, Nov 30, 2026: tips must be useful, efficient and smart). Every tip, including the weekly robot's, must pass ALL of these or it stays out:
   1. Useful: a band can act on it this week. No vague "work hard" advice.
   2. Efficient: it saves the band money or time, makes money, or prevents a real loss.
   3. Smart: every fact, number, rule or deadline is confirmed on two independent sources (pages copying each other count as one) and listed in src. No guessing.
   4. Safe: general education, never legal or tax advice for a specific situation; contracts and taxes point to a pro. No genre labels, no paid placement, no AI music.
   5. New: not a repeat or near-repeat of an existing tip.
  New tips go at the END of the list so the daily order never jumps.
*/
var TIP_CATS = {
  save:    "Save money",
  make:    "Make money",
  protect: "Protect your band",
  shows:   "Booking and shows",
  tour:    "Touring and gear",
  run:     "Running the band"
};

var TIPS = [
  {id:"s1", cat:"save", added:"2026-11-30", title:"Get studio-ready before the clock starts",
   text:"Studio hours are where the money goes. Rehearse every song to a click and record rough demos at home first, and fix the arrangements there. Put fresh strings and drum heads on the day before, not on the studio's time."},
  {id:"m1", cat:"make", added:"2026-11-30", title:"Drop merch on Bandcamp Fridays",
   text:"On Bandcamp Fridays, Bandcamp waives its share of sales, so more of every dollar reaches the band. On a normal day it keeps 15% of digital sales (10% once you pass $5,000 in sales) and 10% of physical items, plus payment fees. Save new shirts, preorders and bundles for those Fridays.",
   src:"Bandcamp help center, Billboard"},
  {id:"p1", cat:"protect", added:"2026-11-30", title:"Fill out a split sheet the day you write the song",
   text:"A split sheet is one page that says who wrote the song and what percentage each writer owns, signed by everyone in the room. Do it while everyone agrees and remembers. Years later, when the song finally earns money or a member leaves, that page ends the argument before it starts."},
  {id:"b1", cat:"shows", added:"2026-11-30", title:"Know your deal before you load in",
   text:"Shows usually pay one of three ways: a guarantee (a set amount), a door deal (a share of ticket money) or a versus deal (the guarantee or a share of the door, whichever is bigger). Get the deal, set time and set length in writing. An email counts. \"We'll take care of you\" is not a deal."},
  {id:"t1", cat:"tour", added:"2026-11-30", title:"Photograph every piece of gear with its serial number",
   text:"Make a list of every instrument, amp, pedal and mic, with serial numbers and photos, and keep it in your band's shared folder. If gear gets stolen, you can hand the police and pawn shops proof in minutes, and an insurance claim needs it anyway."},
  {id:"r1", cat:"run", added:"2026-11-30", title:"Give every member a job",
   text:"Bands stall when everyone thinks someone else is handling it. Assign owners: booking, money, merch, socials, gear and van. One person owns each job and reports at the band meeting. It spreads the work and makes it obvious when something is falling through."},

  {id:"s2", cat:"save", added:"2026-11-30", title:"Split a rehearsal room with another band",
   text:"Sharing a room with a band that practices on different nights can cut your rent a lot. Put the schedule, the rent split and the rules for gear and locks in writing before anyone moves in. Lock up your own small gear like pedals, mics and cymbals."},
  {id:"m2", cat:"make", added:"2026-11-30", title:"Take cards at the merch table",
   text:"Plenty of fans don't carry cash, and \"I'll buy it online later\" usually means never. Bring a phone card reader and a printed QR code to your store, and post clear prices big enough to read in a dark club. Card fees cost less than the sales you lose without them."},
  {id:"p2", cat:"protect", added:"2026-11-30", title:"Put the band agreement in writing",
   text:"Write down who owns the band name, the logo, the shared gear and the band fund, how money gets split, and what happens if someone quits or gets kicked out. Every member signs it. It feels awkward now, but it's far worse to sort out in the middle of a breakup. Have a music lawyer look it over when you can."},
  {id:"b2", cat:"shows", added:"2026-11-30", title:"Advance every show",
   text:"A few days out, email the venue or promoter to confirm load-in time, set time and length, shared gear, the merch split, parking and the guest list. Bands that advance their shows get fewer surprises, and promoters remember who made their night easy."},
  {id:"t2", cat:"tour", added:"2026-11-30", title:"Never leave gear visible in the van overnight",
   text:"Gear theft from band vans is one of the most common ways tours fall apart. Take the expensive gear into the hotel or house, park under lights where you can see the van, and cover or lock whatever stays. A cheap tracker hidden in a road case is worth it."},
  {id:"r2", cat:"run", added:"2026-11-30", title:"Open a separate band bank account",
   text:"Never run band money through someone's personal account. A separate account keeps show pay, merch money and expenses clean, makes splits easy to prove, and saves you a headache at tax time. Two members can sign off on big spends."},

  {id:"s3", cat:"save", added:"2026-11-30", title:"Track every expense from day one",
   text:"Snap a photo of every receipt (strings, gas, rehearsal rent, printing, studio) and log it in one shared spreadsheet the same day. Write-offs you can't prove are write-offs you don't get. Ask a tax pro what counts for your band and where you live."},
  {id:"m3", cat:"make", added:"2026-11-30", title:"Pitch your song on Spotify at least 7 days early",
   text:"In Spotify for Artists you can pitch one upcoming, unreleased song to Spotify's playlist editors. If you pitch at least 7 days before release day, Spotify adds that song to your followers' Release Radar. Pitching doesn't guarantee an editorial playlist, but skipping it throws away free reach.",
   src:"Spotify for Artists support (Pitching music; Getting music on Release Radar)"},
  {id:"p3", cat:"protect", added:"2026-11-30", title:"Search your band name before you print anything",
   text:"Before you put a name on shirts, a logo or a release, search it on the streaming services, on social media and in the USPTO trademark search (or your country's trademark office). Finding another band with your name after the merch is printed is the expensive way to learn."},
  {id:"b3", cat:"shows", added:"2026-11-30", title:"Ask about the merch cut before you sign",
   text:"Some venues take a percentage of merch sold in the building, and some have their own people sell it. Ask before you confirm the show, not at the table. Then price your merch so you still make money after the cut."},
  {id:"t3", cat:"tour", added:"2026-11-30", title:"Check the van before you leave, not on the shoulder",
   text:"Tires, oil, brakes, wipers, lights and a working spare, checked before the first drive. One breakdown can wipe out a tour's profit with tow bills, a missed show and a lost guarantee. Keep a jump starter and a basic tool kit in the van."},
  {id:"r3", cat:"run", added:"2026-11-30", title:"Put everything on one shared band calendar",
   text:"Shows, rehearsals, studio days, release dates and who's out of town all go on one calendar everyone can see on their phone. Most double-bookings and \"I didn't know\" fights disappear the week you start."},

  {id:"s4", cat:"save", added:"2026-11-30", title:"Buy used gear the smart way",
   text:"Used gear can save a lot of money. Meet in a public place, play it through an amp before you pay, and check the serial number online for stolen-gear reports when you can. Ask the seller for a receipt or a written bill of sale with their name and the serial number on it."},
  {id:"m4", cat:"make", added:"2026-11-30", title:"Collect fan emails at every show",
   text:"Followers on an app belong to the app, and an algorithm change can bury your posts overnight. An email list belongs to you. Put a QR code on the merch table and a sign-up sheet by the stage, and send fans something worth opening: new music, show dates, first dibs on merch."},
  {id:"p4", cat:"protect", added:"2026-11-30", title:"Register your copyrights, and on time",
   text:"Your song is copyrighted the moment it's recorded or written down. In the US, though, you generally have to register it with the Copyright Office before you can sue someone for stealing it. To be able to claim statutory damages and attorney's fees, register before the infringement starts or within 3 months of release.",
   src:"US Copyright Act, 17 U.S.C. sections 411 and 412; Authors Guild"},
  {id:"b4", cat:"shows", added:"2026-11-30", title:"Settle up before you leave the venue",
   text:"At the end of the night, find the person paying you, ask to see the count if you're on a door deal, and get paid before you load out. Write down the numbers and who paid you. Chasing money by email a week later rarely works."},
  {id:"t4", cat:"tour", added:"2026-11-30", title:"Set a daily tour budget",
   text:"Work out gas, food and a place to sleep per day before you leave, and keep a band float for it. A buy-on, an expensive hotel or a long drive will blow the budget, and you want to know that before you agree to it, not after."},
  {id:"r4", cat:"run", added:"2026-11-30", title:"Hold a short weekly band meeting",
   text:"Fifteen minutes, same time every week, with a short list: money, upcoming shows, releases, and who's doing what before next week. Decisions made at practice between songs get forgotten. Decisions written down at a meeting get done."},

  {id:"s5", cat:"save", added:"2026-11-30", title:"Share gear on multi-band bills",
   text:"When several bands play the same night, ask the promoter and the other bands about sharing a drum kit and bass rig. It means less to haul, faster changeovers and fewer trips. Agree ahead of time who brings what and what's off limits, like snares, cymbals and pedals."},
  {id:"m5", cat:"make", added:"2026-11-30", title:"Spotify only pays once a track hits 1,000 streams a year",
   text:"Since April 2024, a track has to reach at least 1,000 streams in the past 12 months (plus a minimum number of different listeners) before Spotify pays recorded royalties on it. Push your strongest songs hard instead of spreading thin across a dozen tracks nobody finds.",
   src:"Spotify for Artists support (Track monetization eligibility), Spotify newsroom"},
  {id:"p5", cat:"protect", added:"2026-11-30", title:"Give every recording its own ISRC",
   text:"An ISRC is a 12-character code that identifies one recording, and every version needs its own: a radio edit, a live take or a remix each gets a new one. Streaming services and royalty groups use it to count plays and pay the right people. Most distributors assign ISRCs for you, so check before release and keep a list.",
   src:"IFPI, US ISRC agency (usisrc.org)"},
  {id:"b5", cat:"shows", added:"2026-11-30", title:"Think hard before pay-to-play",
   text:"Some shows ask bands to buy tickets up front or presell a quota, and make the band pay what's left unsold. Ask exactly what you get for it: the slot, the crowd, the pay. If the band takes all the risk and gets none of the reward, it's not an opportunity."},
  {id:"t5", cat:"tour", added:"2026-11-30", title:"Pack a show survival kit",
   text:"Spare cables, strings, picks, sticks, a drum key, batteries, fuses, gaffer tape, a multi-tool and a power strip, all in one labeled case that never leaves the van. The show where something breaks is the one that matters."},
  {id:"r5", cat:"run", added:"2026-11-30", title:"Get a band email and a domain",
   text:"A band email at your own domain looks professional to bookers and press, and it stays with the band if a member leaves. Forward it to whoever handles booking. Keep the logins in a password manager the band can share."},

  {id:"s6", cat:"save", added:"2026-11-30", title:"Print merch in smart runs",
   text:"Don't tie up the band's cash in boxes of shirts in sizes nobody buys. Track what sells at every show by design and size, reorder your best sellers, and test new designs in small runs first. Cash sitting in boxes can't pay for gas or studio time."},
  {id:"m6", cat:"make", added:"2026-11-30", title:"Sell bundles, not just single items",
   text:"Pair a shirt with a CD or a download code, or two items with a sticker, at a price slightly under buying them separately. Bundles raise the average sale, move slower items, and make a fan feel like they got a deal."},
  {id:"p6", cat:"protect", added:"2026-11-30", title:"Covers need the right license",
   text:"Playing a cover live is usually covered by the venue's licenses. Releasing one is different. Mark it as a cover and credit the original writers. In the US, downloads and physical copies need a mechanical license, which many distributors can arrange, while streaming services pay the songwriters themselves. A music video of a cover needs separate permission.",
   src:"CD Baby support, Songtrust, US Copyright Act section 115"},
  {id:"b6", cat:"shows", added:"2026-11-30", title:"Write booking emails people actually read",
   text:"Keep it short: band name, hometown, the date you want, how many people you can realistically bring, links to your two or three best songs, and one live video. Bookers get piles of emails. The short, clear ones get answers."},
  {id:"t6", cat:"tour", added:"2026-11-30", title:"Count merch before and after every show",
   text:"Count every item by design and size when you set up and again when you pack up. The difference has to match the money. It catches mistakes and theft, and it shows you exactly what to reorder before you run out of your best seller."},
  {id:"r6", cat:"run", added:"2026-11-30", title:"Keep one shared folder with everything",
   text:"Logo files, high-res photos, a short and a long bio, your stage plot, input list, lyrics, signed agreements and the gear list, all in one cloud folder. When a promoter or blog asks for something, you can send it in two minutes instead of two days."},

  {id:"s7", cat:"save", added:"2026-11-30", title:"Know what every platform takes",
   text:"Distributors charge in different ways: a yearly fee, a fee per release, or a percentage of your earnings. The cheapest one depends on how often you release and how much you earn. Read the fee page before signing up, and read it again every year."},
  {id:"m7", cat:"make", added:"2026-11-30", title:"Join a PRO and The MLC",
   text:"Songwriting money doesn't find you on its own. Join a performing rights organization (ASCAP or BMI in the US, PRS in the UK, GEMA in Germany) and register every song with its writers and splits. In the US, also register with The MLC to collect streaming mechanical royalties. Keep names and splits identical everywhere.",
   src:"The MLC, Hypebot"},
  {id:"p7", cat:"protect", added:"2026-11-30", title:"Get your logo ownership in writing",
   text:"When an artist designs your logo or album art, the artist usually owns the copyright unless it's transferred to you in writing. Get a signed agreement that says the band owns the design and can use it on merch forever. Do it before you print the first shirt."},
  {id:"b7", cat:"shows", added:"2026-11-30", title:"Build a one-page EPK",
   text:"An EPK (electronic press kit) is the band's resume: a short bio, two or three songs, a live video, good photos, past shows, your socials and one contact email. Put it on one web page so you can send a single link to every booker and blog."},
  {id:"t7", cat:"tour", added:"2026-11-30", title:"Get a real phone number for every show",
   text:"Before tour, collect a day-of phone number for every venue or promoter, not just an email. When you're lost, late or the van breaks down two hours out, an inbox nobody checks on show day won't help you."},
  {id:"r7", cat:"run", added:"2026-11-30", title:"Have a stage plot and input list ready",
   text:"A stage plot is a simple drawing of where everyone stands and what gear goes where. The input list shows every mic and line the sound engineer needs to plug in. Send both when you advance the show. Sound checks go faster and you sound better."},

  {id:"s8", cat:"save", added:"2026-11-30", title:"Route tours to keep drives short",
   text:"Gas and places to sleep eat most tour budgets. Book the strongest dates first, then fill the days between them with towns close together instead of zigzagging. Ask promoters and other bands about places to stay. A floor and a shower beat a hotel bill."},
  {id:"m8", cat:"make", added:"2026-11-30", title:"Register with SoundExchange for digital radio",
   text:"In the US, internet and satellite radio pay royalties to the people who own and perform the recording, and SoundExchange collects them. If your band owns its recordings, register as both the artist and the rights owner, or that money can sit unclaimed.",
   src:"SoundExchange, Hypebot"},
  {id:"p8", cat:"protect", added:"2026-11-30", title:"Clear samples before release",
   text:"Using a piece of someone else's recording, even a few seconds, usually needs permission from two owners: whoever owns the recording and whoever owns the song. Get both before release, or build the part from scratch yourself. Pulling a song after it's out costs far more."},
  {id:"b8", cat:"shows", added:"2026-11-30", title:"Track your draw",
   text:"Your draw is how many people come to see your band, and it's the first thing bookers ask about. Count it honestly at every show: ask the door person, use a promo code or a guest list. Real numbers get you better slots and better pay."},
  {id:"t8", cat:"tour", added:"2026-11-30", title:"Ask about insurance before tour",
   text:"Personal home or renter's policies may not cover gear used for paid work, and some venues ask bands for liability coverage. Ask an insurance agent what covers your gear, your van and your band before you go. Small costs now beat losing everything later."},
  {id:"r8", cat:"run", added:"2026-11-30", title:"Plan releases backwards from release day",
   text:"Pick the release date, then count backwards: final masters and artwork done, upload to your distributor several weeks ahead, Spotify pitch at least 7 days before, preorders and announcement before that. Rushed releases lose their best shot at playlists and press."},

  {id:"s9", cat:"save", added:"2026-11-30", title:"Record smart: track what you can at home",
   text:"Many bands save money by tracking guitars direct or demos at home, then paying a pro for drums, mixing and mastering, where a real room and ears matter most. Agree on the plan with your engineer first so your home files work in their studio."},
  {id:"m9", cat:"make", added:"2026-11-30", title:"Keep your music ready for sync",
   text:"Sync is music in shows, games, ads and trailers. If your band owns both the recording and the song, you can say yes fast, and fast is what music supervisors need. Keep clean instrumentals, a split sheet, signed band approval and contact info ready to send."},
  {id:"p9", cat:"protect", added:"2026-11-30", title:"Get permission to use photos",
   text:"The photographer usually owns the copyright to their photos, even photos of your band. Get written permission before you put a photo on merch, posters or ads, and credit the photographer where they ask. A short email agreement beats a takedown or a bill."},
  {id:"b9", cat:"shows", added:"2026-11-30", title:"Show up early, finish on time",
   text:"Be loaded in when you said you would, and get off stage on time even if the crowd wants more. Sound crews and bookers talk to each other. A reputation for being easy to work with gets you booked again."},
  {id:"t9", cat:"tour", added:"2026-11-30", title:"Check border rules months ahead",
   text:"Playing in another country can take work permits, visas or special paperwork for the band and its gear, and the rules change. Check each country's official government pages well ahead of time. Getting turned away at the border costs the show and the trip."},
  {id:"r9", cat:"run", added:"2026-11-30", title:"Claim your artist profiles",
   text:"Claim your band on Spotify for Artists, Apple Music for Artists and YouTube as soon as your first release is out. You get your stats, control of your photo and bio, and tools like Spotify pitching. Check your credits a couple of weeks after every release."},

  {id:"s10", cat:"save", added:"2026-11-30", title:"Make your own flyers and content",
   text:"Free design apps and a phone camera can cover most of what a band needs: show flyers, release posts and short live clips. Make one template in your band's colors and fonts and reuse it. Save paid designers for the logo and album art."},
  {id:"m10", cat:"make", added:"2026-11-30", title:"Give superfans a way to back you monthly",
   text:"Some fans want to do more than buy one shirt. A fan subscription or membership (Bandcamp and Patreon both offer one) lets them pay monthly for demos, early releases and behind-the-scenes posts. Even a small group of steady backers can cover rehearsal rent."},
  {id:"p10", cat:"protect", added:"2026-11-30", title:"Spot the contract red flags",
   text:"Be careful with any deal that lasts forever, grabs rights \"throughout the universe,\" takes a cut of everything you earn, gives you no way to check their math, or has no way out. Never sign the same day. Have a music lawyer read it first. It costs far less than a bad deal."},
  {id:"b10", cat:"shows", added:"2026-11-30", title:"Promote your own shows",
   text:"Never assume the venue will fill the room. Make one clean flyer with the date, venue, time and ticket link, post it more than once, tag the venue and the other bands, and personally invite people. Promoters book bands that bring a crowd."},
  {id:"t10", cat:"tour", added:"2026-11-30", title:"Build tours around anchor dates",
   text:"Lock in the best-paying or biggest shows first. Those are your anchors. Then fill in the nights between them. A tour planned around anchors pays for itself more often than one booked in calendar order."},
  {id:"r10", cat:"run", added:"2026-11-30", title:"Agree on money splits before money shows up",
   text:"Decide now how much of every payday goes into the band fund for gas, merch and recording, and how the rest gets split. Write it down and have everyone sign. Money fights start when the first real check arrives and nobody agreed on anything."},

  {id:"b11", cat:"shows", added:"2026-12-04", title:"Turn your setlist into songwriter royalties",
   text:"If the band's songwriters belong to BMI or ASCAP, report the setlist after every show, even a small bar gig. BMI Live takes shows from the past six months, ASCAP OnStage takes claims each quarter, and both pay out quarterly. It's five minutes on your phone, and skipping it leaves money nobody else will claim for you.",
   src:"BMI, ASCAP, Hypebot, MusicRow"},
  {id:"s11", cat:"save", added:"2026-12-04", title:"Get your EIN free, straight from the IRS",
   text:"An EIN is a federal tax ID number for a business. The IRS hands it out free online, usually right away when approved. Lookalike websites have charged people hundreds of dollars for the same number, so only apply at irs.gov. Ask a tax pro whether your band needs one.",
   src:"IRS, Federal Trade Commission"},
  {id:"p11", cat:"protect", added:"2026-12-04", title:"Plan a trademark filing to dodge surcharges",
   text:"A US trademark application costs $350 for each class it covers, and bands often need several: recordings (class 9), shirts and hats (class 25) and live shows (class 41). Pick your wording from the USPTO's ID Manual, because typing your own description adds $200 per class and missing information adds $100. A trademark lawyer can tell you which classes fit.",
   src:"USPTO, LegalZoom, Fish & Richardson"},
  {id:"t11", cat:"tour", added:"2026-12-04", title:"Fly with your guitar in the cabin",
   text:"On US airlines, a guitar-size instrument can ride as your carry-on if it fits in the overhead bin or under the seat and there's room when you board. Bin space is first come, first served, so board as early as you can. Print the DOT musical instrument rule and keep it in the case in case a gate agent pushes back.",
   src:"US Department of Transportation, Recording Academy (Grammy.com)"},
  {id:"m11", cat:"make", added:"2026-12-04", title:"Album or EP coming? Open a Countdown Page",
   text:"Once your band has 3,000 monthly active listeners in Spotify for Artists, a new album or EP (not a single or reissue) can get a Spotify Countdown Page. Fans pre-save it, preview the tracklist, watch short trailers and see your merch, and it lands in their library on release day. Deliver the release to your distributor early so the page has weeks to work.",
   src:"Spotify for Artists support, Syntax Creative"},
  {id:"r11", cat:"run", added:"2026-12-04", title:"Paying a sound tech? The 1099 line is now $2,000",
   text:"For payments made in 2026, a business that pays someone $2,000 or more for work, like a sound tech, fill-in player or designer, generally reports it on Form 1099-NEC by January 31. The old line was $600. Get a W-9 from anyone before you pay them, and ask a tax pro what applies to your band.",
   src:"IRS (1099-NEC instructions), Patriot Software"},
  {id:"s12", cat:"save", added:"2026-12-04", title:"Register up to 10 unreleased songs for one fee",
   text:"The US Copyright Office's group option for unpublished works covers 2 to 10 unreleased songs by the same writer or co-writers for one $85 fee, instead of $45 to $65 per song. Every song must still be unreleased, and each needs its own title and file. File before release day, and check copyright.gov for current fees first.",
   src:"US Copyright Office, Copyright Alliance, Artistrack"},
  {id:"p12", cat:"protect", added:"2026-12-04", title:"Back up your masters and stems in two places",
   text:"Keep final masters, stems, session files and artwork on at least two drives, with one copy off-site or in the cloud. Hard drives die and laptops get stolen, and re-recording an album costs far more than storage. Name files clearly by song, version and date so anyone in the band can find the right one."},

  {id:"m12", cat:"make", added:"2026-12-11", title:"YouTube fan money starts at 500 subscribers",
   text:"You don't need 1,000 subscribers to earn from fans on YouTube. With 500 subscribers, 3 public uploads in the last 90 days, and either 3,000 watch hours in a year or 3 million Shorts views in 90 days, a channel can join the Partner Program's fan tools: channel memberships, Super Thanks, Super Chat and YouTube Shopping for your own merch. Steady live clips get you there.",
   src:"YouTube Help (expanded YouTube Partner Program), YouTube Creators, TechCrunch"},
  {id:"b12", cat:"shows", added:"2026-12-11", title:"Get your shows on Spotify for free",
   text:"Spotify lists concerts on artist profiles and suggests them to nearby fans, but it pulls dates from ticketing partners, not from bands. Bandsintown is one: claim your free Bandsintown for Artists page, link your Spotify profile, and enter every date with the venue and start time. Ticket sites like Eventbrite and DICE count too. Dates listed only on Songkick don't show up.",
   src:"Spotify for Artists support (Adding concerts to Spotify), Bandsintown for Artists help"},
  {id:"t12", cat:"tour", added:"2026-12-11", title:"Spare batteries fly in your carry-on",
   text:"Flying to a show? Spare lithium batteries and power banks for pedals, wireless packs and phones must ride in your carry-on, never in checked bags or a road case in the hold. Up to 100 watt-hours each needs no airline approval. Tape the terminals or bag each one, and pull them out if your bag gets gate-checked. Getting stuck at security can cost you soundcheck.",
   src:"FAA PackSafe, TSA"},
  {id:"r12", cat:"run", added:"2026-12-11", title:"Log every mile you drive for the band",
   text:"Keep a mileage log for every band drive: date, from and to, miles and the reason (show, rehearsal, gear run). The IRS standard business rate for 2026 is 72.5 cents a mile, so in this example a 300-mile round trip to a show adds up to about $217. A log written at the time is far easier to prove later. Ask a tax pro how it applies to your band.",
   src:"IRS (Notice 2026-10), Journal of Accountancy"},
  {id:"m13", cat:"make", added:"2026-12-11", title:"Let Content ID collect when others use your songs",
   text:"When channels put your song in their YouTube videos, Content ID can claim those videos and pay your band from the ads. Most distributors offer it, but turn it on only for songs the band fully owns. Covers, library loops and samples, and anything licensed non-exclusively don't qualify, and each song can be registered through only one distributor. Breaking the rules can get you banned from the service.",
   src:"YouTube Help (Content ID eligibility), TuneCore support, Ditto Music support"},
  {id:"b13", cat:"shows", added:"2026-12-11", title:"Ask about radius clauses before booking nearby",
   text:"Some venues and promoters ask bands not to play other shows within a set distance for a set number of days around their date. Ask before you confirm, get the miles and days in writing, and check them against the band calendar. Breaking one by accident can cost you the show and the promoter's trust."},
  {id:"t13", cat:"tour", added:"2026-12-11", title:"Wear earplugs at every rehearsal and show",
   text:"Hearing damage doesn't heal, and your ears are the one piece of gear you can't replace. Hearing safety guidelines put the limit at 85 decibels averaged over 8 hours, and at 100 decibels damage can start in about 15 minutes. Rock shows run far louder. Keep musician's earplugs in your pocket and wear them at every rehearsal, soundcheck and show.",
   src:"CDC (NIOSH), NIH (NIDCD), ASHA"},
  {id:"r13", cat:"run", added:"2026-12-11", title:"Give everyone their own login",
   text:"One shared password for the band's socials, distributor and email means one phishing text can lock everyone out, and an ex-member keeps the keys. Where a service offers team access, invite each member with their own login and only the access they need. Turn on two-step verification everywhere, and remove people the day they leave the band."},
  {id:"t14", cat:"tour", added:"2026-12-11", title:"Send a day sheet the night before",
   text:"The night before each show, send the band one message with everything: leave time, drive time, load-in, soundcheck, doors, set time, the venue address and day-of contact, parking, where you're sleeping and the pay deal. Pin it in the band chat. Nobody asks the same question ten times, and nobody shows up late with the wrong time."},

  {id:"p13", cat:"protect", added:"2026-12-18", title:"Song stolen? Copyright small claims costs $100",
   text:"The US Copyright Claims Board handles infringement cases worth up to $30,000 total, without federal court. Filing costs $100 ($40 to file, $60 more if the other side doesn't opt out), and you don't need a lawyer. You do need a registration or a pending application for the song, and the other side can opt out. Talk to a music lawyer about your own case.",
   src:"Copyright Claims Board (ccb.gov), US Copyright Office, Haynes Boone"},
  {id:"s13", cat:"save", added:"2026-12-18", title:"Owe tax on band pay? Mark January 15",
   text:"If nobody withholds tax from your show pay or merch money, the IRS generally expects estimated payments once you expect to owe $1,000 or more for the year. The last payment for 2026 is due January 15, 2027, and paying short can bring a penalty even if you get a refund later. Set aside a slice of every payout, and ask a tax pro what applies to you.",
   src:"IRS (Estimated tax FAQ), Kiplinger"},
  {id:"m14", cat:"make", added:"2026-12-18", title:"Let Bandcamp fans pay more than your price",
   text:"When you price a release on Bandcamp, leave on the option that lets fans pay more if they want. Bandcamp says plenty of buyers do, which lifts your average sale without raising the price for anyone. Set a fair, simple price, then thank the fans who chip in extra in your next post.",
   src:"Bandcamp help center, Roland, Orphiq"},
  {id:"b14", cat:"shows", added:"2026-12-18", title:"Ask the sound tech for a board recording",
   text:"Before soundcheck, hand the sound tech a USB drive and ask if they can record the board mix of your set, and tip them if they do. It costs almost nothing and shows you the tempo drift, sloppy endings and weak spots to fix at rehearsal. It won't sound like a record, so use it to practice and share only the clips that hold up."},
  {id:"p14", cat:"protect", added:"2026-12-18", title:"Never pay for guaranteed streams",
   text:"Services that sell guaranteed streams or paid playlist spots break Spotify's rules. When Spotify flags fake plays, it can withhold royalties and pull your music, and it charges distributors a fee per flagged track that some pass straight to the band. Your distributor can take songs down or close your account. Spend that money on shows, merch and your email list instead.",
   src:"Spotify for Artists support, TuneCore support, SoundCloud help"},
  {id:"s14", cat:"save", added:"2026-12-18", title:"Check the library before you book a studio",
   text:"Some public libraries run recording studios that cardholders can book free or at a low rate, with good mics, interfaces and recording software. Expect limits, like a few hours a month, and bring your own drive, since files can be wiped after each session. Use those hours for demos and vocal takes, and save paid studio time for the parts that need it.",
   src:"Chattanooga Public Library, Brooklyn Public Library, Westport Library"},
  {id:"b15", cat:"shows", added:"2026-12-18", title:"Don't overplay your hometown",
   text:"If local fans can see you every weekend, they skip this one and plan to catch the next. Space out your hometown shows, play nearby towns in between, and make each local date feel like an event with a strong bill and a new song or new merch. Bookers notice when your draw grows instead of thinning out."},

  {id:"m15", cat:"make", added:"2026-12-25", title:"Know what you really keep on every shirt",
   text:"Before you set a price, add up the true cost of one shirt: the blank, the printing, screen setup spread over the run, and shipping. Then take off card fees and any venue cut. For example, a shirt that costs $9 and sells for $25 with a 20% venue cut keeps about $11 before card fees, not $16. Price from that number, not the tag."},
  {id:"b16", cat:"shows", added:"2026-12-25", title:"Book rooms that let you keep 100% of merch",
   text:"Some venues take no merch cut at all. Live Nation said in 2023 that its US clubs would stop taking a share of artists' merch sales, and in the UK the Featured Artists Coalition keeps a directory of 100% Venues. Fill tour gaps with rooms like these, and still get \"no merch cut\" in the show deal, since policies can change.",
   src:"Music Business Worldwide, NME, Complete Music Update"},
  {id:"t15", cat:"tour", added:"2026-12-25", title:"Find your break-even before you say yes",
   text:"Add up the whole run first: van, gas, food, places to sleep, crew pay and any agent cut. Subtract the guarantees you're sure of. Divide what's left by what you keep per shirt (after costs and venue cuts) to see how many you must sell. If that number is bigger than your crowd can buy, rework the route or say no."},
  {id:"s15", cat:"save", added:"2026-12-25", title:"Playing Canada? Stop the 15% holdback",
   text:"When a Canadian promoter pays a band from outside Canada, it normally holds back 15% of the fee for the tax agency. A US band that earns CA$15,000 or less in Canada that year can usually give the payer Form R105-S before the show or any deposit, and nothing is held back. Ask a tax pro what applies to your band.",
   src:"Canada Revenue Agency (Regulation 105; Form R105-S), Taxpage (Canadian tax lawyers)"},
  {id:"t16", cat:"tour", added:"2026-12-25", title:"A carnet covers your gear, not your merch",
   text:"An ATA carnet lets instruments and other professional gear cross borders without paying duties, and one carnet usually works for many trips for 12 months. It does not cover anything you plan to sell, so shirts and records for the merch table need their own customs entry and may owe duty. Plan both before you pack.",
   src:"U.S. Customs and Border Protection (ATA carnet FAQs), USCIB"},
  {id:"r14", cat:"run", added:"2026-12-25", title:"Make touring and a day job work together",
   text:"Most bands tour with jobs at home. Put tour dates on the shared calendar months out and ask for time off as soon as a date is confirmed, not the week before. Keep a list of who covers whose shifts. Build income that doesn't need you on the road, like online merch and fan memberships, so the band still earns between runs."},
  {id:"b17", cat:"shows", added:"2026-12-26", title:"Know when you're ready for a booking agent",
   text:"Agents grow demand you already have; they rarely create it. Get there first: a tight set, regular shows, rooms you can fill at home, and offers coming in faster than you can answer. Then look up who books the bands one step ahead of you and send a short, personal note with a live video and your ticket numbers.",
   src:"iMusician (Booking agents for bands), Ditto Music (How to find a booking agent)"},
  {id:"b18", cat:"shows", added:"2026-12-26", title:"Don't pay a booking agent up front",
   text:"A real agent gets paid when you do: usually 10% to 15% of the show money. A sign-up fee, a monthly fee or a promise of guaranteed shows is a warning sign. Get it in writing: the percentage, whether it comes off the top or after costs, and that merch isn't included.",
   src:"iMusician, Booking-Agent.io, Ditto Music"},
  {id:"p15", cat:"protect", added:"2027-01-01", title:"Hired a player or producer? Get it in writing",
   text:"A session drummer, guest vocalist or producer who helps on a song can later say they co-wrote it or own part of the recording. Before the session, agree in writing what they're paid, what credit they get, and whether they own any share of the song or the master. Everyone signs. Have a music lawyer draft or check the wording."},
  {id:"r15", cat:"run", added:"2027-01-01", title:"Link your artist profile on every release",
   text:"When you upload a release, your distributor asks if the band already has music out. Say yes and paste your Spotify and Apple Music profile links, and spell the band name exactly the same every time. Skip that and the release can land on another band's page or split your catalog across profiles. If it happens, report it in Spotify for Artists and tell your distributor.",
   src:"Spotify for Artists help, LANDR help center"},
  {id:"s16", cat:"save", added:"2027-01-01", title:"Mail CDs and records by Media Mail",
   text:"In the US, USPS Media Mail is a cheaper rate for sound recordings like CDs and records. Ship them on their own: a shirt or sticker in the box doesn't qualify and can raise the postage, and the box can't carry ads. Packages can be opened to check what's inside, so pack only what qualifies and pocket the savings.",
   src:"USPS FAQ (Media Mail), USPS Domestic Mail Manual 173/273"},
  {id:"s17", cat:"save", added:"2027-01-01", title:"Playing the UK? Ask for a smaller tax holdback",
   text:"When a UK promoter pays a band from abroad more than the personal allowance in a tax year (\u00a312,570 now), it usually holds back 20% for HMRC. You can ask HMRC to hold back less, based on your real costs, with form FEU8 at least 30 days before the payment is due, one form per tour. Plan it with a tax pro who knows touring.",
   src:"GOV.UK (Pay tax in the UK as a foreign performer; FEU8), Saffery (chartered accountants)"},
  {id:"b19", cat:"shows", added:"2027-01-01", title:"Find who books the room before you pitch",
   text:"A note to a club's general inbox or social page often goes nowhere. Look for the talent buyer or booking contact on the venue's website, ask a local band that just played there, or check who promotes the shows you'd fit on. Write to that one person by name, and follow up once a week later if you hear nothing."}
];

/* Day number in Arizona time (UTC-7, no daylight saving). */
function hmxTipDay(){ return Math.floor((Date.now() - 7*3600e3) / 864e5); }
function hmxTipsToday(count){   // owner, Nov 30, 2026: 3 tips a day, each from a different topic
  count = count || 3;
  var start = Math.floor(Date.UTC(2026,10,30) / 864e5);   // Nov 30, 2026 = first day
  var day = hmxTipDay() - start, out = [];
  for (var i = 0; i < count; i++){
    var n = (((day * count + i) % TIPS.length) + TIPS.length) % TIPS.length;
    out.push(TIPS[n]);
  }
  return out;
}
function hmxTipToday(){ return hmxTipsToday(1)[0]; }
function hmxEsc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]; }); }

/* Today's 3 tips. compact = home page version (its card carries the link to the full kit). */
function renderTipOfDay(el, compact){
  if (!el) return;
  /* Join right after the tip (Heavy, Dec 30, 2026: "Why not a join now for Tips before providing"). The tip stays free and
     readable (it is what earns the join, and search engines read it); the email box comes the moment it has proved useful.
     radio.js fills <div data-joinbox="tips"> with the one-box form. Home: after the first tip; series.html: after all three.
     Number: join-sent/tips, check Jan 13, 2027 (social/growth_log.json). Undo: drop the two JOIN lines below. */
  var JOIN = '<div class="tipjoin" data-joinbox="tips"></div>';
  el.innerHTML = '<div class="grid tipgrid tipday3">' + hmxTipsToday(3).map(function(t, i){
    return '<div class="card tipday"><p class="tipcat">' + hmxEsc(TIP_CATS[t.cat]) + '</p>' +
      '<h3>' + hmxEsc(t.title) + '</h3><p>' + hmxEsc(t.text) + '</p>' +
      (t.src ? '<p class="muted tipsrc">Source: ' + hmxEsc(t.src) + '</p>' : '') + '</div>' + (compact && i === 0 ? JOIN : '');
  }).join('') + '</div>' + (compact ? '' : JOIN) +
    // Why HeavyMusix (Heavy, Dec 24, 2026: "When we do the ed shows and tips we also use this as why heavy m is your place")
    '<p class="muted tipsrc">Free from HeavyMusix: bands never pay to be heard here, and we\'ll always show you the fair way.</p>';
}

/* Email sign-up gift (owner, Nov 30, 2026): band-kit.html shows every tip, grouped by topic.
   Not linked in the menu or sitemap; subscribers get the link in the HeavyMusix email. */
function renderTipKit(el){
  if (!el) return;
  var keys = Object.keys(TIP_CATS);
  el.innerHTML = '<nav class="jump noprint" aria-label="Tip topics">' +
    keys.map(function(k){ return '<a href="band-kit.html#kit-' + k + '">' + hmxEsc(TIP_CATS[k]) + '</a>'; }).join('') + '</nav>' +
    keys.map(function(k){
      var a = TIPS.filter(function(t){ return t.cat === k; });
      if (!a.length) return '';
      return '<section class="kitsec" aria-labelledby="kit-' + k + '"><h2 id="kit-' + k + '">' + hmxEsc(TIP_CATS[k]) +
        ' <span class="muted">(' + a.length + ')</span></h2><div class="grid tipgrid">' +
        a.map(function(t){
          return '<div class="card" id="tip-' + hmxEsc(t.id) + '"><h3>' + hmxEsc(t.title) + '</h3><p>' + hmxEsc(t.text) + '</p>' +
            (t.src ? '<p class="muted tipsrc">Source: ' + hmxEsc(t.src) + '</p>' : '') + '</div>';
        }).join('') + '</div></section>';
    }).join('');
}
