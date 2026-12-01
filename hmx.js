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
        h += '<div class="card"><h3>No episodes yet</h3><p>Show #1 of the HeavyMusix Radio Show is being recorded now. When it drops, it will be right here with its full track list.</p>' +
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
        '<form class="finder" onsubmit="return false" role="search">' +
        '<label for="q">Search bands, songs, cities or countries</label>' +
        '<input id="q" type="search" placeholder="Try Death Angel, Tornado of Souls, Sweden or Arizona" autocomplete="off">' +
        '<div class="filters"><select id="fc" aria-label="Country"><option value="">All countries</option>' +
        Object.keys(countries).sort().map(function(c){ return '<option>' + esc(c) + '</option>'; }).join('') + '</select>' +
        '<label class="chk"><input type="checkbox" id="fu"> Unsigned picks only</label></div></form>' +
        '<div id="results" aria-live="polite"></div>';
      var q = el.querySelector('#q'), fc = el.querySelector('#fc'), fu = el.querySelector('#fu'), out = el.querySelector('#results');
      var epsBy = {};
      d.eps.filter(function(e){ return e.status === 'live'; }).forEach(function(e){ e.songs.forEach(function(s){ (epsBy[s.v] = epsBy[s.v] || []).push(e.n); }); });
      function draw(){
        var term = q.value.trim().toLowerCase(), country = fc.value, onlyU = fu.checked;
        var bandsOk = {};
        Object.keys(d.bands).forEach(function(k){
          var b = d.bands[k];
          if (country && b.country !== country) return;
          if (onlyU && !b.unsigned) return;
          bandsOk[k] = b;
        });
        if (!term){
          var keys = Object.keys(bandsOk).filter(function(k){ return bandsOk[k].songs; }).sort(function(a, b){ return bandsOk[a].name.localeCompare(bandsOk[b].name); });
          // Owner (Nov 29, 2026): "When joined with me, bands first." Bands with a signed merch deal lead the page, labeled openly as HeavyMusix Partners (decision #1).
          var ours = keys.filter(function(k){ return bandsOk[k].merch_deal; });
          var oursHtml = ours.length ? '<h2 class="sub">HeavyMusix Partners</h2><p class="muted">Bands that sell their merch through HeavyMusix. <a href="about.html#partners">What partners get</a></p><ul class="az">' + ours.map(function(k){
            var b = bandsOk[k];
            return '<li><a href="bands/' + esc(k) + '.html">' + esc(b.name) + '</a> <span class="badge">HeavyMusix Partner</span><span class="wsrc">' + esc(where(b) || '') + '</span></li>';
          }).join('') + '</ul>' : '';
          // A-Z jump letters (owner, Dec 1, 2026): tap a letter instead of scrolling 170+ bands.
          var letterOf = function(k){ var c = bandsOk[k].name.replace(/^the\s+/i, '').charAt(0).toUpperCase(); return /[A-Z]/.test(c) ? c : '#'; };
          var groups = {}, order = [];
          keys.forEach(function(k){ var L = letterOf(k); if (!groups[L]){ groups[L] = []; order.push(L); } groups[L].push(k); });
          order.sort(function(a, b){ return a === '#' ? -1 : b === '#' ? 1 : a.localeCompare(b); });
          var idOf = function(L){ return 'az-' + (L === '#' ? 'num' : L); };
          var jump = '<nav class="azjump" id="azjump" aria-label="Jump to a letter">' + order.map(function(L){ return '<a href="#' + idOf(L) + '">' + L + '</a>'; }).join('') + '</nav>';
          out.innerHTML = oursHtml + '<h2 class="sub">' + keys.length + ' bands A&ndash;Z</h2>' + jump + order.map(function(L){
            return '<h3 class="azletter" id="' + idOf(L) + '">' + L + ' <a class="uplink" href="#azjump">&#9650;&#xFE0E; Letters</a></h3><ul class="az">' + groups[L].sort(function(a, b){ return bandsOk[a].name.replace(/^the\s+/i, '').localeCompare(bandsOk[b].name.replace(/^the\s+/i, '')); }).map(function(k){
              var b = bandsOk[k];
              return '<li><a href="bands/' + esc(k) + '.html">' + esc(b.name) + '</a>' + (b.merch_deal ? ' <span class="badge">HeavyMusix Partner</span>' : '') + (b.unsigned ? ' <span class="badge">Unsigned</span>' : '') + '<span class="wsrc">' + esc(where(b) || '') + '</span></li>';
            }).join('') + '</ul>';
          }).join('') + '<p class="totop"><a href="#main">Back to the top</a></p>';
          return;
        }
        var hits = d.catalog.filter(function(s){
          var b = bandsOk[s.b]; if (!b) return false;
          return (s.t + ' ' + b.name + ' ' + where(b)).toLowerCase().indexOf(term) > -1;
        }).sort(function(x, y){ return (bandsOk[y.b].merch_deal ? 1 : 0) - (bandsOk[x.b].merch_deal ? 1 : 0); }).slice(0, 120);   // HeavyMusix bands first
        out.innerHTML = hits.length ? '<h2 class="sub">' + hits.length + (hits.length === 120 ? '+' : '') + ' songs</h2><ul class="songs">' + hits.map(function(s){
          var b = bandsOk[s.b], ep = epsBy[s.v];
          return '<li>' + playBtn(s.v, b.name + ' – ' + s.t) + '<span class="sinfo"><strong>' + esc(s.t) + '</strong><a href="bands/' + esc(s.b) + '.html">' + esc(b.name) + '</a>' +
            (b.unsigned ? ' <span class="badge">Unsigned</span>' : '') + '<span class="wsrc">' + esc(where(b)) + (ep ? ' &middot; Played on Show #' + ep.join(', #') : '') + '</span></span></li>';
        }).join('') + '</ul>' : '<p class="lead">Nothing matches that yet. Try a band name, a song, a city or a country.</p>';
      }
      q.addEventListener('input', draw); fc.addEventListener('change', draw); fu.addEventListener('change', draw);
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
        '<p class="kicker">' + (b.unsigned ? 'HeavyMusix unsigned pick' : 'On HeavyMusix Radio') + '</p>' +
        '<h1>' + esc(b.name) + '</h1>' +
        '<p class="lead">' + esc(where(b)) + '</p>' +
        (b.bio ? '<p>' + esc(b.bio) + '</p>' : '') +
        (linkHtml ? '<div class="btns">' + linkHtml + '</div>' : '') +
        '<h2 class="sub">' + songs.length + ' song' + (songs.length === 1 ? '' : 's') + ' on HeavyMusix Radio</h2>' +
        '<ul class="songs">' + songs.map(function(s){ return '<li>' + playBtn(s.v, b.name + ' – ' + s.t) + '<span class="sinfo"><strong>' + esc(s.t) + '</strong></span></li>'; }).join('') + '</ul>' +
        (eps.length ? '<p class="wupd">Played on ' + eps.map(function(e){ return 'Show #' + e.n; }).join(', ') + '.</p>' : '');
    });
  };
  window.HMX = HMX;
})();
