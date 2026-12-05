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
   src:"The Guardian", y:2014, check:"The Guardian (interview by Frank Turner, 2014); Music Feeds and Dallas Observer reports"}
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
