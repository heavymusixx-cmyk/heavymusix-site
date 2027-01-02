/*
  HEAVYMUSIX ARIZONA VENUES
  Street address, city and phone for every venue in shows.js, so each show can offer
  tap-to-call and a Directions button (owner's request; no email).
  Key = the venue name exactly as written in shows.js. Phone "" = the venue publishes none we could confirm.
  community = the tribal nation whose land the venue is on (owner, Dec 9, 2026): shows stay under the nearest city
  fans know, with the community's official name shown beside it. Casino and resort venues on tribal land added Dec 10, 2026.
  merch = "Bands keep 100% of their merch" ONLY when confirmed on two sources: the venue's own stated policy, or a no-merch-cut
  pledge list (UMAW Raise the Bar, Live Nation's US clubs policy) plus one more (Heavy, Dec 24, 2026: fair venues help bands get paid).
  cap = capacity from the venue's own site only (Dec 29, 2026: Van Buren "200 to 1,500 guests"; Arizona Financial Theatre "10 to 5,000 guests";
  Chase Field 48,633 is its ballpark seating, concert size not posted).
  The Van Buren: on Live Nation's no-merch-fee club list (hypebot.com list) and Live Nation's own policy release (no end date), checked Dec 26, 2026.
  kids = the venue's own age rules for younger fans (owner, Dec 20, 2026: age limits help fans plan), from the venue's own site
  or its official ticket seller, checked Dec 20, 2026 (Nile: theniletheater.com; Marquee: marqueetheatreaz.com/faq; Van Buren:
  its Ticketmaster venue page; Crescent: crescentphx.com/faq). A show's own age limit ("age" in shows.js) always wins.
  Details come from the venue's own site or its official ticket seller, checked Nov 21, 2026 (Last Exit Live and Yucca Tap Room added Nov 24, 2026 from their own sites). Never guess one.
*/
var VENUES = {
  "191 Toole": {address: "191 E Toole Ave", city: "Tucson", zip: "85701", phone: "520-740-1000"},
  "Arizona Financial Theatre": {address: "400 W Washington St", city: "Phoenix", zip: "85003", phone: "602-379-2800", cap: 5000, src: ["https://specialevents.livenation.com/comerica-theatre"]},
  "Celebrity Theatre": {address: "440 N 32nd St", city: "Phoenix", zip: "85008", phone: "602-267-1600"},
  "Chase Field": {address: "401 E Jefferson St", city: "Phoenix", zip: "85004", phone: "602-514-8400", cap: 48633, src: ["https://www.mlb.com/dbacks/ballpark/information/facts-figures"]},
  "Club Congress": {address: "311 E Congress St", city: "Tucson", zip: "85701", phone: "520-622-8848"},
  "Crescent Ballroom": {address: "308 N 2nd Ave", city: "Phoenix", zip: "85003", phone: "602-716-2222", kids: "All-ages shows have a separate under-21 area. ID needed to drink."},
  "Findlay Toyota Center": {address: "3201 N Main St", city: "Prescott Valley", zip: "86314", phone: ""},
  "Last Exit Live": {address: "717 S Central Ave", city: "Phoenix", zip: "85004", phone: "602-271-7000"},
  "Marquee Theatre": {address: "730 N Mill Ave", city: "Tempe", zip: "85281", phone: "480-829-0607", kids: "Most shows are all ages; check the show's age limit. Kids under 5 aren't allowed."},
  "Nile Theater": {address: "105 W Main St", city: "Mesa", zip: "85201", phone: "480-494-7580", kids: "All shows are all ages. ID needed to buy alcohol."},
  "Nile Underground": {address: "105 W Main St", city: "Mesa", zip: "85201", phone: "480-494-7580", kids: "The Nile Theater's basement room. All shows are all ages. ID needed to buy alcohol."},
  "Olla Olla Crepes": {address: "1708 W Van Buren St", city: "Phoenix", zip: "85007", phone: "", src: ["https://www.eventbrite.com/e/these-severed-hands-enthronement-tickets-2006670971895","https://spinach.guide/venues/olla-olla-crepes-248355/"]},
  "Queen B Vinyl": {address: "102 E Pima St", city: "Cottonwood", zip: "86326", phone: ""},
  "Rebel Lounge": {address: "2303 E Indian School Rd", city: "Phoenix", zip: "85016", phone: ""},
  "Rialto Theatre": {address: "318 E Congress St", city: "Tucson", zip: "85701", phone: "520-740-1000"},
  "Rosetta Room": {address: "104 E 1st Ave", city: "Mesa", zip: "85201", phone: ""},
  "Talking Stick Resort Amphitheatre": {address: "2121 N 83rd Ave", city: "Phoenix", zip: "85035", phone: "602-254-7200"},
  "The 44": {address: "4494 W Peoria Ave", city: "Glendale", zip: "85302", phone: "623-842-1053", kids: "21+ at all times, unless a show's own ticket page lists a lower age."},
  "The Bisbee Grand": {address: "61 Main St", city: "Bisbee", zip: "85603", phone: "520-432-5900"},
  "The Events Center at Harrah's Ak-Chin": {address: "15406 N Maricopa Rd", city: "Maricopa", zip: "85139", phone: "480-802-5000", community: "Ak-Chin Indian Community"},
  "The Showroom at Talking Stick Resort": {address: "9800 E Indian Bend Rd", city: "Scottsdale", zip: "85256", phone: "480-850-7777", community: "Salt River Pima-Maricopa Indian Community"},
  "The Showroom at Wild Horse Pass": {address: "5040 Wild Horse Pass Blvd", city: "Chandler", zip: "85226", phone: "800-946-4452", community: "Gila River Indian Community"},
  "AVA Amphitheater at Casino Del Sol": {address: "5655 W Valencia Rd", city: "Tucson", zip: "85757", phone: "", community: "Pascua Yaqui Tribe"},
  "The Rock": {address: "136 N Park Ave", city: "Tucson", zip: "85719", phone: "520-629-9211"},
  "The Van Buren": {address: "401 W Van Buren St", city: "Phoenix", zip: "85003", phone: "480-659-1641", kids: "Age limit is set per show. At 18+ and 21+ shows, ages 13 and up can get in with a parent or legal guardian; 12 and under can't.", merch: "Bands keep 100% of their merch", cap: 1500, src: ["https://www.thevanburenphx.com/private-events"]},
  "Yucca Tap Room": {address: "29 W Southern Ave", city: "Tempe", zip: "85282", phone: "480-967-4777"}
};

