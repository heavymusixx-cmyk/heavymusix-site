/*
  HEAVYMUSIX: METAL HERO QUOTE
  One quote a day on the home page (owner, Dec 4, 2026: "Add a famous quote from Metal Heroes", "a section and headline home page").
  Changes at midnight Arizona time and cycles through the list.

  CROSS-CHECK GATE (owner, Dec 4, 2026: "Cross check"). The web is full of fake metal quotes, so a quote goes in ONLY if:
   1. It is traced to a real, named interview: who said it, the outlet that published it, and the year ("src", "y").
   2. The exact wording is confirmed on two independent pages (the original interview plus another outlet reporting it;
      pages copying each other count as one). Quote sites (BrainyQuote, Wikiquote without a source, etc.) never count.
   3. It is short (under about 15 words), word for word, never trimmed to change its meaning.
   4. It is respectful to the person and fits HeavyMusix (no insults aimed at other bands or fans, nothing that would embarrass the community).
  "band" is the show/bands.json key when that band is on HeavyMusix Radio, so the card can link to the band page.
  New quotes go at the END of the list so the daily order never jumps.
*/
var QUOTES = [
  {who:"Lemmy", of:"Motörhead", band:"", q:"I'm sure I'll die on the road, one way or another.",
   src:"Kerrang!", y:2015, check:"Kerrang! (final Lemmy interview, Aug 2015); Zap TV report, Aug 2015"},
  {who:"Bruce Dickinson", of:"Iron Maiden", band:"iron-maiden", q:"An Iron Maiden show is a magic ritual.",
   src:"The Quietus", y:2023, check:"The Quietus interview, 2023; Contactmusic report"},
  {who:"Bruce Dickinson", of:"Iron Maiden", band:"iron-maiden", q:"Fame is the excrement of creativity.",
   src:"The Guardian", y:2014, check:"The Guardian (interview by Frank Turner, 2014); Music Feeds and Dallas Observer reports"},
  {who:"Rob Halford", of:"Judas Priest", band:"judas-priest", q:"Metal will always be there.",
   src:"Metal Hammer", y:2018, check:"Metal Hammer interview (Scott Munro, Mar 2018, on Louder); Wikimetal and Rock and Roll Garage reports"},
  {who:"Randy Blythe", of:"Lamb of God", band:"lamb-of-god", q:"If it never gets any better than this, I'm okay.",
   src:"Kerrang!", y:2020, check:"Kerrang! interview (Ian Winwood, Mar 2020); Metal Addicts report"},
  {who:"Steve Harris", of:"Iron Maiden", band:"iron-maiden", q:"It's about that feeling of trying to be out there fighting for the band",
   src:"Kerrang!", y:2025, check:"Kerrang! interview (Sam Law, Dec 2025); Blabbermouth report"},
  {who:"Kerry King", of:"Slayer", band:"slayer", q:"I still write riffs that make me lift my guitar over my head",
   src:"Metal Hammer", y:2024, check:"Metal Hammer interview (Paul Brannigan, Jun 2024, on Louder); Sonic Perspectives and Metal Injection reports"},
  {who:"Kirk Hammett", of:"Metallica", band:"metallica", q:"You have the ability to change the situation in the room by playing music.",
   src:"Rolling Stone", y:2025, check:"Rolling Stone interview (Brian Hiatt, Mar 2025); Blabbermouth report (Mar 24, 2025)"},
  {who:"Joe Duplantier", of:"Gojira", band:"gojira", q:"It's a challenge in 2024 to give hope to people, to show something original.",
   src:"Rolling Stone", y:2024, check:"Rolling Stone interview (Kory Grow, Jul 2024); Metal Injection report"},
  {who:"Gary Holt", of:"Exodus", band:"exodus", q:"Don't sacrifice feeling for technical perfection all of the time.",
   src:"MusicRadar", y:2017, check:"MusicRadar interview (Rich Chamberlain, Nov 2017); Metalwani report (Nov 27, 2017)"},
  {who:"Mårten Hagström", of:"Meshuggah", band:"meshuggah", q:"We really love the fact that people cite us as inspiration.",
   src:"Loudwire", y:2022, check:"Loudwire interview (Graham Hartmann, Mar 2022); Exclaim! report (Mar 31, 2022)"},
  {who:"Tatiana Shmayluk", of:"Jinjer", band:"jinjer", q:"It's great that screaming women are a phenomenon.",
   src:"Metal Hammer", y:2022, check:"Metal Hammer interview (Dannii Leivers, Sep 2022, on Louder); Blunt Magazine report (Ben Veress, Jan 2026)"},
  {who:"Richie Faulkner", of:"Judas Priest", band:"judas-priest", q:"Playing these classic songs is just a dream come true.",
   src:"Loudwire", y:2014, check:"Loudwire / Full Metal Jackie interview (Jul 2014); Blabbermouth report (Jul 2014)"},
  {who:"Dave Murray", of:"Iron Maiden", band:"iron-maiden", q:"We still have that excitement and adrenaline when we go on stage.",
   src:"MusicRadar", y:2025, check:"MusicRadar interview (Paul Elliott, Feb 2025); Blabbermouth report (Feb 21, 2025)"},
  {who:"Gary Holt", of:"Slayer", band:"slayer", q:"The experience was magical. It was awesome.",
   src:"Loudwire", y:2024, check:"Loudwire / Full Metal Jackie interview (Nov 18, 2024); Blabbermouth report (Dec 17, 2024)"},
  {who:"Brian Eschbach", of:"The Black Dahlia Murder", band:"the-black-dahlia-murder", q:"We were friends out there, just doing it, living a dream.",
   src:"Loudwire", y:2025, check:"Loudwire / Full Metal Jackie interview (Mar 3, 2025); Metal Injection report"},
  {who:"Mario Duplantier", of:"Gojira", band:"gojira", q:"That was when I decided I wanted to play drums.",
   src:"Metal Hammer", y:2021, check:"Metal Hammer feature (Rich Hobson, Jun 2021, on Louder); Blabbermouth report (Jun 14, 2021)"},
  {who:"Chuck Billy", of:"Testament", band:"testament", q:"We've never had a bad break-up.",
   src:"Metal Hammer", y:2026, check:"Metal Hammer / Classic Rock interview (Alex Deller, Apr 3, 2026, on Louder); Rock Celebrities report (Apr 6, 2026)"},
  {who:"Ronnie James Dio", of:"Dio", band:"dio", q:"I'm proud of starting a trend that will last and has become a symbol.",
   src:"The Jerusalem Post", y:2005, check:"Jerusalem Post interview on the devil horns (David Brinn, Sep 2005); Blabbermouth report (Sep 29, 2005)"},
  {who:"Spencer Sotelo", of:"Periphery", band:"periphery", q:"It felt like just a bunch of brothers writing.",
   src:"Loudwire", y:2016, check:"Loudwire / Full Metal Jackie interview (Aug 22, 2016); Metal Hammer report (Aug 23, 2016, on Louder); antiMusic report (Aug 25, 2016)"},
  {who:"Willie Adler", of:"Lamb of God", band:"lamb-of-god", q:"If you can write a great riff, that's the memorable moment, not the crazy noodling you did.",
   src:"Total Guitar", y:2018, check:"Total Guitar '5 minutes alone' interview (Adam Rees, Aug 28, 2018, on MusicRadar); Guitar World report (Richard Bienstock, Aug 29, 2018)"},
  {who:"Randy Blythe", of:"Lamb of God", band:"lamb-of-god", q:"I want to die a member of this band — not that I want that anytime soon.",
   src:"Loudwire", y:2026, check:"Loudwire digital cover interview (Bryan Rolli, Mar 4, 2026); Metal Stop report (Mar 9, 2026)"},
  {who:"Rob Dukes", of:"Exodus", band:"exodus", q:"I'm super-proud of it. I think it's the best thing I've ever done.",
   src:"Blabbermouth", y:2026, check:"Blabbermouth interview on Goliath (David E. Gehlke, Mar 9, 2026); Metal Stop report (Mar 9, 2026)"},
  {who:"Tomas Haake", of:"Meshuggah", band:"meshuggah", q:"I feel like we have at least one more in us.",
   src:"Loudwire", y:2026, check:"Loudwire Nights interview on a 10th album (Chuck Armstrong, Dec 3, 2026); Blabbermouth report (Dec 3, 2026)"}
];

function quoteOfDay() {
  // Arizona has no daylight saving: UTC-7 all year.
  var az = new Date(Date.now() - 7 * 3600 * 1000);
  var day = Math.floor(az.getTime() / 86400000);
  return QUOTES[day % QUOTES.length];
}

function renderQuoteOfDay(el, liveEl) {
  if (!el || !QUOTES.length) return;
  var q = quoteOfDay();
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
  var who = esc(q.who) + (q.of ? ", " + (q.band ? '<a href="bands/' + esc(q.band) + '.html">' + esc(q.of) + '</a>' : esc(q.of)) : "");
  el.innerHTML = '<figure class="heroquote"><blockquote><p>&ldquo;' + esc(q.q) + '&rdquo;</p></blockquote>' +
    '<figcaption>&mdash; ' + who + ' <span class="qsrc">(' + esc(q.src) + ', ' + esc(q.y) + ')</span></figcaption></figure>';
  if (liveEl) liveEl.textContent = "Today: " + q.who;
}
