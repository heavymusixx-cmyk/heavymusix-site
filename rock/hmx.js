/* Built from hmx.js by scripts/rock_site.py. Do not edit by hand. */
/* HeavyMusix pages: Radio Show, Find a band, band pages. Data is refreshed by the show robot. */
var HMX = window.HMX || {};
(function(){
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function get(f){ return fetch('show/' + f, {cache: 'no-cache'}).then(function(r){ if (!r.ok) throw 0; return r.json(); }); }
  function data(){
    if (HMX._d) return HMX._d;
    HMX._d = Promise.all([get('catalog.json').catch(function(){ return []; }),
                          get('bands.json').catch(function(){ return {}; }),
                          get('episodes.json').catch(function(){ return {episodes: []}; }),
                          get('unplayable.json').catch(function(){ return {songs: []}; })])
      .then(function(r){
        HMX._bad = {}; (r[3].songs || []).forEach(function(x){ HMX._bad[x.v] = 1; });
        return {catalog: r[0], bands: r[1], eps: r[2].episodes || []};
      });
    return HMX._d;
  }
  function where(b){ return [b.city, b.region, b.country].filter(Boolean).join(', '); }
  function playBtn(v, label){
    if (HMX._bad && HMX._bad[v])   // the owner only allows this video on YouTube (or it was removed)
      return '<a class="playbtn yt" href="https://www.youtube.com/watch?v=' + esc(v) + '" target="_blank" rel="noopener" aria-label="' + esc(label) + ' (plays on YouTube, opens a new tab)">&#9654;&#xFE0E; YouTube &#8599;</a>';
    return '<button type="button" class="playbtn" data-v="' + esc(v) + '" data-label="' + esc(label) + '" aria-label="Play ' + esc(label) + '">&#9654;&#xFE0E; Play</button>';
  }
  if (!window.__hmxClicks) { window.__hmxClicks = true; document.addEventListener('click', function(e){
    var b = e.target.closest('.playbtn');
    if (b && window.hmxPlaySong){ hmxPlaySong(b.dataset.v, b.dataset.label); return; }
    var sh = e.target.closest('.sharebtn[data-share]');
    if (sh){
      var url = location.href.split('#')[0], title = document.title;
      if (navigator.share){ navigator.share({title: title, url: url}).catch(function(){}); return; }
      try { navigator.clipboard.writeText(url).then(function(){ sh.textContent = 'Link copied'; }); } catch (x) { prompt('Copy this link', url); }
      return;
    }
    var p = e.target.closest('.playep');
    if (p && window.hmxPlayEpisode){ hmxPlayEpisode(+p.dataset.n); }
  }); }

  HMX.renderShow = function(el){
    if (!el) return;
    data().then(function(d){
      var live = d.eps.filter(function(e){ return e.status === 'live'; }).reverse();
      var coming = d.eps.filter(function(e){ return e.status !== 'live'; }).length;
      var h = '';
      if (!live.length){
        h += '<div class="card"><h3>No episodes yet</h3><p>Show #1 is in the works. When it&rsquo;s ready, it will be right here with its full track list.</p>' +
             '<p class="muted">New here? Follow <a href="https://www.instagram.com/heavymusix/">@heavymusix</a> to hear the moment Show #1 is live.</p></div>';
      } else {
        h += '<div class="eplist">' + live.map(function(e){
          return '<article class="card ep"><p class="date"><a href="episodes/' + e.n + '.html">Show #' + e.n + '</a>' + (e.live ? ' &middot; ' + esc(e.live) : '') + '</p><h3>' + esc(e.title) + '</h3>' +
            '<ol class="tracks">' + e.songs.map(function(s){ return '<li><a href="bands/' + esc(s.b) + '.html">' + esc(s.band) + '</a> &ndash; ' + esc(s.song) + '</li>'; }).join('') + '</ol>' +
            '<button type="button" class="btn playep" data-n="' + e.n + '">&#9654;&#xFE0E; Play Show #' + e.n + '</button></article>';
        }).join('') + '</div>';
      }
      if (coming && live.length) h += '<p class="wupd">' + coming + ' more episode' + (coming > 1 ? 's are' : ' is') + ' in the works.</p>';
      el.innerHTML = h;
    });
  };

  HMX.renderBands = function(el){
    if (!el) return;
    data().then(function(d){
      var countries = {};
      Object.keys(d.bands).forEach(function(k){ var c = d.bands[k].country; if (c) countries[c] = 1; });
      el.innerHTML =
        '<div class="finder"><form class="hsearch" action="search.html" role="search">' +   // same search as the home page (owner, Dec 16, 2026)
        '<input id="q" type="search" name="q" placeholder="Band, song, city or story" aria-label="Search HeavyMusix" autocomplete="off">' +
        '<button type="submit">Search</button></form>' +
        '<div class="filters"><select id="fc" aria-label="Country"><option value="">All countries</option>' +
        Object.keys(countries).sort().map(function(c){ return '<option>' + esc(c) + '</option>'; }).join('') + '</select></div></div>' +
        '<div id="results" aria-live="polite"></div>';
      var q = el.querySelector('#q'), fc = el.querySelector('#fc'), out = el.querySelector('#results');
      // Find a band (Dec 16, 2026): the search box goes in the top section; the For bands tile steps aside while a fan searches, so results sit right under the box.
      var top = document.getElementById('findform'), gb = top && document.querySelector('main .gotband');
      if (top){ top.innerHTML = ''; top.appendChild(el.querySelector('div.finder')); }
      // Unsigned picks show only once Heavy has signed the band up (owner, Dec 5, 2026). They have their own page
      // (unsigned-picks.html, owner Dec 7, 2026); its link shows here only once there is at least one.
      var nU = Object.keys(d.bands).filter(function(k){ return d.bands[k].unsigned && d.bands[k].signed_up && d.bands[k].songs; }).length;
      if (nU) el.insertAdjacentHTML('afterbegin', '<div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="unsigned-picks.html"><span class="tile-ico" aria-hidden="true">&#9733;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Unsigned picks (' + nU + ')</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>');
      var epsBy = {};
      d.eps.filter(function(e){ return e.status === 'live'; }).forEach(function(e){ e.songs.forEach(function(s){ (epsBy[s.v] = epsBy[s.v] || []).push(e.n); }); });
      function draw(){
        var term = q.value.trim().toLowerCase(), country = fc.value, onlyU = false;   // unsigned picks have their own page now (owner, Dec 7, 2026)
        if (gb) gb.hidden = !!(term || country);
        var bandsOk = {};
        Object.keys(d.bands).forEach(function(k){
          var b = d.bands[k];
          if (country && b.country !== country) return;
          if (onlyU && !(b.unsigned && b.signed_up)) return;
          bandsOk[k] = b;
        });
        if (!term){
          var keys = Object.keys(bandsOk).filter(function(k){ return bandsOk[k].songs; }).sort(function(a, b){ return bandsOk[a].name.localeCompare(bandsOk[b].name); });
          // Owner (Nov 29, 2026): "When joined with me, bands first." Bands with a signed merch deal lead the page, labeled openly as the HeavyMusix Bloodline (decision #1; renamed from "Partner" Dec 1, 2026).
          var ours = keys.filter(function(k){ return bandsOk[k].merch_deal; });
          var oursHtml = ours.length ? '<h2 class="sub">The HeavyMusix Bloodline</h2><p class="muted">Rock is in our blood.&trade; Signed and unsigned bands that sell their merch through HeavyMusix. <a href="about.html#bloodline">What Bloodline bands get</a></p><ul class="az">' + ours.map(function(k){
            var b = bandsOk[k];
            return '<li><a href="bands/' + esc(k) + '.html">' + esc(b.name) + '</a> <span class="badge">HeavyMusix Bloodline</span><span class="wsrc">' + esc(where(b) || '') + '</span></li>';
          }).join('') + '</ul>' : '';
          // A-Z jump letters (owner, Dec 1, 2026): tap a letter instead of scrolling 170+ bands; each letter is a tap-to-open group (Dec 2, 2026).
          var letterOf = function(k){ var c = bandsOk[k].name.replace(/^the\s+/i, '').charAt(0).toUpperCase(); return /[A-Z]/.test(c) ? c : '#'; };
          var groups = {}, order = [];
          keys.forEach(function(k){ var L = letterOf(k); if (!groups[L]){ groups[L] = []; order.push(L); } groups[L].push(k); });
          order.sort(function(a, b){ return a === '#' ? -1 : b === '#' ? 1 : a.localeCompare(b); });
          var idOf = function(L){ return 'az-' + (L === '#' ? 'num' : L); };
          var jump = '<nav class="azjump" id="azjump" aria-label="Jump to a letter">' + order.map(function(L){ return '<a href="#' + idOf(L) + '">' + L + '</a>'; }).join('') + '</nav>';
          out.innerHTML = oursHtml + '<h2 class="sub">' + keys.length + ' bands A&ndash;Z</h2>' + jump + order.map(function(L){
            return '<details class="azgroup" id="' + idOf(L) + '"' + (L === order[0] ? ' open' : '') + '><summary><span class="azl">' + L + '</span> ' + groups[L].length + ' band' + (groups[L].length === 1 ? '' : 's') + '</summary><ul class="az">' + groups[L].sort(function(a, b){ return bandsOk[a].name.replace(/^the\s+/i, '').localeCompare(bandsOk[b].name.replace(/^the\s+/i, '')); }).map(function(k){
              var b = bandsOk[k];
              return '<li><a href="bands/' + esc(k) + '.html">' + esc(b.name) + '</a>' + (b.merch_deal ? ' <span class="badge">HeavyMusix Bloodline</span>' : '') + ((b.unsigned && b.signed_up) ? ' <span class="badge">Unsigned</span>' : '') + '<span class="wsrc">' + esc(where(b) || '') + '</span></li>';
            }).join('') + '</ul></details>';
          }).join('') + '<p class="totop"><a href="#main">Back to the top</a></p>';
          // Letters (Dec 2, 2026): each letter opens in place, so the list is short; a letter tap opens its group.
          var jn = out.querySelector('#azjump');
          if (jn) jn.addEventListener('click', function(e){ var a = e.target.closest('a'); if (!a) return; var g = out.querySelector(a.getAttribute('href')); if (g && g.tagName === 'DETAILS'){ e.preventDefault(); g.open = true; g.querySelector('summary').focus(); g.scrollIntoView({block: 'start'}); } });
          return;
        }
        var hits = d.catalog.filter(function(s){
          var b = bandsOk[s.b]; if (!b) return false;
          return (s.t + ' ' + b.name + ' ' + where(b)).toLowerCase().indexOf(term) > -1;
        }).sort(function(x, y){ return (bandsOk[y.b].merch_deal ? 1 : 0) - (bandsOk[x.b].merch_deal ? 1 : 0); }).slice(0, 120);   // HeavyMusix bands first
        out.innerHTML = hits.length ? '<h2 class="sub">' + hits.length + (hits.length === 120 ? '+' : '') + ' songs</h2><ul class="songs">' + hits.map(function(s){
          var b = bandsOk[s.b], ep = epsBy[s.v];
          return '<li>' + playBtn(s.v, b.name + ' – ' + s.t) + '<span class="sinfo"><strong>' + esc(s.t) + '</strong><a href="bands/' + esc(s.b) + '.html">' + esc(b.name) + '</a>' +
            ((b.unsigned && b.signed_up) ? ' <span class="badge">Unsigned</span>' : '') + '<span class="wsrc">' + esc(where(b)) + (ep ? ' &middot; Played on Show #' + ep.join(', #') : '') + '</span></span></li>';
        }).join('') + '</ul>' : '<p class="lead">Nothing matches that yet. Try a band name, a song, a city or a country.</p>';
      }
      q.addEventListener('input', draw); fc.addEventListener('change', draw);
      var pre = new URLSearchParams(location.search).get('q'); if (pre) q.value = pre;
      draw();
    });
  };

  HMX.renderBand = function(el){
    if (!el) return;
    var key = new URLSearchParams(location.search).get('b');
    data().then(function(d){
      var b = d.bands[key];
      if (!b){ el.innerHTML = '<h1>Band not found</h1><p class="lead"><a href="bands.html">Search all bands</a></p>'; return; }
      document.title = b.name + ' | HeavyMusix';
      var songs = d.catalog.filter(function(s){ return s.b === key; });
      var eps = d.eps.filter(function(e){ return e.status === 'live' && e.songs.some(function(s){ return s.b === key; }); });
      var links = b.links || {};
      var linkHtml = Object.keys(links).filter(function(k){ return links[k]; }).map(function(k){
        return '<a class="btn ghost" href="' + esc(links[k]) + '">' + esc(k === 'merch' ? 'Band merch' : k.charAt(0).toUpperCase() + k.slice(1)) + '</a>';
      }).join('');
      el.innerHTML =
        '<p class="kicker">' + ((b.unsigned && b.signed_up) ? 'HeavyMusix unsigned pick' : 'On HeavyMusix Rock') + '</p>' +
        '<h1>' + esc(b.name) + '</h1>' +
        '<p class="lead">' + esc(where(b)) + '</p>' +
        (b.bio ? '<p>' + esc(b.bio) + '</p>' : '') +
        (linkHtml ? '<div class="btns">' + linkHtml + '</div>' : '') +
        '<h2 class="sub">' + songs.length + ' song' + (songs.length === 1 ? '' : 's') + ' on HeavyMusix Rock</h2>' +
        '<ul class="songs">' + songs.map(function(s){ return '<li>' + playBtn(s.v, b.name + ' – ' + s.t) + '<span class="sinfo"><strong>' + esc(s.t) + '</strong></span></li>'; }).join('') + '</ul>' +
        (eps.length ? '<p class="wupd">Played on ' + eps.map(function(e){ return 'Show #' + e.n; }).join(', ') + '.</p>' : '');
    });
  };

  /* My bands (Dec 2, 2026): fans star bands; the list is saved ONLY in this browser
     (localStorage). No account, nothing is sent to HeavyMusix. */
  var MYKEY = 'hmx-mybandsRock';
  function myList(){ try { var v = JSON.parse(localStorage.getItem(MYKEY) || '[]'); return Array.isArray(v) ? v : []; } catch(e){ return []; } }
  function mySave(list){ try { localStorage.setItem(MYKEY, JSON.stringify(list)); return true; } catch(e){ return false; } }
  HMX.myBands = myList;
  function syncStars(){
    var keys = {}; myList().forEach(function(b){ keys[b.k] = 1; });
    document.querySelectorAll('[data-myband]').forEach(function(btn){
      var on = !!keys[btn.getAttribute('data-myband')];
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.innerHTML = on ? '&#9733;&#xFE0E; In My bands' : '&#9734;&#xFE0E; Add to My bands';
    });
  }
  function rx(name){ return new RegExp('(^|[^A-Za-z0-9])' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^A-Za-z0-9])'); }
  HMX.renderMyBands = function(el){
    if (!el) return;
    var list = myList(), hideEmpty = el.hasAttribute('data-hide-empty');
    if (!list.length){
      if (hideEmpty){ el.hidden = true; el.innerHTML = ''; return; }
      el.hidden = false;
      el.innerHTML = '<div class="mybands-empty"><h2 class="sub">My bands</h2><p class="muted">Tap &#9734;&#xFE0E; <strong>Add to My bands</strong> on any band page to keep your favorites here, with their Arizona shows and news. Saved only on this device. No account, nothing sent to us.</p></div>';
      return;
    }
    var today = new Date(Date.now() - 7 * 3600e3).toISOString().slice(0, 10);   // Arizona date
    var shows = (typeof SHOWS !== 'undefined' ? SHOWS : []).filter(function(s){ return s.date >= today; });
    var news = typeof NEWS !== 'undefined' ? NEWS : [];
    el.hidden = false;
    el.innerHTML = '<h2 class="sub">My bands</h2><ul class="mybands">' + list.map(function(b){
      var r = rx(b.n), lines = [];
      shows.filter(function(s){ return s.bands.split(',').some(function(x){ return x.trim().toLowerCase() === b.n.toLowerCase(); }); })
        .slice(0, 2).forEach(function(s){ lines.push('Live: ' + esc(s.date.slice(5).replace('-', '/')) + ' &middot; ' + esc(s.venue) + ', ' + esc(s.city)); });
      news.filter(function(m){ return r.test(m.title); }).slice(0, 2)
        .forEach(function(m){ lines.push('News: ' + (typeof slugOf === 'function' ? '<a href="news/' + esc(slugOf(m)) + '.html">' + esc(m.title) + '</a>' : esc(m.title))); });
      return '<li><a href="bands/' + esc(b.k) + '.html">' + esc(b.n) + '</a>' +
        (lines.length ? '<span class="muted">' + lines.join('<br>') + '</span>' : '<span class="muted">No Arizona shows or fresh news yet.</span>') +
        '<button type="button" class="linkbtn" data-myband-remove="' + esc(b.k) + '" aria-label="Remove ' + esc(b.n) + ' from My bands">Remove</button></li>';
    }).join('') + '</ul><p class="muted small">Saved only on this device. Nothing is sent to HeavyMusix.</p>';
  };
  function refreshAll(){ syncStars(); document.querySelectorAll('#mybands, #mybands-top').forEach(HMX.renderMyBands); }
  if (!window.__hmxMyClicks){ window.__hmxMyClicks = true; document.addEventListener('click', function(e){
    var star = e.target.closest && e.target.closest('[data-myband]');
    var rm = e.target.closest && e.target.closest('[data-myband-remove]');
    if (!star && !rm) return;
    var list = myList(), k = (star || rm).getAttribute(star ? 'data-myband' : 'data-myband-remove');
    var i = list.map(function(b){ return b.k; }).indexOf(k);
    if (i >= 0) list.splice(i, 1);
    else if (star) list.unshift({k: k, n: star.getAttribute('data-name') || k});
    if (!mySave(list) && star){ star.textContent = 'Your browser blocks saving'; return; }
    refreshAll();
  }); }
  HMX.syncStars = syncStars;
  syncStars();
  window.HMX = HMX;
})();