/* Address, tap-to-call and Directions for one venue (used by shows.js and the Arizona pages). */
function venueDetails(name, show){
  var v = (typeof VENUES !== "undefined") && VENUES[name];
  var e = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]; }); };
  var cal = show ? calendarLink(show, e) : "";
  if (!v) return cal ? '<span class="vlinks">' + cal + '</span>' : "";
  var full = v.address + ", " + v.city + ", AZ " + (v.zip || "");
  var maps = "https://www.google.com/maps/dir/?api=1&destination=" + encodeURIComponent(name + ", " + full);
  // Address, phone and Directions sit behind one tap (owner, Dec 1, 2026: shorter pages)
  return '<details class="vdet"><summary>Club info</summary><span class="vname">' + e(name) + '</span><span class="vaddr">' + e(full.trim()) + '</span>' +
    (v.community ? '<span class="vaddr vcomm">On ' + e(v.community) + ' land</span>' : '') +
    (v.kids ? '<span class="vaddr vkids">Ages: ' + e(v.kids) + '</span>' : '') +
    (v.merch ? '<span class="vaddr vkids">Merch: ' + e(v.merch) + '</span>' : '') + '<span class="vlinks">' +
    (v.phone ? '<a class="vcall" href="tel:+1' + v.phone.replace(/\D/g, "") + '" aria-label="Call ' + e(name) + ' at ' + e(v.phone) + '">&#9742;&#xFE0E; ' + e(v.phone) + '</a>' : '') +
    '<a class="vdir" href="' + maps + '" target="_blank" rel="noopener" aria-label="Directions to ' + e(name) + ' (opens Google Maps in a new tab)">&#10148;&#xFE0E; Directions</a>' + cal +
    '</span></details>';
}

/* Club info for a show anywhere in the world (owner, Dec 20, 2026: "click the date and band or vice versa and club data
   comes up"). info = {w: "City, ST", a: checked address, p: phone, k: rules for younger fans, c: community} from
   world-shows.js; without a checked address it says so and offers a map search. */
function clubInfo(venue, bands, date, info){
  info = info || {};
  var e = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]; }); };
  if (!venue) return "";
  var cal = calendarLink({date: date, bands: bands, venue: venue, city: info.w || "", where: info.w || ""}, e);
  var dir = info.a ? "https://www.google.com/maps/dir/?api=1&destination=" + encodeURIComponent(venue + ", " + info.a)
                   : "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(venue + ", " + (info.w || ""));
  return '<details class="vdet"><summary>Club info</summary><span class="vname">' + e(venue) + '</span><span class="vaddr">' + e(info.a || info.w || "") + '</span>' +
    (info.c ? '<span class="vaddr vcomm">On ' + e(info.c) + ' land</span>' : '') +
    (info.k ? '<span class="vaddr vkids">Ages: ' + e(info.k) + '</span>' : '') +
    (info.m ? '<span class="vaddr vkids">Merch: ' + e(info.m) + '</span>' : '') +
    (info.a ? '' : '<span class="vaddr vnote">We haven\'t checked this club\'s address and phone yet. The map finds it for you.</span>') +
    '<span class="vlinks">' + (info.p ? '<a class="vcall" href="tel:' + e(String(info.p).replace(/[^0-9+]/g, "").replace(/^(\d{10})$/, "+1$1")) + '" aria-label="Call ' + e(venue) + ' at ' + e(info.p) + '">&#9742;&#xFE0E; ' + e(info.p) + '</a>' : '') +
    '<a class="vdir" href="' + dir + '" target="_blank" rel="noopener" aria-label="' + (info.a ? 'Directions to ' : 'Find ') + e(venue) + ' (opens Google Maps in a new tab)">&#10148;&#xFE0E; ' + (info.a ? 'Directions' : 'Map') + '</a>' + cal + '</span></details>';
}

/* "Add to calendar" for one show: an all-day Google Calendar event (Dec 2, 2026). */
function calendarLink(s, e){
  var d1 = s.date.replace(/-/g, ""), n = new Date(s.date + "T12:00:00Z");
  n.setUTCDate(n.getUTCDate() + 1);
  var d2 = n.toISOString().slice(0, 10).replace(/-/g, "");
  var url = "https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + encodeURIComponent(s.bands + " at " + s.venue) +
    "&dates=" + d1 + "/" + d2 + "&location=" + encodeURIComponent(s.venue + ", " + (s.where || s.city + ", AZ")) +
    "&details=" + encodeURIComponent("Found on HeavyMusix: https://heavymusix.com/arizona-metal-shows.html");
  return '<a class="vcal" href="' + url + '" target="_blank" rel="noopener" aria-label="Add ' + e(s.bands) + ' at ' + e(s.venue) + ' to Google Calendar (opens in a new tab)">&#43; Add to calendar</a>';
}
