/*
  HEAVYMUSIX ARIZONA SHOWS
  Upcoming metal shows in Arizona. Updated every morning by the daily news task.
  Add a show: copy one line, keep dates as "YYYY-MM-DD". Past shows hide themselves.
  age (owner, Dec 20, 2026: "Age limits ... helpful for fans to plan"): "All ages", "13+", "16+", "18+" or "21+",
  only from the show's own listing (venue site or official ticket page) or the venue's own stated policy
  (Nile Theater: "ALL SHOWS ARE ALL-AGES", theniletheater.com; The 44: "a 21 and over venue at all times" unless the
  show's ticket page sets a lower age, the44.live; both checked Dec 20, 2026). Never from aggregator sites alone,
  never guessed; leave it out when not posted and the page says "Age limit not posted yet".
*/
var SHOWS = [
  {date:"2026-11-15", bands:"DragonForce, Ensiferum, Rhapsody of Fire", venue:"The Van Buren", city:"Phoenix"},
  {date:"2026-11-15", bands:"Alice Cooper", venue:"Findlay Toyota Center", city:"Prescott Valley"},
  {date:"2026-11-17", bands:"GWAR, Midnight, Mac Sabbath", venue:"Marquee Theatre", city:"Tempe"},
  {date:"2026-11-18", bands:"The Amity Affliction, Blessthefall, Orthodox, Buried in Spring", venue:"Rialto Theatre", city:"Tucson"},
  {date:"2026-11-18", bands:"Static Dress, I Promised the World, Car Underwater, Sherane", venue:"Nile Theater", city:"Mesa", age:"All ages"},
  {date:"2026-11-20", bands:"Ladrones", venue:"The Rock", city:"Tucson"},
  {date:"2026-11-21", bands:"Three Days Grace, I Prevail, The Funeral Portrait", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix"},
  {date:"2026-11-21", bands:"Alter Bridge, Big Wreck, Tim Montana", venue:"The Events Center at Harrah's Ak-Chin", city:"Maricopa"},
  {date:"2026-11-23", bands:"Big Ass Truck I.E., Chamber, Mugshot, Lie", venue:"Rosetta Room", city:"Mesa"},
  {date:"2026-11-23", bands:"Ladrones", venue:"Rebel Lounge", city:"Phoenix"},
  {date:"2026-11-24", bands:"A Killer's Confession, Dizasterpiece, Dead Things", venue:"The 44", city:"Glendale", age:"21+"},
  {date:"2026-11-27", bands:"Imminence, Dying Wish, Gaerea", venue:"The Van Buren", city:"Phoenix"},
  {date:"2026-11-27", bands:"Psycroptic, Inferi, Cognitive, Summoning The Lich", venue:"Rosetta Room", city:"Mesa"},
  {date:"2026-11-28", bands:"Ho99o9, N8NOFACE, Slay Squad", venue:"191 Toole", city:"Tucson"},
  {date:"2026-11-29", bands:"Ho99o9, N8NOFACE, Slay Squad", venue:"Rebel Lounge", city:"Phoenix"},
  {date:"2026-12-02", bands:"Trivium, In Flames, Orbit Culture, Fit For An Autopsy, Frozen Soul", venue:"Arizona Financial Theatre", city:"Phoenix"},
  {date:"2026-12-03", bands:"Born of Osiris, Miss May I, Convictions, Downswing", venue:"Nile Theater", city:"Mesa", age:"All ages"},
  {date:"2026-12-03", bands:"The Dread Crew of Oddwood, Borne of Ash", venue:"Rosetta Room", city:"Mesa"},
  {date:"2026-12-04", bands:"Silent Civilian", venue:"The Bisbee Grand", city:"Bisbee"},
  {date:"2026-12-06", bands:"Amorphis, Insomnium, Hinayana", venue:"Nile Theater", city:"Mesa", age:"All ages"},
  {date:"2026-12-07", bands:"Savage Master", venue:"Last Exit Live", city:"Phoenix"},
  {date:"2026-12-08", bands:"Foreign Hands, Enkased, Tomorrow, We Fly, Lies Upon Lies", venue:"Rebel Lounge", city:"Phoenix"},
  {date:"2026-12-09", bands:"Whitechapel, Chelsea Grin, The Acacia Strain, Netherwalker", venue:"The Van Buren", city:"Phoenix"},
  {date:"2026-12-16", bands:"Beartooth, Don Broco, Magnolia Park, Windwaker", venue:"Arizona Financial Theatre", city:"Phoenix"},
  {date:"2026-12-16", bands:"Kingdom of Giants, Deadlands, Holy Wars, Night Rider", venue:"Rosetta Room", city:"Mesa"},
  {date:"2026-12-18", bands:"Eyes Set to Kill, Sicksense, Twist It", venue:"The Rock", city:"Tucson"},
  {date:"2026-12-19", bands:"Eyes Set to Kill, Sicksense, Twist It", venue:"Crescent Ballroom", city:"Phoenix"},
  {date:"2027-01-02", bands:"Dreadweight, Face The Martyr, Gnumb, Loomer, Punctured, Lense, Goodnight Danish", venue:"Rosetta Room", city:"Mesa", src:["https://www.therosettaroom.com/upcoming"]},
  {date:"2027-01-19", bands:"Dopethrone, -(16)-, Armed for Apocalypse", venue:"The Bisbee Grand", city:"Bisbee", src:["https://lambgoat.com/news/55453/dopethrone-announce-2027-us-tour-with-conjurer--16--and-armed-for-apocalypse", "https://metalanarchy.com/2026/10/14/dopethrone-announce-2027-u-s-tour-with-conjurer-16-and-armed-for-apocalypse/"]},
  {date:"2027-01-22", bands:"Tesseract, Entheos, Sunborn", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://www.livenation.com/artist/K8vZ9172wd7/entheos-events", "https://www.livenation.com/artist/K8vZ917GOVf/tesseract-events","https://www.theniletheater.com/"]},
  {date:"2027-01-22", bands:"Dopethrone, -(16)-, Armed for Apocalypse", venue:"Queen B Vinyl", city:"Cottonwood", src:["https://lambgoat.com/news/55453/dopethrone-announce-2027-us-tour-with-conjurer--16--and-armed-for-apocalypse", "https://metalanarchy.com/2026/10/14/dopethrone-announce-2027-u-s-tour-with-conjurer-16-and-armed-for-apocalypse/"]},
  {date:"2027-01-23", bands:"Dopethrone, -(16)-, Armed for Apocalypse", venue:"Rosetta Room", city:"Mesa", src:["https://lambgoat.com/news/55453/dopethrone-announce-2027-us-tour-with-conjurer--16--and-armed-for-apocalypse", "https://metalanarchy.com/2026/10/14/dopethrone-announce-2027-u-s-tour-with-conjurer-16-and-armed-for-apocalypse/"]},
  {date:"2027-01-29", bands:"Brutal Bash 3: Nuclear Remains, Divulsive, Neuropsychosis, Moldavite, Necro Deformity", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://www.theniletheater.com/"]},
  {date:"2027-01-30", bands:"The Iron Maidens, The Jack", venue:"The 44", city:"Glendale", age:"21+", src:["https://theironmaidens.com/upcoming-events/"]},
  {date:"2027-01-31", bands:"The Iron Maidens", venue:"191 Toole", city:"Tucson", src:["https://theironmaidens.com/upcoming-events/","https://www.axs.com/sg/events/1744339/the-iron-maidens-iron-maiden-tribute-tickets"]},
  {date:"2027-02-02", bands:"Nervosa", venue:"Rosetta Room", city:"Mesa", src:["https://www.nervosaofficial.com/slavemachinetour"]},
  {date:"2027-02-05", bands:"Polyphia, Ladrones, RJ Pasin", venue:"Arizona Financial Theatre", city:"Phoenix", src:["https://lambgoat.com/news/54513/polyphia-postpone-fall-north-american-tour/", "https://metalinjection.net/?p=659424"]},
  {date:"2027-02-05", bands:"Wolves in the Throne Room, Stygian Bough, Spirit Possession", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/55210", "https://music.mxdwn.com/2026/10/06/news/wolves-in-the-throne-room-announce-winter-2027-north-american-tour-dates-with-spirit-possession-stygian-bough/amp/"]},
  {date:"2027-02-06", bands:"Opal In Sky", venue:"The Rock", city:"Tucson", src:["https://www.livenation.com/venue/KovZpZA1eJ1A/the-rock-events", "https://www.ticketmaster.com/opal-in-sky-tucson-arizona-02-06-2027/event/1900656A7C552152"]},
  {date:"2027-02-14", bands:"Northlane, Allt, Aviana, Reliqa", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://blabbermouth.net/news/northlane-announces-february-march-2027-north-american-tour", "https://www.broadwayworld.com/article/NORTHLANE-to-Launch-North-American-Headline-Tour-FebMar-2027-20260929"]},
  {date:"2027-02-20", bands:"Beast in Black, Gloryhammer", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://beastinblack.com/tour"]},
  {date:"2027-02-20", bands:"Beyond Creation, Decrepit Birth, Vulvodynia", venue:"Rosetta Room", city:"Mesa", src:["https://lambgoat.com/news/56264/beyond-creation-add-three-dates-to-upcoming-tour-with-decrepit-birth-and-vulvodynia/", "https://metalshockfinland.com/2026/12/10/beyond-creation-announce-additional-2027-north-american-tour-dates/"]},
  {date:"2027-02-22", bands:"Capstan, Fire From the Gods, Midwinter", venue:"Rosetta Room", city:"Mesa", src:["https://lambgoat.com/news/55830/capstan-announce-winter-2027-tour-with-fire-from-the-gods-and-midwinter/"]},
  {date:"2027-02-22", bands:"Gatta Morta", venue:"Crescent Ballroom", city:"Phoenix", age:"21+", src:["https://metalinjection.net/tour-dates/gatta-morta-2027-tour-dates", "https://lambgoat.com/news/56259/gatta-morta-melvinsbutthole-surfers-to-set-off-on-their-first-us-this-coming-february/"]},
  {date:"2027-02-23", bands:"Gatta Morta", venue:"Club Congress", city:"Tucson", age:"21+", src:["https://hotelcongress.com/venues/club-congress", "https://lambgoat.com/news/56259/gatta-morta-melvinsbutthole-surfers-to-set-off-on-their-first-us-this-coming-february/", "https://metalinjection.net/tour-dates/gatta-morta-2027-tour-dates"]},
  {date:"2027-02-27", bands:"Blue Öyster Cult, Uriah Heep", venue:"Celebrity Theatre", city:"Phoenix", src:["https://www.azfamily.com/2026/11/10/godzillas-stomping-into-town-blue-yster-cult-announces-phoenix-tour-date/", "https://ultimateclassicrock.com/blue-oyster-cult-uriah-heep-2027-tour/"]},
  {date:"2027-03-05", bands:"Boundaries, Spite, The Callous Daoboys, Your Spirit Dies", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/55817/boundaries-announce-north-american-tour-feat-spite-the-callous-daoboys-your-spirit-dies/", "https://metalinjection.net/tour-dates/boundaries-announce-north-american-tour-for-2027"]},
  {date:"2027-03-06", bands:"Eluveitie, Nini, Illumishade", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/54873/eluveitie-announce-25th-anniversary-north-american-tour/"]},
  {date:"2027-03-06", bands:"Caskets, Nerv, Point North", venue:"The Rock", city:"Tucson", src:["https://lambgoat.com/news/55691/caskets-announce-north-american-tour-with-nerv-and-point-north/"]},
  {date:"2027-03-07", bands:"Dying Fetus, Cryptopsy, Gorgasm", venue:"Rebel Lounge", city:"Phoenix", src:["https://blabbermouth.net/news/dying-fetus-announces-winter-2027-north-american-tour-with-cryptopsy-and-gorgasm", "https://metalinjection.net/tour-dates/dying-fetus-cryptopsy-gorgasm-tour-2027"]},
  {date:"2027-03-07", bands:"Firewind, Powerglove", venue:"Rosetta Room", city:"Mesa", src:["https://blabbermouth.net/news/firewind-announces-firepower-usa-tour-2027-featuring-co-headliner-powerglove","https://chaoszine.net/firewind-and-powerglove-announce-co-headlining-tour-for-early-2027/"]},
  {date:"2027-03-07", bands:"Haken, Thank You Scientist, Einar Solberg", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/55543/haken-announce-north-american-spring-2027-tour-with-thank-you-scientist-einar-solberg/", "https://blabbermouth.net/news/haken-announces-march-april-2027-north-american-tour"]},
  {date:"2027-03-09", bands:"Currents, Vana, Novelists, Dreamwake", venue:"Marquee Theatre", city:"Tempe", src:["https://blabbermouth.net/news/currents-announce-february-march-2027-our-fates-lie-in-tandem-north-american-tour", "https://metalinjection.net/tour-dates/currents-announce-2027-headlining-tour-with-vanna-vana-and-more"]},
  {date:"2027-03-10", bands:"Nile, Coroner, Syn Absence", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://blabbermouth.net/news/nile-and-coroner-announce-march-april-2027-usa-co-headlining-tour","https://www.theniletheater.com/"]},
  {date:"2027-03-12", bands:"Enthronement, These Severed Hands", venue:"Olla Olla Crepes", city:"Phoenix", age:"All ages", src:["https://www.eventbrite.com/e/these-severed-hands-enthronement-tickets-2006670971895","https://venunite.com/events/these-severed-hands-enthronement"]},
  {date:"2027-03-15", bands:"Starset, Anberlin, Set It Off, Zero 9:36", venue:"The Van Buren", city:"Phoenix", src:["https://blabbermouth.net/news/starset-announces-march-april-2027-u-s-tour", "https://metalinjection.net/tour-dates/starset-2027-tour-dates"]},
  {date:"2027-03-20", bands:"Chamber, concealer., Dream Fatigue", venue:"Nile Underground", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/56284/chamber-announce-first-us-headlining-tour-ft-rosasharin-concealer-and-dream-fatigue/"]},
  {date:"2027-03-21", bands:"Clutch, Corrosion of Conformity, Agnostic Front, Chuck Ragan", venue:"The Van Buren", city:"Phoenix", src:["https://blabbermouth.net/news/clutch-announces-2027-u-s-tour-with-corrosion-of-conformity-agnostic-front-and-chuck-ragan", "https://www.ticketnews.com/2026/11/clutch-set-give-the-people-what-they-want-tour-for-2027/"]},
  {date:"2027-03-23", bands:"The Plot In You, The Devil Wears Prada, 156/Silence", venue:"Arizona Financial Theatre", city:"Phoenix", src:["https://blabbermouth.net/news/the-plot-in-you-announces-march-april-2027-u-s-headlining-tour", "https://metalinjection.net/tour-dates/the-plot-in-you-announce-2027-north-american-headlining-tour"]},
  {date:"2027-03-28", bands:"thrown, Guilt Trip, Psycho-Frame, fromjoy", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://blabbermouth.net/news/thrown-announces-march-april-2027-north-american-tour", "https://metalinjection.net/tour-dates/thrown-announce-2027-north-american-spring-tour-with-guilt-trip-psycho-frame-fromjoy"]},
  {date:"2027-03-30", bands:"Týr, Dynazty, Dominum, Edge of Paradise", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://lambgoat.com/news/55945/tyr-announce-north-american-tour-with-dynazty-dominum-and-edge-of-paradise/", "https://blabbermouth.net/news/tyr-announces-march-april-2027-north-american-tour-with-dynazty-dominum-and-edge-of-paradise"]},
  {date:"2027-03-30", bands:"Poison the Well, Alexisonfire, Touché Amoré", venue:"The Van Buren", city:"Phoenix", src:["https://blabbermouth.net/news/alexisonfire-and-poison-the-well-announce-march-april-2027-u-s-co-headlining-tour", "https://metalinjection.net/tour-dates/alexisonfire-and-poison-the-well-announce-2027-co-headlining-tour"]},
  {date:"2027-04-02", bands:"Dayseeker, Fit For A King, Rain City Drive, Colorblind", venue:"Arizona Financial Theatre", city:"Phoenix", src:["https://blabbermouth.net/news/dayseeker-announces-march-april-2027-creature-in-the-black-night-north-american-tour", "https://metalinjection.net/tour-dates/dayseeker-2027-north-american-tour"]},
  {date:"2027-04-02", bands:"Extermination Dismemberment, Organectomy, Vomit Forth, NecroticGoreBeast", venue:"Nile Theater", city:"Mesa", age:"All ages"},
  {date:"2027-04-13", bands:"Power Trip, Nails, 200 Stab Wounds, Steel Bearing Hand", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://blabbermouth.net/news/power-trip-announces-march-april-2027-north-american-headlining-tour", "https://loudwire.com/power-trip-2027-tour-dates-north-america/"]},
  {date:"2027-04-18", bands:"Unto Others, Pallbearer", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://metalinjection.net/tour-dates/unto-others-2027-north-american-tour-dates"]},
  {date:"2027-04-24", bands:"President, Holding Absence, SACE6, Ando San", venue:"Arizona Financial Theatre", city:"Phoenix"},
  {date:"2027-04-26", bands:"Iron Maiden", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix", src:["https://blabbermouth.net/news/iron-maiden-announces-surprise-return-to-north-america-in-2027", "https://loudwire.com/iron-maiden-2027-north-american-tour/"]},
  {date:"2027-04-27", bands:"Meshuggah, Testament, Blood Incantation", venue:"Arizona Financial Theatre", city:"Phoenix", src:["https://blabbermouth.net/news/meshuggah-announces-the-forty-year-anomaly-2027-north-american-tour-with-testament-and-blood-incantation", "https://loudwire.com/meshuggah-2027-tour-testament-blood-incantation/"]},
  {date:"2027-05-04", bands:"Shadow of Intent, Archspire, Disembodied Tyrant, Enterprise Earth", venue:"Nile Theater", city:"Mesa", age:"All ages", src:["https://metalinjection.net/news/shadow-of-intent-reclaimer-10th-anniversary-tour-2027","https://www.livenation.com/event/vv1ke8vPreGA1GoIA/shadow-of-intent-reclaimer-10th-anniversary-north-american-tour"]},
  {date:"2027-05-07", bands:"Seven Spires, Aether Realm", venue:"Nile Theater", city:"Mesa", age:"All ages"},
  {date:"2027-05-09", bands:"Carnifex, Left To Suffer, Winds Of Plague, Crown Magnetar, Pathology, The Crimson Armada", venue:"The Van Buren", city:"Phoenix", src:["https://metalinjection.net/tour-dates/carnifex-2027-tour-dates", "https://www.ticketmaster.com/carnifex-tickets/artist/1132149"]},
  {date:"2027-05-12", bands:"Deftones, Knocked Loose, Julie", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix", src:["https://blabbermouth.net/news/deftones-announce-may-june-2027-north-american-tour", "https://loudwire.com/deftones-2027-north-american-tour-knocked-loose/"]},
  {date:"2027-05-13", bands:"The Dead Daisies, BulletBoys", venue:"Marquee Theatre", city:"Tempe"},
  {date:"2027-05-15", bands:"Megadeth, Anthrax, Kerry King", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix", src:["https://www.megadeth.com/pages/tour", "https://blabbermouth.net/news/megadeth-announces-2027-north-american-tour-with-anthrax-and-kerry-king"]},
  {date:"2027-05-15", bands:"Avatar, The Barbarians of California", venue:"Marquee Theatre", city:"Tempe"},
  {date:"2027-05-19", bands:"Powerman 5000, Aesthetic Perfection", venue:"Marquee Theatre", city:"Tempe"},
  {date:"2027-05-29", bands:"In This Moment", venue:"Rialto Theatre", city:"Tucson", src:["https://www.livenation.com/venue/KovZpZAdlFaA/rialto-theatre-tucson-events", "https://lambgoat.com/tours/us/az/tucson/"]},
  {date:"2027-06-13", bands:"A Perfect Circle, The Cult", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix"},
  {date:"2027-06-16", bands:"Papa Roach, Ice Nine Kills, Ninth Key", venue:"Talking Stick Resort Amphitheatre", city:"Phoenix", src:["https://blabbermouth.net/news/papa-roach-announces-may-june-2027-rise-of-the-roach-u-s-tour-with-ice-nine-kills", "https://metalinjection.net/tour-dates/papa-roach-announces-2027-arena-tour-with-ice-nine-kills"]},
  {date:"2027-08-18", bands:"Slipknot, Bring Me The Horizon, Motionless In White", venue:"Chase Field", city:"Phoenix", src:["https://blabbermouth.net/news/slipknot-announces-summer-2027-worldwide-sicest-stadium-tour", "https://loudwire.com/slipknot-2027-tour-dates/"]}
];

function azToday(){
  var d = new Date(Date.now() - 7 * 3600 * 1000);
  return d.toISOString().slice(0, 10);
}
function showDate(s){
  var p = s.split("-").map(Number), d = new Date(p[0], p[1] - 1, p[2]);
  return {dow: d.toLocaleDateString("en-US", {weekday: "short"}), md: d.toLocaleDateString("en-US", {month: "short", day: "numeric"})};
}
/* Age limit pill for one show (Dec 20, 2026). Unknown = honest "not posted yet", never a guess. */
function showAge(s){
  return s.age ? '<span class="sage" title="Age limit for this show">' + showEsc(s.age) + '</span>'
               : '<span class="sage unk" title="The venue hasn\'t posted an age limit for this show yet">Age limit not posted yet</span>';
}
function showEsc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]; }); }
/* Upcoming Arizona shows; pass a number to show only the next few */
/* more = how many shows to show at a time, with a "Show more shows" button for the rest (0 = all). */
/* Fri, Sat or Sun within the next 6 days (owner, Dec 1, 2026: make this weekend's shows stand out) */
function showWeekendSoon(date, today){
  var a = Date.UTC(+date.slice(0,4), +date.slice(5,7)-1, +date.slice(8,10)), b = Date.UTC(+today.slice(0,4), +today.slice(5,7)-1, +today.slice(8,10));
  var days = (a - b) / 864e5, dow = new Date(a).getUTCDay();
  return days >= 0 && days <= 6 && (dow === 5 || dow === 6 || dow === 0);
}
function renderShows(el, limit, more){
  if (!el) return;
  var today = azToday();
  var list = SHOWS.filter(function(s){ return s.date >= today; }).sort(function(a, b){ return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
  if (limit) list = list.slice(0, limit);
  if (!list.length){ el.innerHTML = '<p class="lead">New Arizona shows are added every morning.</p>'; return; }
  el.innerHTML = '<ul class="shows">' + list.map(function(s){
    var d = showDate(s.date), tonight = s.date === today, wknd = !tonight && showWeekendSoon(s.date, today);
    var badge = tonight ? '<span class="sbadge">Tonight</span>' : wknd ? '<span class="sbadge wk">This weekend</span>' : '';
    return '<li class="srow' + (tonight ? ' tonight' : '') + '"><span class="sdate"><b>' + d.md + '</b>' + (tonight ? 'Tonight' : d.dow) + '</span>' +
      '<div class="sinfo">' + badge + '<strong>' + showEsc(s.bands) + '</strong><span>' + showEsc(s.venue) + ' &middot; ' + showEsc(s.city) + ', AZ</span>' + showAge(s) + (typeof venueDetails === 'function' ? venueDetails(s.venue, s) : '') + '</div></li>';
  }).join('') + '</ul>';
  if (!more || list.length <= more) return;
  var items = el.querySelectorAll('ul.shows > li'), shown = more;
  for (var i = more; i < items.length; i++) items[i].hidden = true;
  var wrap = document.createElement('div'); wrap.className = 'btns';
  var b = document.createElement('button'); b.type = 'button'; b.className = 'btn ghost';
  function label(){ var left = items.length - shown; b.textContent = 'Show more shows (' + left + ' more)'; }
  label(); wrap.appendChild(b); el.appendChild(wrap);
  b.addEventListener('click', function(){
    var first = items[shown];
    for (var j = shown; j < Math.min(shown + more, items.length); j++) items[j].hidden = false;
    shown = Math.min(shown + more, items.length);
    if (shown >= items.length) wrap.remove(); else label();
    if (first){ first.setAttribute('tabindex', '-1'); first.focus({preventScroll: true}); }
  });
}

SHOWS = [{"date": "2027-02-27", "bands": "Blue Öyster Cult", "venue": "Celebrity Theatre", "city": "Phoenix", "src": ["https://www.azfamily.com/2026/11/10/godzillas-stomping-into-town-blue-yster-cult-announces-phoenix-tour-date/", "https://ultimateclassicrock.com/blue-oyster-cult-uriah-heep-2027-tour/"]}, {"date": "2027-03-15", "bands": "Starset", "venue": "The Van Buren", "city": "Phoenix", "src": ["https://blabbermouth.net/news/starset-announces-march-april-2027-u-s-tour", "https://metalinjection.net/tour-dates/starset-2027-tour-dates"]}, {"date": "2027-04-26", "bands": "Iron Maiden", "venue": "Talking Stick Resort Amphitheatre", "city": "Phoenix", "src": ["https://blabbermouth.net/news/iron-maiden-announces-surprise-return-to-north-america-in-2027", "https://loudwire.com/iron-maiden-2027-north-american-tour/"]}, {"date": "2027-05-13", "bands": "BulletBoys", "venue": "Marquee Theatre", "city": "Tempe"}, {"date": "2027-05-15", "bands": "Megadeth", "venue": "Talking Stick Resort Amphitheatre", "city": "Phoenix", "src": ["https://www.megadeth.com/pages/tour", "https://blabbermouth.net/news/megadeth-announces-2027-north-american-tour-with-anthrax-and-kerry-king"]}, {"date": "2027-06-13", "bands": "The Cult", "venue": "Talking Stick Resort Amphitheatre", "city": "Phoenix"}, {"date": "2027-06-16", "bands": "Papa Roach", "venue": "Talking Stick Resort Amphitheatre", "city": "Phoenix", "src": ["https://blabbermouth.net/news/papa-roach-announces-may-june-2027-rise-of-the-roach-u-s-tour-with-ice-nine-kills", "https://metalinjection.net/tour-dates/papa-roach-announces-2027-arena-tour-with-ice-nine-kills"]}];
