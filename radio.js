/* HeavyMusix Radio player.
   - Pinned to the corner; keeps playing while you browse the site.
   - Plays the Radio Show episodes in order and moves to the next one automatically.
     When there is no newer episode it starts over at Episode 1.
     With no episodes yet, it plays the HeavyMusix Radio playlist (24/7).
   - Fans can play any single song; when it ends, the radio picks back up. */
(function(){
  if (window.__hmxRadio) return;
  window.__hmxRadio = true;

  /* Header menus: the hamburger (site menu) and Follow (email, socials, app).
     One opens at a time. Close with the X, Escape, a click outside, or by picking something. */
  /* Order = where fans are most likely to follow. Empty href = hidden until the account is live. */
  var FOLLOW = [
    {k: 'email', name: 'Get the HeavyMusix email', note: 'Free every Tuesday: metal news and shows near you. One-click unsubscribe.', href: 'newsletter.html#join', icon: 'M3 6h18v12H3zM3 6l9 7 9-7'},
    {k: 'instagram', name: 'Instagram', note: '@heavymusix', href: 'https://www.instagram.com/heavymusix/', icon: 'M4 8h3l2-3h6l2 3h3v11H4zM12 10a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z'},
    {k: 'tiktok', name: 'TikTok', note: '@heavymusix', href: 'https://www.tiktok.com/@heavymusix', icon: 'M14 4v10.5a3.5 3.5 0 1 1-3-3.46M14 4c.5 2.5 2.5 4 5 4'},
    {k: 'youtube', name: 'YouTube', note: '@HeavyMusix', href: 'https://www.youtube.com/@HeavyMusix', icon: 'M8 5v14l11-7z'},
    {k: 'facebook', name: 'Facebook', note: 'HeavyMusix', href: 'https://www.facebook.com/profile.php?id=61597692933742', icon: 'M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8.5a.5.5 0 0 1 .5-.5z'},
    {k: 'threads', name: 'Threads', note: '@heavymusix', href: 'https://www.threads.com/@heavymusix', icon: 'M16 12a4 4 0 1 1-1.2-2.8M16 9v4.5a2.5 2.5 0 0 0 5 0V12a9 9 0 1 0-3.5 7.1'},
    {k: 'reddit', name: 'Reddit', note: 'r/HeavyMusix', href: 'https://www.reddit.com/r/HeavyMusix/', icon: 'M4 14.5a8 5 0 1 0 16 0a8 5 0 1 0-16 0M12 9.5l1.2-5 4 1M9 14h.01M15 14h.01M9.5 17c1.5.8 3.5.8 5 0'},
    {k: 'bluesky', name: 'Bluesky', note: '@heavymusix.com', href: 'https://bsky.app/profile/heavymusix.com', icon: 'M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z'},
    {k: 'x', name: 'X', note: '@HeavyMusix', href: '', icon: 'M5 4l14 16M19 4L5 20'},
    {k: 'discord', name: 'Discord', note: 'Coming soon', href: '', icon: 'M4 5h16v10H9l-5 4z'}
  ];
  /* Email box inside the Join free panel (Dec 26, 2026; Heavy: "do what has to be done to get ... email list"). Tapping Join free
     used to show a menu of links off our site, with the email form one more tap and page away: 2 fans, 0 sign-up taps in a week.
     Sends only the email address to the same confirm-by-email list as newsletter.html; if that fails, the full page opens. */
  var SIGNUP = 'https://30fca79f.sibforms.com/serve/MUIFAHFPPTTndp_xDILGvRpWTQeLUCB6yhpGYwt2lPJ2nlMagXgNOg_gE4Wj8abuD9FZaJuwwzyXBbwrtuU7eg7I_xPua-172m60leXIIFm9PpJ0HWMAPMDTgvgyfJIBZ-sA97CYJV2HLJR1pZNuP_FQyW0scEmuEZeZmNm7wIpJKLUEIqo6yPTMrauqfWcwTk8pt6b0xUqERXbLtw==';
  var JOINBOX = '<form class="joinform panjoin" method="post" novalidate><label for="pj-email">Metal shows and big stories, every Tuesday. Free.</label>' +
    '<input class="joinin" id="pj-email" type="email" name="EMAIL" required autocomplete="email" inputmode="email" placeholder="you@email.com">' +
    '<button type="submit" class="joinbtn">Join free</button>' +
    '<input type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" aria-hidden="true" class="joinhp" aria-label="Leave this empty"><input type="hidden" name="locale" value="en"><input type="hidden" name="html_type" value="simple">' +
    '<p class="joinfine">Every Tuesday: big stories and shows near you. Leave in one click. We never sell or share your email. <a href="privacy.html">Privacy</a></p>' +
    '<p class="joinmsg" role="status" aria-live="polite"></p></form>';
  /* The email box itself, right on the page, not a link to another page (Dec 28, 2026: nobody was signing up because the box sat
     one page away; the "3 started, 0 finished" of Dec 27 was our own counter, not people). <div data-joinbox="story"></div> */
  function joinBoxes(){
    document.querySelectorAll('[data-joinbox]').forEach(function(d){
      if (d.firstChild) return;
      var k = d.getAttribute('data-joinbox');
      d.innerHTML = JOINBOX.replace(/pj-email/g, 'jb-' + k);
      var f = d.querySelector('form'); f.dataset.from = k; f.dataset.s = '1';
      /* Ask in the words of the page the fan is on (Dec 30, 2026; Heavy: "Our goal is audience ... learn and adjust"). Publishers
         grew sign-ups most by matching the ask to what the reader is looking at. Every line stays true to what the Tuesday email
         holds (the week's big stories, new tours, shows near you). Counted as join-start/join-sent by page type below.
         Check Jan 13 in social/growth_log.json. Undo: delete this block. */
      try {
        var lb = f.querySelector('label'), path = location.pathname, gen = document.documentElement.getAttribute('data-side') === 'rock' ? 'rock' : 'metal', h1 = document.querySelector('main h1'), nm = h1 ? h1.textContent.trim() : '';
        if (/\/bands\/[^\/]+\.html$/.test(path) && nm && nm.length < 40){
          lb.textContent = 'Into ' + nm + '? Get the week\u2019s biggest ' + gen + ' stories and new tours, free every Tuesday.'; f.dataset.from = 'band';
        } else if (/\/news\//.test(path)){
          lb.textContent = 'Liked this story? Get the week\u2019s best ones in one free email, every Tuesday.'; f.dataset.from = 'story';
        } else if (k === 'say'){
          lb.textContent = 'Thanks for having your say. Get the week\u2019s biggest ' + gen + ' stories and new tours, free every Tuesday.'; f.dataset.from = 'say';
        } else if (k === 'findband'){
          lb.textContent = 'Found a new favorite? Get the week\u2019s biggest ' + gen + ' stories and new tours, free every Tuesday.'; f.dataset.from = 'findband';
        } else if (k === 'arizona'){
          lb.textContent = 'Arizona metal shows and the week\u2019s big stories, in one free email every Tuesday.'; f.dataset.from = 'arizona';
        } else if (k === 'news'){
          lb.textContent = 'Don\u2019t miss a story: the week\u2019s biggest ' + gen + ' news and new tours, in one free email every Tuesday.'; f.dataset.from = 'news';
        } else if (k === 'tips'){
          lb.textContent = 'Want more like this? Get 3 tips for bands plus the week\u2019s ' + gen + ' news and shows, free every Tuesday.'; f.dataset.from = 'tips';
        } else if (/(metal|rock)-(shows|festivals)/.test(path)){
          lb.textContent = 'New ' + gen + ' shows and festival news, in one free email every Tuesday.'; f.dataset.from = 'shows';
        }
      } catch (x) {}
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', joinBoxes); else joinBoxes();
  /* The confirm button in the email lands on ?subscribed=1: say it worked (Dec 28, 2026; it used to show the plain home page). */
  function joinWelcome(){
    if (!/[?&]subscribed=1/.test(location.search)) return;
    var m = document.querySelector('main'); if (!m || document.querySelector('.joinwelcome')) return;
    var p = document.createElement('div'); p.className = 'joinwelcome'; p.setAttribute('role', 'status');
    p.innerHTML = '<div class="wrap"><strong>You\u2019re in. Welcome to the family.</strong> Your first email comes Tuesday morning.</div>';
    m.insertBefore(p, m.firstChild);
    document.querySelectorAll('[data-joinbox]').forEach(function(d){ d.innerHTML = '<p class="joindone"><strong>You\u2019re on the list.</strong> See you Tuesday.</p>'; });
    try { history.replaceState(null, '', location.pathname + location.hash); } catch (x) {}
    setTimeout(function(){ gcEvent('join-confirmed'); }, 2500);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', joinWelcome); else joinWelcome();
  /* "Shows near you" box on the show pages (Heavy, Dec 26, 2026): <div data-nearjoin="Phoenix, AZ"></div>. Same list and same one
     Tuesday email; the city is what puts that fan's local shows on top (scripts/fan_email.py). */
  function nearJoin(){
    document.querySelectorAll('[data-nearjoin]').forEach(function(d){
      if (d.firstChild) return;
      d.innerHTML = '<form class="joinform panjoin nearform" data-from="shows" method="post" novalidate><h2>Get shows near you by email</h2>' +
        '<label for="nj-email">Your email</label><input class="joinin" id="nj-email" type="email" name="EMAIL" required autocomplete="email" inputmode="email" placeholder="you@email.com">' +
        '<label for="nj-city">Your city and country</label><input class="joinin" id="nj-city" type="text" name="CITY" maxlength="60" autocomplete="address-level2" placeholder="Phoenix, USA">' +
        '<button type="submit" class="joinbtn">Send me shows</button>' +
        '<input type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" aria-hidden="true" class="joinhp" aria-label="Leave this empty"><input type="hidden" name="locale" value="en"><input type="hidden" name="html_type" value="simple">' +
        '<p class="joinfine">One free email every Tuesday: shows near your city first, then the week in metal. Leave in one click. We never sell or share your email. <a href="privacy.html">Privacy</a></p>' +
        '<p class="joinmsg" role="status" aria-live="polite"></p></form>';
      var c = d.querySelector('#nj-city'), sel = document.getElementById('mycity'); c.value = d.getAttribute('data-nearjoin') || '';
      if (sel){
        var fill = function(){ if (sel.value && !c.dataset.typed) c.value = sel.options[sel.selectedIndex].text.replace(/\s*\(\d+\)$/, ''); };
        c.addEventListener('input', function(){ c.dataset.typed = '1'; }); sel.addEventListener('change', fill); setTimeout(fill, 400);
      }
      d.querySelector('form').dataset.s = '1';
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', nearJoin); else nearJoin();
  document.addEventListener('focusin', function(e){
    var f = e.target.closest && e.target.closest('input.joinin') && e.target.closest('.panjoin');
    if (f && f.dataset.s === '1'){ f.dataset.s = '2'; gcEvent('join-start/' + (f.dataset.from || 'panel')); }
  });
  /* The player never sits over a join box (Dec 30, 2026; Heavy: "keep pushing it making it easier"). On phones the open player
     covered the Send button while a fan typed (metal-shows.html, "Send me shows"). While someone is in a join box on a small
     screen, the player slides down out of the way (still playing) and comes back once they are done. */
  /* Room under the page for the player (Dec 30, 2026; Heavy: "check every place to follow sign subscribe isn't having a issue like
     the player"). With the player open, the end of every page (footer "Follow us", the last email box) could not scroll out from
     under it. A spacer as tall as the player sits at the end of the page whenever the player is docked at the bottom. */
  setInterval(function(){
    var d = document.getElementById('hmx-dock'), s = document.getElementById('hmx-dockspace'), h = 0;
    if (d && !document.body.classList.contains('popout') && !d.classList.contains('big')){
      var r = d.getBoundingClientRect();
      if (r.width && r.left >= 0 && r.bottom >= innerHeight - 40 && r.top < innerHeight) h = Math.round(innerHeight - r.top + 16);
    }
    if (!h){ if (s) s.style.height = '0px'; return; }
    if (!s){ s = document.createElement('div'); s.id = 'hmx-dockspace'; s.setAttribute('aria-hidden', 'true'); }
    var ft = document.querySelector('footer.site');
    if (s.parentNode !== document.body || (ft && (ft.compareDocumentPosition(s) & 2))) document.body.appendChild(s);   // always below the footer
    if (dockAway && d.style.transform) return;   // player slid away while typing: keep the room as it was
    s.style.height = h + 'px';
  }, 700);
  var dockAway = 0;
  function dockSlide(away){
    var d = document.getElementById('hmx-dock'); if (!d) return;
    d.style.transition = 'transform .25s ease';
    d.style.transform = away ? 'translateY(calc(100% + 24px))' : '';
  }
  document.addEventListener('focusin', function(e){
    if (innerWidth > 700 || !(e.target.closest && e.target.closest('.panjoin, #joinform'))) return;
    clearTimeout(dockAway); dockSlide(true);
  });
  document.addEventListener('focusout', function(){
    clearTimeout(dockAway);
    dockAway = setTimeout(function(){
      var a = document.activeElement;
      if (!(a && a.closest && a.closest('.panjoin, #joinform'))) dockSlide(false);
    }, 1200);   // long enough for the tap on Join to land before the player comes back
  });
  document.addEventListener('submit', function(e){
    var f = e.target.closest && e.target.closest('.panjoin'); if (!f) return;
    e.preventDefault();
    var from = f.dataset.from || 'panel', i = f.querySelector('.joinin'), b = f.querySelector('.joinbtn'), m = f.querySelector('.joinmsg');
    if (!i.value || !i.checkValidity()){ m.textContent = 'Type your email address, like you@email.com.'; i.focus(); return; }
    var cy = f.querySelector('[name=CITY]'); if (cy) cy.value = cy.value.trim().replace(/(^|[\s,(-])([a-z])/g, function(x, p, l){ return p + l.toUpperCase(); });   // "phoenix" -> "Phoenix", so the email finds the right shows
    gcEvent('signup-click/' + from); b.disabled = true; m.textContent = 'One second\u2026';
    fetch(SIGNUP + '?isAjax=1', {method: 'POST', body: new FormData(f)}).then(function(r){ return r.json(); }).then(function(j){
      if (j && j.success){
        gcEvent('join-sent/' + from);
        var li = f.parentNode; li.innerHTML = '<p class="joindone" role="status" tabindex="-1"><strong>Almost in! Check your email.</strong> Tap the link we just sent you to finish. Not there? Look in Spam or Promotions.</p>';
        li.firstChild.focus();
      } else { b.disabled = false; m.textContent = (j && (j.message || (j.errors && j.errors.EMAIL))) || 'That didn\u2019t work. Check your email address and try again.'; }
    }).catch(function(){ gcEvent('join-fallback/' + from); location.href = (document.documentElement.getAttribute('data-side') === 'rock' ? '/rock' : '') + '/newsletter.html#join'; });
  });
  function hdr(){ return document.querySelector('header.site'); }
  function followPanel(){
    var h = hdr(); if (!h) return null;
    var p = document.getElementById('hmx-follow');
    if (p && h.contains(p)) return p;
    p = document.createElement('div');
    p.id = 'hmx-follow'; p.className = 'followpanel'; p.hidden = true;
    p.setAttribute('role', 'region'); p.setAttribute('aria-labelledby', 'hmx-follow-h');
    var svg = function(d){ return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + d + '"/></svg>'; };
    // Only live accounts show; "Coming soon" rows were dead ends (5 of 9 on Nov 29, 2026). Fill in href to make one appear.
    p.innerHTML = '<p class="followh" id="hmx-follow-h">Join HeavyMusix, free</p><ul>' + FOLLOW.filter(function(f){ return f.href; }).map(function(f){
      var inner = svg(f.icon) + '<span><strong>' + f.name + '</strong><small>' + f.note + '</small></span>';
      if (!f.href) return '<li class="f-' + f.k + ' is-soon"><span class="frow" aria-disabled="true">' + inner + '</span></li>';
      if (f.k === 'email') return '<li class="f-email f-join">' + JOINBOX + '</li>';   // the email box itself, not a link to another page
      var out = /^https?:/.test(f.href);
      return '<li class="f-' + f.k + '"><a class="frow" href="' + f.href + '"' + (out ? ' target="_blank" rel="noopener" aria-label="' + f.name + ' ' + f.note + ' (opens a new tab)"' : '') + '>' + inner + (out ? '<span class="fout" aria-hidden="true">&#8599;</span>' : '') + '</a></li>';
    }).join('') +
    '<li class="f-app"><button type="button" class="frow" data-install>' + svg('M12 3v11M7 10l5 5 5-5M4 20h16') + '<span><strong>Get the app</strong><small>HeavyMusix Radio on your home screen</small></span></button></li></ul>' +
    '<p class="followfine">Free, always. Unfollow or unsubscribe any time, no questions asked.</p>';
    h.querySelector('.wrap').appendChild(p);
    return p;
  }
  function setBtns(sel, open, labels){
    document.querySelectorAll(sel).forEach(function(b){
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (labels) b.setAttribute('aria-label', open ? labels[1] : labels[0]);
    });
  }
  function closeMenus(focusBack){
    var h = hdr(); if (!h) return;
    var wasMenu = h.classList.contains('open'), wasFollow = h.classList.contains('following');
    h.classList.remove('open', 'following');
    var p = document.getElementById('hmx-follow'); if (p) p.hidden = true;
    setBtns('.navtoggle', false, ['Open menu', 'Close menu']);
    setBtns('[data-follow]', false);
    if (focusBack){
      var b = wasMenu ? h.querySelector('.navtoggle') : wasFollow ? h.querySelector('.followbtn') : null;
      if (b) b.focus();
    }
  }
  function openMenu(){
    var h = hdr(); if (!h) return;
    closeMenus(false);
    h.classList.add('open');
    setBtns('.navtoggle', true, ['Open menu', 'Close menu']);
    var n = h.querySelector('nav.main'); if (n) n.scrollTop = 0;
  }
  function openFollow(from){
    var h = hdr(); if (!h) return;
    closeMenus(false);
    var p = followPanel(); if (!p) return;
    h.classList.add('following'); p.hidden = false;
    setBtns('[data-follow]', true);
    if (from && !h.contains(from)) window.scrollTo(0, 0);   // opened from a button lower on the page: show the panel under the banner
    var pj = p.querySelector('.panjoin');   // computers: cursor in the email box; phones: no surprise keyboard
    var first = (pj && window.matchMedia('(hover: hover)').matches && pj.querySelector('.joinin')) || p.querySelector('button,a'); if (first) first.focus({preventScroll: true});
    if (pj && !pj.dataset.s) pj.dataset.s = '1';
  }
  /* Club info on tap (owner, Dec 20, 2026: "Pick a city bands show up click the date and band or vice versa and club data
     comes up"): tapping anywhere on a show row (date, band or club name) opens or closes that show's Club info panel.
     Links, buttons and the panel itself keep working as normal. */
  document.addEventListener('click', function(e){
    if (!e.target.closest || e.target.closest('a,button,input,select,summary,label,.vdet,.wrun')) return;
    var row = e.target.closest('.srow'); if (!row) return;
    var d = row.querySelector('details.vdet'); if (!d) return;
    d.open = !d.open;
    if (d.open){ var s = d.querySelector('summary'); if (s) s.focus({preventScroll: true}); }
  });
  /* Back office (owner, Dec 20, 2026): count, with no cookies and nothing personal, how many people tap the email
     sign-up, open Follow and tap each platform, so we can see which steps turn visitors into fans. */
  document.addEventListener('click', function(e){
    if (!e.target.closest) return;
    var a = e.target.closest('a[href*="sibforms.com"]');
    if (a){ gcEvent('signup-click/' + (location.pathname.replace(/^\/|\.html$/g, '') || 'home')); return; }
    var fr = e.target.closest('.followpanel li[class^="f-"] a');
    if (fr){ gcEvent('follow-tap/' + fr.parentNode.className.replace(/^f-|\s.*$/g, '')); return; }
    if (e.target.closest('[data-follow]')) gcEvent('follow-open');
  }, true);
  document.addEventListener('click', function(e){
    if (!e.target.closest) return;
    var h = hdr(); if (!h) return;
    var t = e.target.closest('.navtoggle');
    if (t){ h.classList.contains('open') ? closeMenus(false) : openMenu(); return; }
    var f = e.target.closest('[data-follow]');
    if (f){ e.preventDefault(); h.classList.contains('following') && h.contains(f) ? closeMenus(false) : openFollow(f); return; }
    if (!h.classList.contains('open') && !h.classList.contains('following')) return;
    if (e.target.closest('nav.main a, .followpanel a, .followpanel button:not(.joinbtn)') || !e.target.closest('header.site')) closeMenus(false);
  });
  document.addEventListener('keydown', function(e){
    var h = hdr();
    if (e.key === 'Escape' && h && (h.classList.contains('open') || h.classList.contains('following'))) closeMenus(true);
  });
  /* Keyboard users who Tab past the end of an open menu leave it closed behind them. */
  document.addEventListener('focusin', function(e){
    var h = hdr();
    if (h && (h.classList.contains('open') || h.classList.contains('following')) && !h.contains(e.target) && !e.target.closest('#hmx-app')) closeMenus(false);
  });
  var POPW = 232, POPH = 350;   // pop-out window: just big enough for the 200x200 video plus the buttons
  var PL = 'PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M';
  var player = null, ready = false, pending = null;
  var mode = null;          // {kind:'radio'} | {kind:'episode', i} | {kind:'song', v, label}
  var episodes = null;      // live episodes, oldest first

  /* Pop-out player: a separate small window (player.html) that keeps playing
     after the fan leaves heavymusix.com or closes its tab. */
  var POPOUT = !!window.HMX_POPOUT;
  var ALIVE = 'hmxPopoutAlive';
  var chan = null;
  try { chan = new BroadcastChannel('hmx-radio'); } catch (x) {}
  function popoutAlive(){
    if (POPOUT) return false;
    // Background windows may slow their timers, so allow a long gap; the window clears this when it closes.
    try { return Date.now() - Number(localStorage.getItem(ALIVE) || 0) < 90000; } catch (x) { return false; }
  }
  var waiting = {};
  /* Send a request to the pop-out window. If it does not answer within 1.5 s (closed or crashed),
     forget it and run the request here instead, so a click always plays something. */
  function tellPopout(msg, fallback){
    if (!chan || !popoutAlive()) return false;
    msg.id = String(Math.random()).slice(2);
    waiting[msg.id] = setTimeout(function(){
      delete waiting[msg.id];
      try { localStorage.removeItem(ALIVE); } catch (x) {}
      if (fallback) fallback();
    }, 1500);
    chan.postMessage(msg);
    return true;
  }
  if (chan && !POPOUT) chan.onmessage = function(e){
    var m = e.data || {};
    if (m.ack && waiting[m.ack]){ clearTimeout(waiting[m.ack]); delete waiting[m.ack]; }
  };
  function openPopout(){
    remember();
    var w = window.open('player.html', 'hmxPlayer', 'popup,width=' + POPW + ',height=' + POPH);
    if (!w){ setLabel(' \u00b7 allow pop-ups to pop out'); return; }
    try { player.stopVideo(); player.destroy(); } catch (x) {}
    player = null; ready = false; pending = null; mode = null;
    try { sessionStorage.removeItem(KEY); } catch (x) {}   // this tab no longer holds the music
    var d = dock(); if (d) d.remove();
    var r = document.getElementById('radio');
    if (r) r.innerHTML = '<button class="playcover" type="button" onclick="startRadio()">' +
      '<span class="pc-kicker">Popped out</span>' +
      '<span class="pc-title">HeavyMusix <em>Radio</em></span>' +
      '<span class="pc-cta">The radio is playing in its own window. Keep that window open on your screen. If you minimize it, the music pauses.</span></button>';
  }

  /* YouTube's developer policies don't allow playback from a window that is minimized or not on screen (owner, Dec 22,
     2026: "Make it professional yes"). The pop-out pauses when it's hidden and picks up again when it's back. */
  if (POPOUT) (function(){
    var held = '';
    document.addEventListener('visibilitychange', function(){
      if (document.hidden){
        held = '';
        if (djPlaying()){ held = 'dj'; djAudio.pause(); }
        else try { var s = player && player.getPlayerState(); if (s === 1 || s === 3){ held = 'yt'; player.pauseVideo(); } } catch (x) {}
      } else if (held){
        var h = held; held = '';
        if (h === 'dj'){ var p = djAudio.play(); if (p && p.catch) p.catch(function(){}); }
        else try { player.playVideo(); } catch (x) {}
      }
    });
  })();
  /* Phones pause YouTube when the fan locks the screen or switches apps, but Heavy's talk breaks (our own audio) kept
     going, so the show ran ahead and then stalled on the next song (Heavy, Dec 25, 2026: "Does show end too? Can we sync
     the two?"). Now the talk break pauses with the page and both pick up together when the fan comes back. */
  if (!POPOUT) (function(){
    var held = false;
    document.addEventListener('visibilitychange', function(){
      if (!isPhone()) return;
      if (document.hidden){
        held = false;
        if (djPlaying()){ held = true; djAudio.pause(); }
        return;
      }
      if (held){ held = false; var p = djAudio.play(); if (p && p.catch) p.catch(function(){}); return; }
      // A talk break that ended while the page was hidden leaves the next song cued: start it now.
      try { if (mode && mode.kind === 'episode' && !djPlaying() && player && player.getPlayerState() === 5){ player.playVideo(); checkStarted(); } } catch (x) {}
    });
  })();

  function dock(){ return document.getElementById('hmx-dock'); }
  /* The player box counts as "on" only once the fan has pressed play (a warmed-up box waits off screen). */
  function liveDock(){ var d = dock(); return d && !d.classList.contains('warm') ? d : null; }

  /* Songs whose owners turned off playing on other sites, or that were removed (found weekly by the song check robot). */
  var BAD = {};
  fetch('show/unplayable.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : {songs: []}; })
    .then(function(d){ (d.songs || []).forEach(function(s){ BAD[s.v] = 1; }); }).catch(function(){});
  window.hmxUnplayable = function(v){ return !!BAD[v]; };

  /* A short notice at the bottom of the screen, read out by screen readers. */
  function notice(html){
    var n = document.getElementById('hmx-notice');
    if (!n){ n = document.createElement('div'); n.id = 'hmx-notice'; n.setAttribute('role', 'status'); document.body.appendChild(n); }
    n.innerHTML = html; n.classList.add('show');
    clearTimeout(n._t); n._t = setTimeout(function(){ n.classList.remove('show'); }, 8000);
  }
  function cantPlay(v, label){
    notice((label ? esc(label) + ': ' : 'That song: ') + 'the owner only allows it on YouTube. ' +
      '<a href="https://www.youtube.com/watch?v=' + encodeURIComponent(v) + '" target="_blank" rel="noopener">Play it on YouTube &#8599;</a>');
  }
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

  function loadEpisodes(){
    if (episodes) return Promise.resolve(episodes);
    return fetch('show/episodes.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : {episodes: []}; })
      .catch(function(){ return {episodes: []}; })
      .then(function(d){
        episodes = (d.episodes || []).filter(function(e){ return e.status === 'live' && e.play && e.play.length; });
        return episodes;
      });
  }
  window.hmxEpisodes = loadEpisodes;

  function setLabel(t){
    var el = document.querySelector('#hmx-dock .dock-now');
    if (el) el.textContent = t;
  }

  /* Stage on every page (owner, Dec 7, 2026: "the whole site feels like one show"): light beams and the crowd
     throwing horns behind the top section of each page. Decorative only; the home page and Arizona pages have their own. */
  function addStage(){
    var h = document.querySelector('main section.hero:not(.hm-hero):not(.az-hero)');
    if (!h || POPOUT || h.querySelector('.hm-stage')) return;
    var st = document.createElement('div'); st.className = 'hm-stage lite'; st.setAttribute('aria-hidden', 'true');
    st.innerHTML = '<i></i><i></i><i></i><b></b>';
    h.insertBefore(st, h.firstChild); h.classList.add('staged');
  }
  function markHome(){
    addStage();
    var r = document.getElementById('radio');
    if (!r || POPOUT) return;
    /* One red bar with words in every state (Dec 23, 2026: it turned into an empty red circle once the player opened,
       and never went back to Listen free after the radio was turned off). */
    var out = !liveDock() && popoutAlive();
    r.innerHTML = '<button class="playcover pc-c" type="button" onclick="' + (liveDock() ? "hmxAct('toggle')" : 'startRadio()') + '">' +
      '<span class="pc-play"><span class="pc-tri"></span></span><span class="pc-cta">' + (out ? 'Playing in its own window' : 'Listen free') + '</span></button>';
    syncActs();
  }

  function buildDock(warm){
    var d = document.createElement('aside');
    d.id = 'hmx-dock';
    d.setAttribute('aria-label', 'HeavyMusix Radio video');
    d.innerHTML =
      '<div class="dock-bar dock-top">' +
      (POPOUT ? '' : '<span class="dock-grip" title="Drag to move the video" aria-hidden="true">&#8942;&#8942;</span>') +
      '<button type="button" class="now-btn" data-act="prev" aria-label="Back" title="Back">&#9198;&#xFE0E;</button>' +
      '<button type="button" class="now-btn now-main" data-act="toggle" aria-label="Stop" title="Stop">&#9632;&#xFE0E;</button>' +
      '<button type="button" class="now-btn" data-act="next" aria-label="Forward" title="Forward">&#9197;&#xFE0E;</button>' +
      (POPOUT ? '' : '<button type="button" class="now-btn" data-act="size" aria-label="Full size video" title="Full">&#10530;&#xFE0E;</button>') +
      '<button type="button" class="now-btn now-share" data-act="share" aria-label="Share this song" title="Share">&#10548;&#xFE0E;</button>' +
      '<button type="button" class="now-btn now-more" data-act="more" aria-expanded="false" aria-controls="hmx-more" aria-label="More options" title="More">&#8943;&#xFE0E;</button>' +
      '<button type="button" class="now-btn now-off" data-act="off" aria-label="Turn the radio off" title="Off">&#10005;&#xFE0E;</button>' +
      '</div>' +
      /* Owner, Dec 4, 2026 (question 3, option 1): the YouTube Music app link lives under "More", not as its own button. */
      '<div class="dock-more" id="hmx-more" hidden>' + (POPOUT ? '' : '<button type="button" class="dock-more-link dock-pop">&#10697;&#xFE0E; Pop out (tap once in the new window to start)</button><span class="dock-more-note">Plays in its own small window while that window is on your screen. Browsers need one tap in a new window before it can play sound.</span>') + '<a class="dock-more-link" href="https://music.youtube.com/playlist?list=' + PL + '" target="_blank" rel="noopener">&#9835;&#xFE0E; Listen in the YouTube Music app &#8599;&#xFE0E;</a><span class="dock-more-note">Best for the car: open it there and press Play, not Shuffle (YouTube\'s shuffle bunches bands together; our order keeps them spaced). Playing with the screen off needs YouTube Premium.</span></div>' +
      '<div class="dock-video"><div id="hmx-yt"></div></div>';
    d.addEventListener('click', function(e){
      if (e.target.closest('.dock-pop')){ openPopout(); return; }
      var t = e.target.closest('.now-btn'); if (!t) return;
      if (t.dataset.act === 'share'){ shareSong(); return; }
      if (t.dataset.act === 'more'){ var m = d.querySelector('.dock-more'), open = m.hidden; m.hidden = !open; t.setAttribute('aria-expanded', open ? 'true' : 'false'); return; }
      act(t.dataset.act);
    });
    if (warm){   // ready and waiting off screen, so the first tap plays at once (browsers only allow sound right after a tap)
      d.classList.add('warm');
      d.style.cssText = 'position:fixed;left:-9999px;top:0;width:360px;opacity:0;pointer-events:none';
      d.setAttribute('aria-hidden', 'true'); d.inert = true;   // off screen: keep keyboard focus out of its hidden buttons
    }
    document.body.appendChild(d);
    if (!POPOUT && !warm){ makeDraggable(d); markHome(); }
    syncControls();
    var go = function(){
      player = new YT.Player('hmx-yt', {
        width: '100%', height: '100%',
        playerVars: {autoplay: 1, playsinline: 1, rel: 0, modestbranding: 1},
        events: {
          onReady: function(){ ready = true; if (pending){ var p = pending; pending = null; p(); } },
          onStateChange: onState,
          onError: onError
        }
      });
    };
    if (window.YT && YT.Player) go();
    else {
      var prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = function(){ if (prev) prev(); go(); };
      var s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; document.head.appendChild(s);
    }
  }


  /* Drag the player anywhere by its red title bar (mouse or finger). Remembers the spot. */
  function place(d, x, y){
    var w = d.offsetWidth, h = d.offsetHeight;
    x = Math.max(4, Math.min(x, window.innerWidth - w - 4));
    var floor = (POPOUT && document.getElementById('hmx-now')) ? 51 : 4;   // pop-out: never cover the bar at the bottom
    y = Math.max(4, Math.min(y, window.innerHeight - h - floor));
    d.style.left = x + 'px'; d.style.top = y + 'px';
    d.style.right = 'auto'; d.style.bottom = 'auto';
    return [x, y];
  }
  function makeDraggable(d){
    var bar = d.querySelector('.dock-bar'), start = null;
    try { var saved = JSON.parse(localStorage.getItem('hmxDockPos') || 'null'); if (saved && saved[1] > 60) place(d, saved[0], saved[1]); } catch (x) {}   // phones and computers remember where the fan put it
    bar.addEventListener('pointerdown', function(e){
      if (e.target.closest('.dock-btn, .now-btn, .dock-more')) return;
      var r = d.getBoundingClientRect();
      start = {dx: e.clientX - r.left, dy: e.clientY - r.top};
      d.classList.add('dragging');
      bar.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    bar.addEventListener('pointermove', function(e){
      if (!start) return;
      place(d, e.clientX - start.dx, e.clientY - start.dy);
    });
    function end(){
      if (!start) return;
      start = null;
      d.classList.remove('dragging');
      try { var r = d.getBoundingClientRect(); localStorage.setItem('hmxDockPos', JSON.stringify([r.left, r.top])); } catch (x) {}
    }
    bar.addEventListener('pointerup', end);
    bar.addEventListener('pointercancel', end);
    window.addEventListener('resize', function(){
      if (d.style.left){ var r = d.getBoundingClientRect(); place(d, r.left, r.top); }
    });
  }

  /* Player controls live on the pinned bar: Back, Play/Stop, Forward, Full/Small, Off.
     When the music is in the pop-out window, the bar on the site's pages remote-controls it. */
  function setBig(on){
    var d = dock(); if (!d) return;
    d.classList.toggle('big', on); document.body.classList.toggle('hmx-big', on);
    var dim = document.getElementById('hmx-dim');
    if (on && !dim){ dim = document.createElement('div'); dim.id = 'hmx-dim'; dim.addEventListener('click', function(){ setBig(false); }); document.body.insertBefore(dim, d); }
    if (!on && dim) dim.remove();
    syncControls();
  }
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && document.body.classList.contains('hmx-big')) setBig(false); });
  function togglePlay(){
    if (!mode || !player){ window.startRadio(); return; }
    if (mode.kind === 'episode' && djAudio && djAudio.src && typeof (episodes[mode.i] || {play: []}).play[mode.k] !== 'string'){
      if (djPlaying()) djAudio.pause(); else { var p = djAudio.play(); if (p && p.catch) p.catch(function(){}); }
      return;
    }
    try { if (player.getPlayerState() === 1 || player.getPlayerState() === 3) player.pauseVideo(); else player.playVideo(); } catch (x) {}
  }
  function skip(){
    if (!player || !mode){ window.startRadio(); return; }
    try {
      if (mode.kind === 'song'){ if (mode.then === 'radio') playRadio(); else startDefault(); return; }
      if (mode.kind === 'band' && atEpisodeEnd()){ startDefault(); return; }   // band's songs done: back to the radio
      if (mode.kind === 'episode'){ epStep((mode.k || 0) + 1); return; }
      if (atEpisodeEnd()){ if (mode.kind === 'radio') nextChunk(); else nextEpisode(); return; }
      player.nextVideo();
    } catch (x) {}
  }
  function back(){
    if (!player || !mode){ window.startRadio(); return; }
    try {
      if (player.getCurrentTime && player.getCurrentTime() > 8){ player.seekTo(0, true); return; }   // like a CD player: first press restarts the song
      var idx = player.getPlaylistIndex();
      if (idx > 0){ player.previousVideo(); return; }
      if (mode.kind === 'radio'){ loadChunk(chunkStart - 1); return; }
      player.seekTo(0, true);
    } catch (x) {}
  }
  function turnOff(){
    forget();
    if (POPOUT){ try { localStorage.removeItem(ALIVE); localStorage.removeItem(NOWKEY); } catch (x) {} window.close(); return; }
    try { player.stopVideo(); player.destroy(); } catch (x) {}
    player = null; ready = false; pending = null; mode = null;
    setBig(false);
    var d = dock(); if (d) d.remove();
    markHome(); refreshNow(); syncControls();
  }
  function act(cmd){
    if (!POPOUT && !mode && popoutAlive() && tellPopout({cmd: cmd}, function(){ act(cmd); })) return;
    if (cmd === 'toggle') togglePlay();
    if (cmd === 'next') skip();
    if (cmd === 'prev') back();
    if (cmd === 'size') setBig(!(dock() && dock().classList.contains('big')));
    if (cmd === 'off') turnOff();
  }
  window.hmxAct = act;
  /* On a band page the top button plays THAT band (Heavy OK'd, Dec 26, 2026: "Do it"): our posts send fans here for the band,
     and the first red button used to play the general radio. The page's own Play button shows again while something plays. */
  function bandHere(){ return document.querySelector('.bandposter [data-playband]'); }
  function syncActs(){   // the Listen free button under the scroll shows Play or Stop (owner, Dec 22, 2026: "needs to be better")
    var hb = document.querySelector('#radio .playcover.pc-c'), hs = -1;   // the home page's red bar: Listen free / Playing now, tap to stop
    if (hb && liveDock()){
      try { hs = player ? player.getPlayerState() : -1; } catch (x) {}
      var hon = !!(mode && player && (hs === 1 || hs === 3)) || djPlaying(), hc = hb.querySelector('.pc-cta'), ht = hb.querySelector('.pc-play');
      if (hc) hc.textContent = hon ? 'Playing. Tap to stop' : 'Listen free';
      if (ht) ht.style.setProperty('display', hon ? 'none' : 'inline-flex', 'important');
      hb.setAttribute('aria-label', hon ? 'Stop HeavyMusix Radio' : 'Play HeavyMusix Radio: free, no sign-up');
    }
    var b = document.getElementById('hmx-actplay'); if (!b) return;
    var st = -1; try { st = player ? player.getPlayerState() : -1; } catch (x) {}
    var on = !!(mode && player && (st === 1 || st === 3));
    b.classList.toggle('on', on);
    var bp = bandHere(), bn = bp ? bp.getAttribute('data-label') : '', nn = bp ? bp.getAttribute('data-playband').split(',').filter(Boolean).length : 0;
    var idle1 = bp ? 'Play ' + bn : 'Listen free', idle2 = bp ? nn + (nn === 1 ? ' song' : ' songs') + ', free. No sign-up.' : '24/7 metal radio. No sign-up.';
    if (bp) bp.style.display = on ? '' : 'none';
    b.querySelector('b').textContent = on ? 'Playing now' : idle1;
    b.querySelector('small').textContent = on ? 'Tap to stop' : idle2;
    b.setAttribute('aria-label', on ? 'Playing now. Tap to stop' : idle1 + '. ' + idle2);   // same words as on screen, so voice control finds it (WCAG 2.5.3, Dec 31, 2026)
  }
  function syncControls(){
    syncActs();
    var d = dock(); if (!d) return;
    var st = -1; try { st = player.getPlayerState(); } catch (x) {}
    var playing = st === 1 || st === 3 || st === -1;
    var p = d.querySelector('[data-act="toggle"]');
    if (p){ p.innerHTML = playing ? '&#9632;&#xFE0E;' : '&#9654;&#xFE0E;'; p.setAttribute('aria-label', playing ? 'Stop' : 'Play'); p.title = playing ? 'Stop' : 'Play'; }
    var z = d.querySelector('[data-act="size"]'), big = d.classList.contains('big');
    if (z){ z.innerHTML = big ? '&#10529;&#xFE0E;' : '&#10530;&#xFE0E;'; z.setAttribute('aria-label', big ? 'Small video' : 'Full size video'); z.title = big ? 'Small' : 'Full'; }
  }


  function withPlayer(fn){
    var w = dock();
    if (!w) buildDock();
    else if (w.classList.contains('warm')){
      w.classList.remove('warm'); w.style.cssText = ''; w.removeAttribute('aria-hidden'); w.inert = false;
      if (!POPOUT){ makeDraggable(w); markHome(); }
      syncControls();
    }
    var run = function(){ fn(); checkStarted(); };   // owner, Dec 6, 2026: one click = music playing, no second Play press
    if (ready) run(); else pending = run;
  }

  /* The 24/7 radio walks the WHOLE playlist (show/catalog.json, already in the rotator's
     artist-spread order) in chunks, because YouTube's embed only loads the first 200 songs
     of a playlist (a start spot past 200 fell back to song 1, so fans heard the same first
     song again and never got past song 200). Each fan's place is saved, so the next visit
     continues where they left off and nothing repeats until the whole list has played. */
  var CHUNK = 50, POS = 'hmxRadioPos';
  var catalog = null, CAT = null, chunkStart = 0;
  /* Songs first (owner, Dec 22, 2026: "Yes" to songs only, video as backup; replaces the Dec 9 videos-first rule):
     heavymusix.com plays each song's own audio upload, like the YouTube Music playlist. The official music video
     in show/videos.json ({song id: {"mv": video id}}, from the "Music videos" robot) plays only when the song
     itself won't play here; if the video fails too, the song is skipped. */
  /* The home page already asked for the band and song lists (window.HMJ in index.html): reuse that download instead of fetching 700 KB again. */
  function shared(f){ return (window.HMJ && window.HMJ.has && window.HMJ.has(f)) ? window.HMJ(f) : fetch('show/' + f, {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : null; }); }
  var VIDS = {}, MVBAD = {}, MVOF = {}, AUDBAD = {};   // AUDBAD: songs whose own upload won't play here
  var videosReady = fetch('show/videos.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : {}; })
    .then(function(d){ d = d || {}; Object.keys(d).forEach(function(v){ if (d[v] && d[v].mv){ VIDS[v] = d[v].mv; MVOF[d[v].mv] = v; } }); })
    .catch(function(){});
  function playId(v){ return (AUDBAD[v] && VIDS[v] && !MVBAD[VIDS[v]]) ? VIDS[v] : v; }
  function videoBackup(v){ return !!(VIDS[v] && !AUDBAD[v] && !MVBAD[VIDS[v]]); }   // song failed: is its official video still worth a try?
  function songId(id){ return MVOF[id] || id; }   // a video id back to its song id (song info, band, catalog)
  var catalogReady = Promise.all([shared('catalog.json'), videosReady])
    .then(function(a){ var c = a[0]; CAT = c || []; catalog = CAT.map(function(x){ return x.v; }).filter(Boolean); return catalog; })
    .catch(function(){ catalog = []; return catalog; });
  /* Pinned "now playing" bar along the bottom of every page: band, song, year and country.
     Stays when the player is closed, showing what's up next with a Listen button.
     Album and year come from show/songinfo.json (the Song info robot, MusicBrainz). */
  function TICK_HTML(cls){
    return '<div class="hmx-tick ' + cls + '" hidden><div class="tick-move"><span class="tick-text"></span><span class="tick-text" aria-hidden="true"></span></div></div>';
  }

  var SONGS = {}, INFO = {}, lastTick = '', NOWKEY = 'hmxNowText';
  catalogReady.then(function(){ (CAT || []).forEach(function(x){ if (x.v) SONGS[x.v] = x; }); orderCache = null; refreshNow(); });
  fetch('show/songinfo.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : {}; })
    .then(function(d){ INFO = d || {}; refreshNow(); }).catch(function(){});
  var BANDS = {};   // band key -> {country, ...} from show/bands.json, for the country in the scroll
  shared('bands.json')
    .then(function(d){ BANDS = d || {}; refreshNow(); }).catch(function(){});
  function cleanWords(t){   // "Wrong One to Fuck With" -> "Wrong One to F*** With", "Clusterfuck" -> "ClusterF***"-style (also scripts/show.py clean_words)
    return String(t).replace(/(mother)?(fuck|shit|cunt|bitch)/gi, function(w){ return w.charAt(0) + w.slice(1).replace(/[a-z]/gi, '*'); });
  }
  function songLine(id, fallback){   // Band - Song (Year) - Country
    id = songId(id);
    var s = SONGS[id], i = INFO[id] || {};
    var title = s ? s.t.replace(/\s*[\(\[][^\)\]]*(remaster|official|video|audio|lyric|visuali[sz]er|\bhd\b|4k|explicit)[^\)\]]*[\)\]]/gi, '').trim() : '';
    var text = s ? s.n + ' \u00b7 ' + (title || s.t) : (fallback || '');   // owner, Dec 22, 2026 (Style C): band, song and year, "Jinjer · Pisces (2016)"
    if (!text) return '';
    text = cleanWords(text);   // Heavy, Dec 27, 2026: swear words starred out on the scroll; the music plays as the band made it
    if (s && i.y && i.ok) text += ' (' + i.y + ')';   // year only once checked on a second source ("ok": true), same rule as band pages
    return text;
  }
  function bandOf(id){ var s = SONGS[songId(id)]; return s ? s.n : ''; }
  function nextId(){   // the song after the one playing (24/7 radio only)
    if (!mode || mode.kind !== 'radio') return '';
    var list = goodSongs(); if (!list.length) return '';
    return list[(radioIndex() + 1) % list.length];
  }

  function playingHere(){ try { var st = player.getPlayerState(); return st === 1 || st === 3 || st === 2; } catch (x) { return false; } }
  function nowPlaying(){
    var vd = null; try { vd = player.getVideoData && player.getVideoData(); } catch (x) {}
    var id = vd && vd.video_id; if (!id) return;
    var text = songLine(id, vd.title);
    if (!text) return;
    var next = songLine(nextId()) || bandOf(nextId()), bk = SONGS[songId(id)] && SONGS[songId(id)].b;
    setTicker(text, next, true, bk);
    if (POPOUT){ try { localStorage.setItem(NOWKEY, JSON.stringify({text: text, next: next, b: bk || '', ts: Date.now()})); } catch (x) {} }
  }

  function refreshNow(){
    lastTick = '';
    if (player && mode && playingHere()){ nowPlaying(); return; }
    if (!POPOUT && popoutAlive()){
      var n = null; try { n = JSON.parse(localStorage.getItem(NOWKEY) || 'null'); } catch (x) {}
      if (n && n.text){ setTicker(n.text, n.next || '', true, n.b); return; }
    }
    if (POPOUT) return;
    var list = goodSongs(); if (!list.length) return;
    var p = savedPos();
    if (p === null){ p = firstSpot() - 1; savePos(p); }   // new listener: pick their starting song now, so tapping plays exactly this one
    var L = list.length, id = list[((p + 1) % L + L) % L], nx = list[((p + 2) % L + L) % L];
    setTicker(songLine(id), songLine(nx) || bandOf(nx), false, SONGS[id] && SONGS[id].b);
  }

  /* "Who's this?" (owner, Dec 7, 2026): one tap from the song in the scroll to that band's page; the music keeps playing. */
  function setWho(bk){
    var bar = document.getElementById('hmx-now'); if (!bar || POPOUT) return;
    var a = bar.querySelector('.hmx-who'), ok = bk && BANDS[bk] && BANDS[bk].songs;
    if (!ok){ if (a) a.hidden = true; return; }
    if (!a){ a = document.createElement('a'); a.className = 'hmx-who'; bar.insertBefore(a, bar.querySelector('.hmx-live')); }
    a.href = 'bands/' + bk + '.html'; a.hidden = false;
    a.textContent = 'Who\u2019s this?'; a.setAttribute('aria-label', 'Who\u2019s this? Open the page for ' + (BANDS[bk].name || 'this band'));
  }
  /* Rotation in the scroll (Heavy, Dec 28, 2026: "Add more to computer scroll ... like a rotation ... promoting us
     as well both Rock and Metal"). After the song and Up next come 4 lines (2 on phones) from show/scroll.json (built daily: news, shows and our
     own promos); each time the scroll comes around it moves on to the next ones. */
  var SCROLL = [], scrollAt = 0, scrollLast = null, wideBar = window.matchMedia ? matchMedia('(min-width: 1000px)') : {matches: false};
  function scrollN(){ return wideBar.matches ? 4 : 2; }   // phones rotate two lines at a time (Heavy, Dec 28, 2026: "Does the scroll add this info as well on the phone?")
  if (!POPOUT) fetch('/show/scroll.json', {cache: 'no-cache'}).then(function(r){ if (!r.ok) throw 0; return r.json(); })
    .then(function(d){
      var n = new Date(), day = n.getFullYear() + '-' + ('0' + (n.getMonth() + 1)).slice(-2) + '-' + ('0' + n.getDate()).slice(-2);
      SCROLL = (d.metal || []).filter(function(x){ return !x.d || x.d >= day; }); refreshNow();
    }).catch(function(){});
  function scrollExtra(copy){
    if (!SCROLL.length) return '';
    var h = '';
    for (var k = 0; k < Math.min(scrollN(), SCROLL.length); k++){ var x = SCROLL[(scrollAt + k) % SCROLL.length];
      h += '<span class="tick-next tick-x"><span class="tick-label">' + esc(x.k) + '</span> <a href="' + esc(x.u) + '"' + (copy ? ' tabindex="-1"' : '') + '>' + esc(x.t) + '</a></span>'; }
    return h;
  }
  document.addEventListener('animationiteration', function(e){
    if (e.animationName !== 'hmx-tick' || SCROLL.length < 5 || !scrollLast || !e.target.closest('#hmx-now')) return;
    scrollAt = (scrollAt + scrollN()) % SCROLL.length; lastTick = ''; setTicker.apply(null, scrollLast);
  });
  function setTicker(text, next, live, bk){
    if (text) scrollLast = [text, next, live, bk];
    setWho(bk);
    var on = document.getElementById('onair-now'), onx = document.getElementById('onair-next');   // home page on-air box (Dec 2, 2026)
    if (on && text) on.textContent = text;
    if (onx && text) onx.textContent = next ? 'Up next: ' + next : '';
    var tk = document.querySelector('#hmx-now .hmx-tick');
    if (!tk || !text) return;
    var key = text + '|' + next + '|' + live;
    if (key === lastTick) return;
    lastTick = key;
    var parts = tk.querySelectorAll('.tick-text');
    var hint = 'Now playing: ' + text + (live ? '. Show the player.' : '. Play it.');   // label starts with the words on screen (WCAG 2.5.3, Dec 31, 2026)
    var line = function(copy){
      return '<button type="button" class="tick-live"' + (copy ? ' tabindex="-1"' : '') + ' aria-label="' + esc(hint) + '">' +
        '<span class="tick-label">Now playing</span> ' + esc(text) + '</button>' +
        (next ? '<span class="tick-next"><span class="tick-label">Up next</span> ' + esc(next) + '</span>' : '') + scrollExtra(copy);
    };
    parts[0].innerHTML = line(false); parts[1].innerHTML = line(true);
    tk.hidden = false;
    var liveEl = document.querySelector('.hmx-live');
    if (liveEl && live) liveEl.textContent = 'Live now: ' + text + (next ? '. Next: ' + next : '');
    tk.classList.remove('scroll');
    requestAnimationFrame(function(){
      parts[0].style.minWidth = parts[1].style.minWidth = tk.clientWidth + 'px';   // Heavy, Dec 28, 2026: it sat still on wide computer screens; short lines now fill the bar so it always moves
      var w = parts[0].offsetWidth;
      if (w){ tk.style.setProperty('--dur', Math.max(12, Math.round(w / 45)) + 's'); tk.classList.add('scroll'); }
    });
  }

  function attachBar(b){
    var h = document.querySelector('header.site');
    if (h && !POPOUT){ h.appendChild(b); document.body.classList.remove('has-now'); }   // right under the HeavyMusix banner, sticks with it
    else { document.body.appendChild(b); document.body.classList.add('has-now'); }      // pop-out window: along the bottom
  }
  function buildNowBar(){
    if (document.getElementById('hmx-now')) return;
    var b = document.createElement('div');
    b.id = 'hmx-now';
    b.setAttribute('role', 'region');
    b.setAttribute('aria-label', 'HeavyMusix Radio: now playing');
    b.innerHTML = TICK_HTML('now-tick') + '<span class="hmx-sr hmx-live" aria-live="polite"></span>';
    attachBar(b);
    /* Listen + Join under the scroll on every page (owner, Dec 22, 2026: "Add a play button on each page and a sign up
       ... below the scroll ... in a nice professional placement"). Play uses the same data-playradio handler as everywhere. */
    if (!POPOUT && !document.getElementById('hmx-acts')){
      var a = document.createElement('div'); a.id = 'hmx-acts'; a.setAttribute('role', 'group'); a.setAttribute('aria-label', 'Listen or join');
      a.innerHTML = '<button type="button" class="acts-play" id="hmx-actplay"><span class="acts-ico" aria-hidden="true"></span>' +
        '<span class="acts-txt"><b>Listen free</b> <small>24/7 metal radio. No sign-up.</small></span></button>';
      b.insertAdjacentElement('afterend', a);
    }
    window.addEventListener('storage', function(e){ if (e.key === NOWKEY || e.key === ALIVE) refreshNow(); });
    setInterval(function(){ if (!mode){ refreshNow(); syncControls(); } }, 15000);   // pop-out closed or song changed there
    refreshNow(); syncControls();
  }
  document.addEventListener('click', function(e){
    if (!e.target.closest) return;
    if (e.target.closest('.hdrsearch')){   // search icon beside Menu (owner OK'd, Dec 22, 2026): opens the menu with the cursor in search
      var hs = document.querySelector('header.site'), tg = hs && hs.querySelector('.navtoggle');
      if (hs && tg && !hs.classList.contains('open')) tg.click();
      setTimeout(function(){ var i = document.querySelector('header.site nav.main .navfind input'); if (i) i.focus(); }, 60);
      return;
    }
    if (e.target.closest('.playcover') && !(mode && player)) gcEvent('play-tap/home-hero');
    if (e.target.closest('#hmx-actplay')){
      if (!(mode && player)){ var pg = (location.pathname.split('/')[1] || 'home').replace(/\.html$/, ''); gcEvent(bandHere() ? 'play-tap/band-top' : 'play-tap/under-scroll-' + pg); }   // which pages get people to press Play
      var bh = bandHere();
      if (mode && player) togglePlay();
      else if (bh) window.hmxPlayBand(bh.getAttribute('data-playband').split(',').filter(Boolean), bh.getAttribute('data-label') || '');
      else if (!POPOUT && popoutAlive()) tellPopout({cmd: 'show'}, function(){ window.hmxPlayRadio(); });
      else window.hmxPlayRadio();
      setTimeout(syncActs, 300); setTimeout(syncActs, 1500);
      return;
    }
    if (e.target.closest('.tick-x a')) return;   // a story in the scroll opens the story, it doesn't start the radio
    var lv = e.target.closest('#hmx-now .hmx-tick, [data-playradio]');
    if (lv && !(mode && player)) gcEvent('play-tap/' + (lv.closest('#hmx-now') ? 'scroll' : lv.closest('nav.main') ? 'menu' : 'button'));   // a tap anywhere on the scroll plays the radio (or shows the player)
    if (lv){
      if (mode && player){   // already playing here: bring the player back to normal size and make sure it plays
        try { if (player.getPlayerState() !== 1) player.playVideo(); } catch (x) {}
        var d = dock(); if (d){ d.classList.remove('min'); var f = d.querySelector('.now-btn'); if (f) f.focus(); }
      } else if (!POPOUT && popoutAlive()) tellPopout({cmd: 'show'}, function(){ window.hmxPlayRadio(); });
      else window.hmxPlayRadio();
      return;
    }
  });


  /* Our own playlist: every listener gets a personal shuffle of the WHOLE song list (all songs, any size).
     Bands are spread EVENLY (same method as the YouTube reshuffle): each band's songs get evenly spaced
     spots across the pass, and a band waits up to 20 songs before playing again (bands with lots of songs
     wait a little less so they still fit), never twice in a row. Nothing repeats until every song has
     played; then it reshuffles, remembering the last bands heard so the new pass doesn't start with them.
     New songs added to the playlist slot in after the current song, away from their own band. */
  var ORDER = 'hmxOrder', ORDER_VER = 2, GAP = 20;
  function bandKey(v){ var s = SONGS[v] || {}; return s.b || (s.n || v).toLowerCase(); }
  function shuffleArr(a){ for (var i = a.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function bandSpread(ids, recent){   // recent = band keys heard just before this stretch (oldest first)
    var by = {}, bands = [];
    ids.forEach(function(v){ var b = bandKey(v); if (!by[b]){ by[b] = []; bands.push(b); } by[b].push(v); });
    var spot = {}, wait = {}, lastAt = {}, left = ids.length, pos = 0;
    bands.forEach(function(b){
      var a = shuffleArr(by[b]), n = a.length, u = Math.random();
      a.forEach(function(v, j){ spot[v] = (j + u) / n; });
      wait[b] = Math.max(1, Math.min(GAP, Math.floor(0.75 * left / n)));
    });
    (recent || []).forEach(function(b, i, r){ lastAt[b] = i - r.length; });   // negative spots: heard before this pass
    var out = [];
    while (left){
      var active = bands.filter(function(b){ return by[b].length; }), cap = active.length - 1;
      var ok = cap > 0 ? active.filter(function(b){ return !(b in lastAt) || pos - lastAt[b] - 1 >= Math.min(wait[b], cap); }) : [];
      if (!ok.length) ok = active.filter(function(b){ return lastAt[b] !== pos - 1; });
      if (!ok.length) ok = active;
      var pick = ok[0];
      ok.forEach(function(b){ if (spot[by[b][0]] < spot[by[pick][0]]) pick = b; });
      out.push(by[pick].shift()); lastAt[pick] = pos; pos++; left--;
    }
    return out;
  }
  function bandsBefore(ids, i){ return ids.slice(Math.max(0, i - GAP + 1), i + 1).map(bandKey); }   // bands of the last GAP songs up to spot i
  function slotIn(ids, v, from){   // put a new song somewhere after `from`, at least 5 songs away from its own band
    var b = bandKey(v), room = ids.length - from, at = ids.length;
    for (var t = 0; t < 40; t++){
      var c = from + Math.floor(Math.random() * Math.max(1, room)), clear = true;
      for (var k = Math.max(0, c - 5); k < Math.min(ids.length, c + 5); k++) if (bandKey(ids[k]) === b){ clear = false; break; }
      if (clear){ at = c; break; }
    }
    ids.splice(Math.min(at, ids.length), 0, v);
  }
  function personalOrder(recent){
    var all = (catalog || []).filter(function(v){ return !BAD[v]; });
    if (!all.length) return [];
    var o = null; try { o = JSON.parse(localStorage.getItem(ORDER) || 'null'); } catch (x) {}
    var ids = o && o.ids ? o.ids : null;
    if (!ids){ ids = bandSpread(all, recent); }
    else {
      var have = {}; all.forEach(function(v){ have[v] = 1; });
      ids = ids.filter(function(v){ return have[v]; });                       // drop songs removed from the playlist
      var p = savedPos(); p = p === null ? -1 : Math.min(p, ids.length - 1);
      if (o.ver !== ORDER_VER && p + 1 < ids.length)                          // order made by the old shuffle: re-deal what's left
        ids = ids.slice(0, p + 1).concat(bandSpread(ids.slice(p + 1), p >= 0 ? bandsBefore(ids, p) : []));
      var inList = {}; ids.forEach(function(v){ inList[v] = 1; });
      var fresh = all.filter(function(v){ return !inList[v]; });              // new songs: slot them in after the listener's spot
      shuffleArr(fresh).forEach(function(v){ slotIn(ids, v, Math.max(0, p + 2)); });
    }
    try { localStorage.setItem(ORDER, JSON.stringify({ids: ids, ver: ORDER_VER, made: (o && o.ids && o.made) || Date.now()})); } catch (x) {}
    return ids;
  }
  function reshuffle(prev){   // prev = the order just finished, so the new pass doesn't open with the same bands
    var recent = prev && prev.length ? bandsBefore(prev, prev.length - 1) : [];
    try { localStorage.removeItem(ORDER); } catch (x) {}
    return personalOrder(recent);
  }
  var orderCache = null;
  function goodSongs(){ if (!orderCache) orderCache = personalOrder(); return orderCache; }
  /* A brand-new listener's first song is one nearly every metalhead knows (owner, Dec 22, 2026: "Do what is best");
     it used to be any song at random. After it, their own mix carries on as before. Only songs already on the radio:
     the opener trades places with the song at a random spot in their order, clear of its own band. */
  var OPENERS = ['Z3LRHlUDClk','a_ITtP033RI','sYXz3vZvtL8','wBzFgGn8g2Y','Gy3BOmvLf2w','hVJ4rYjUgX4','4s1gBIVOTtk',
    'ADu6Va8y3QU','bexwj3gTiBg','WdoXZf-FZyA','w6J8wVYEhfE','B2lmOei7qfk','zgychWIo6UA','sI_PQZvz5js'];   // Metallica, Maiden, Slayer, Priest, Dio, Megadeth, Lamb of God, Slipknot, Gojira, Exodus
  function firstSpot(){
    var list = goodSongs(), n = list.length; if (n < 2) return 0;
    var far = function(v, at, skip){   // no song by the same band within GAP spots of `at`
      var b = bandKey(v);
      for (var d = -GAP; d <= GAP; d++){ var k = ((at + d) % n + n) % n; if (k !== at && k !== skip && bandKey(list[k]) === b) return false; }
      return true;
    };
    var picks = shuffleArr(OPENERS.filter(function(v){ return list.indexOf(v) >= 0; })), r = 0;
    for (var t = 0; picks.length && t < 200; t++){
      var v = picks[t % picks.length], j = list.indexOf(v);
      r = Math.floor(Math.random() * n);
      if (r !== j && (!far(v, r, j) || !far(list[r], j, r))) continue;
      list[j] = list[r]; list[r] = v;
      try { localStorage.setItem(ORDER, JSON.stringify({ids: list, ver: ORDER_VER, made: Date.now()})); } catch (x) {}
      return r;
    }
    return picks.length ? list.indexOf(picks[0]) : Math.floor(Math.random() * n);
  }
  function savedPos(){ try { var p = JSON.parse(localStorage.getItem(POS) || 'null'); return p && typeof p.i === 'number' ? p.i : null; } catch (x) { return null; } }
  function savePos(i){ try { localStorage.setItem(POS, JSON.stringify({i: i, ts: Date.now()})); } catch (x) {} }
  function radioIndex(){ try { return chunkStart + Math.max(0, player.getPlaylistIndex()); } catch (x) { return chunkStart; } }
  function loadChunk(from, startSeconds){
    var list = goodSongs();
    if (!list.length){   // no catalog: fall back to the playlist itself (first 200 only)
      player.loadPlaylist({list: PL, listType: 'playlist', index: 0});
      player.setLoop(true); return;
    }
    if (from >= list.length){ orderCache = reshuffle(list); list = orderCache; from = 0; savePos(-1); }   // heard every song: new full shuffle
    from = ((from % list.length) + list.length) % list.length;
    chunkStart = from;
    var ids = list.slice(from, from + CHUNK).map(playId);
    player.setLoop(false);
    player.loadPlaylist(ids, 0, startSeconds || 0);
    savePos(from);
  }
  function nextChunk(){ loadChunk(chunkStart + ((player.getPlaylist() || []).length || CHUNK)); }
  function playRadio(){
    mode = {kind: 'radio'};
    catalogReady.then(function(){
      withPlayer(function(){
        var p = savedPos();
        // New listener: start on a famous song (firstSpot). Returning listener: carry on from their place.
        loadChunk(p !== null ? p + 1 : firstSpot());
        setLabel(' · 24/7 playlist');
      });
    });
  }

  /* The Radio Show (owner, Dec 20, 2026: "Songs play on yt but the dj from the site"): an episode's "play" list mixes
     YouTube song ids (strings, the bands' own uploads) with Heavy's talk breaks, {"a": "show/clips/E001-01.mp3"},
     which play from heavymusix.com in a plain audio element while the YouTube player waits. One item at a time. */
  var djAudio = null;
  function djStop(){ if (djAudio){ try { djAudio.pause(); } catch (x) {} } }
  function djPlaying(){ return !!(djAudio && !djAudio.paused && !djAudio.ended); }
  function epStep(k, t){
    if (!mode || mode.kind !== 'episode' || !episodes || !episodes[mode.i]) return;
    var ep = episodes[mode.i], list = ep.play;
    if (k >= list.length){ nextEpisode(); return; }
    mode.k = k;
    var it = list[k];
    setLabel(' · Show #' + ep.n);
    if (typeof it === 'string'){
      djStop();
      if (BAD[it]){ epStep(k + 1); return; }
      withPlayer(function(){
        player.setLoop(false);
        var cued = false;   // cued while Heavy was talking: start it right away, no loading gap
        try { var vd = player.getVideoData && player.getVideoData(); cued = !t && player.getPlayerState() === 5 && vd && vd.video_id === playId(it); } catch (x) {}
        if (cued) player.playVideo(); else player.loadVideoById({videoId: playId(it), startSeconds: t || 0});
      });
      return;
    }
    try { if (player && player.pauseVideo) player.pauseVideo(); } catch (x) {}
    var nx = list[k + 1];   // get the next song ready on YouTube while the talk break plays
    if (typeof nx === 'string' && !BAD[nx]) withPlayer(function(){ try { player.cueVideoById(playId(nx)); } catch (x) {} });
    if (!djAudio){
      djAudio = new Audio(); djAudio.preload = 'auto';
      djAudio.addEventListener('ended', function(){ if (mode && mode.kind === 'episode') epStep((mode.k || 0) + 1); });
      djAudio.addEventListener('error', function(){ if (mode && mode.kind === 'episode') epStep((mode.k || 0) + 1); });   // a missing clip never stops the show
      djAudio.addEventListener('playing', function(){ trackListening(); syncControls(); });
      djAudio.addEventListener('pause', syncControls);
    }
    djAudio.src = it.a;
    try { djAudio.currentTime = t || 0; } catch (x) {}
    var p = djAudio.play(); if (p && p.catch) p.catch(function(){});
  }
  function playEpisode(i){
    loadEpisodes().then(function(eps){
      if (!eps.length){ playRadio(); return; }
      i = ((i % eps.length) + eps.length) % eps.length;
      mode = {kind: 'episode', i: i, k: 0};
      epStep(0);
    });
  }

  function startDefault(){
    loadEpisodes().then(function(eps){
      if (eps.length) playEpisode(eps.length - 1);   // newest episode first
      else playRadio();                                // no episodes yet: the playlist
    });
  }

  var errors = 0;
  function nextEpisode(){
    var next = mode.i + 1;
    playEpisode(next >= episodes.length ? 0 : next);   // next episode, or start over at #1
  }
  function atEpisodeEnd(){
    var idx = player.getPlaylistIndex(), list = player.getPlaylist() || [];
    return idx >= list.length - 1;
  }
  /* Listening numbers (owner, Dec 20, 2026: own stream and label deals one day need real listener numbers).
     Anonymous GoatCounter events, no personal data: "listen-start" once per page when music first plays,
     "listen-30min/<n>" for the n-th 30 minutes actually playing (numbered, since GoatCounter counts each event name
     once per visitor). scripts/visitor_stats.py adds them up: blocks x 0.5 = listening hours; hours / 24 = average
     listeners at any moment, the number the own-stream switch and label talks need. */
  var listenStarted = false, listenSecs = 0, listenTimer = null;
  function notCounted(){
    // Owner, Dec 20, 2026: "Don't include me or the bots". His browsers carry skipgc (no-count.html) and his home IP
    // is ignored by GoatCounter; robots (automated browsers) are skipped here too, on top of GoatCounter's own bot filter.
    try { if (localStorage.getItem('skipgc') === 't') return true; } catch (x) {}
    var n = navigator || {};
    return !!(n.webdriver || window.Cypress || window.__nightmare || window.callPhantom || window._phantom ||
              /bot|crawl|spider|headless|lighthouse|preview/i.test(n.userAgent || ''));
  }
  function trackListening(){
    if (notCounted()) return;
    var side = /^\/rock(\.html|\/|$)/.test(location.pathname) ? 'rock' : 'metal';   // Dec 29, 2026: which side the listening is on (Heavy asked)
    if (!listenStarted){ listenStarted = true; gcEvent('listen-start'); gcEvent('side-start/' + side); }
    if (listenTimer) return;
    listenTimer = setInterval(function(){
      try { if (!player || player.getPlayerState() !== 1) return; } catch (x) { return; }
      listenSecs += 15;
      if (listenSecs % 1800 === 0) gcEvent('listen-30min/' + (listenSecs / 1800));
      // Dec 24, 2026 (Heavy's first goal: 100 listening hours a week): a 5-minute tick too, so short listens count.
      if (listenSecs % 300 === 0) { gcEvent('listen-5min/' + (listenSecs / 300)); gcEvent('side-5min/' + side + '/' + (listenSecs / 300)); }
    }, 15000);
  }
  /* The short "what you get" videos on our pages (Heavy, Dec 26, 2026): only one thing plays at a time. The video stops the
     radio, and the radio stops the video (in onState). Counted once per page view, anonymously. */
  /* Music that was on before the video picks up again by itself when the video ends or the fan opens another page (Heavy,
     Dec 26, 2026: "Can after video the player continue automatically?"). It never starts music that wasn't playing. */
  var promoHeld = '';
  function promoDone(){
    var h = promoHeld; promoHeld = ''; if (!h || !mode) return;
    if (h === 'dj'){ var p = djAudio && djAudio.play(); if (p && p.catch) p.catch(function(){}); }
    else try { player.playVideo(); } catch (x) {}
  }
  document.addEventListener('ended', function(e){ if (e.target && e.target.matches && e.target.matches('video[data-promo]')) promoDone(); }, true);
  document.addEventListener('play', function(e){
    var v = e.target; if (!v || !v.matches || !v.matches('video[data-promo]')) return;
    v.onpause = function(){ if (!v.isConnected) promoDone(); };   // the page changed while it played
    if (djPlaying()){ promoHeld = 'dj'; djAudio.pause(); }
    else try { var s = player && player.getPlayerState(); if (s === 1 || s === 3){ promoHeld = 'yt'; player.pauseVideo(); } } catch (x) {}
    if (!v.dataset.counted){ v.dataset.counted = '1'; gcEvent('promo-play/' + v.getAttribute('data-promo')); }
  }, true);
  function onState(e){
    if (e.data === 1) djStop();   // a song (or anything on YouTube) started: no talk break plays over it
    if (e.data === 1) promoHeld = '';
    if (e.data === 1) document.querySelectorAll('video[data-promo]').forEach(function(v){ v.pause(); });
    if (e.data === 1) trackListening();
    if (e.data === 1 && mode && mode.kind === 'radio') savePos(radioIndex());
    if (e.data === 1) nowPlaying();
    syncControls();
    if (e.data === 1){ errors = 0; tapHint(false); }
    if (e.data !== 0 || !mode) return;               // 0 = ended
    if (mode.kind === 'song'){ if (mode.then === 'radio') playRadio(); else startDefault(); return; }
    if (mode.kind === 'band' && atEpisodeEnd()){ startDefault(); return; }
    if (mode.kind === 'episode'){ epStep((mode.k || 0) + 1); return; }
    if (mode.kind === 'radio' && atEpisodeEnd()) nextChunk();
  }

  /* A song that won't play (removed, private, or not allowed on other sites): skip to the next one. */
  function onError(){
    if (!mode) return;
    errors++;
    if (mode.kind === 'song'){
      var v = mode.v;
      if (videoBackup(v)){ AUDBAD[v] = 1; errors--; withPlayer(function(){ player.loadVideoById(VIDS[v]); }); return; }   // the song won't play here: its official video instead
      BAD[v] = 1; cantPlay(v, mode.label);
      startDefault(); return;
    }
    if (errors > 10){ setLabel(' \u00b7 trouble loading, tap \u25c9 to try again'); errors = 0; return; }   // never skip forever
    try { var vd = player.getVideoData && player.getVideoData(); if (vd && vd.video_id){
      var sid = songId(vd.video_id);
      if (sid === vd.video_id && videoBackup(sid) && mode.kind !== 'song'){   // the song won't play here: try its official video
        AUDBAD[sid] = 1; errors--;
        if (mode.kind === 'radio'){ loadChunk(radioIndex()); return; }
        if (mode.kind === 'episode'){ epStep(mode.k || 0); return; }
        if (mode.kind === 'band' && mode.ids){ var bi = 0; try { bi = Math.max(0, player.getPlaylistIndex()); } catch (y) {} player.loadPlaylist(mode.ids.map(playId), bi); return; }
      }
      if (MVOF[vd.video_id]) MVBAD[vd.video_id] = 1;
      BAD[vd.video_id] = 1; BAD[sid] = 1; } } catch (x) {}
    if (mode.kind === 'band' && atEpisodeEnd()){ startDefault(); return; }
    if (mode.kind === 'episode'){ setTimeout(function(){ epStep((mode.k || 0) + 1); }, 400); return; }
    if (mode.kind === 'radio' && atEpisodeEnd()){ nextChunk(); return; }
    setTimeout(function(){ try { player.nextVideo(); } catch (x) {} }, 400);
  }


  /* Remember where the music is, so a refresh picks it back up */
  var KEY = 'hmxNowPlaying';
  function remember(){
    if (!player || !ready || !mode || !player.getCurrentTime) return;
    try {
      var st = {m: mode.kind, t: Math.floor(player.getCurrentTime() || 0), ts: Date.now()};
      if (mode.kind === 'radio') st.idx = radioIndex();
      if (mode.kind === 'episode'){ st.i = mode.i; st.idx = mode.k || 0; if (djPlaying()) st.t = Math.floor(djAudio.currentTime || 0); }
      if (mode.kind === 'band'){ st.ids = mode.ids; st.label = mode.label || ''; st.idx = player.getPlaylistIndex(); }
      if (mode.kind === 'song'){ var vd = player.getVideoData && player.getVideoData(); st.v = (vd && vd.video_id) || mode.v; st.label = mode.label || ''; }
      sessionStorage.setItem(KEY, JSON.stringify(st));
      localStorage.setItem(KEY, JSON.stringify(st));
    } catch (x) {}
  }
  function forget(){ try { sessionStorage.removeItem(KEY); localStorage.removeItem(KEY); } catch (x) {} }
  setInterval(remember, 4000);
  window.addEventListener('pagehide', remember);
  /* When the phone won't let the music start by itself (iPhones above all: only a tap on YouTube's own video counts),
     say so in plain words UNDER the video and leave the video free to tap. Never start muted: before Dec 23, 2026 the
     player went silent here and hid the message, so fans pressed Listen free and heard nothing (owner: "No music played").
     The line goes away by itself once a song plays with sound. */
  function tapHint(on){
    var d = dock(), h = d && d.querySelector('.dock-hint');
    if (!on){ if (h) h.remove(); return; }
    if (!d || h) return;
    h = document.createElement('p'); h.className = 'dock-hint'; h.setAttribute('role', 'status');
    h.innerHTML = '<b>Tap &#9654;&#xFE0E; on the video to start the music.</b> Still quiet? <a href="https://music.youtube.com/playlist?list=' + PL + '" target="_blank" rel="noopener">Open it in YouTube Music</a>';
    d.appendChild(h);
    gcEvent('play-blocked');
  }
  function checkStarted(){
    clearTimeout(checkStarted._t);
    var tries = 0;
    (function look(){
      checkStarted._t = setTimeout(function(){
        if (!mode || !player || djPlaying()) return;
        var st = -1; try { st = player.getPlayerState(); } catch (x) {}
        if (st === 1){ tapHint(false); return; }
        if (st === 2) return;   // the fan paused it
        if (st === 3 && tries++ < 2){ look(); return; }   // still loading: give it a moment
        tapHint(true);
      }, 2200);
    })();
  }
  function resumeIfPlaying(){
    var st = null;
    try { st = JSON.parse(sessionStorage.getItem(KEY) || localStorage.getItem(KEY) || 'null'); } catch (x) {}
    if (!POPOUT && popoutAlive()) return true;   // the pop-out window has the music
    if (!st || !st.ts || Date.now() - st.ts > 30 * 60 * 1000) return false;
    if (st.m === 'song' && st.v){
      mode = {kind: 'song', v: st.v, label: st.label};
      withPlayer(function(){ player.setLoop(false); player.loadVideoById({videoId: st.v, startSeconds: st.t || 0}); setLabel(st.label ? ' \u00b7 ' + st.label : ''); checkStarted(); });
    } else if (st.m === 'band' && st.ids && st.ids.length){
      mode = {kind: 'band', ids: st.ids, label: st.label};
      withPlayer(function(){ player.setLoop(false); player.loadPlaylist(st.ids, st.idx || 0, st.t || 0); setLabel(st.label ? ' \u00b7 ' + st.label : ''); checkStarted(); });
    } else if (st.m === 'episode'){
      loadEpisodes().then(function(eps){
        if (!eps.length) return;
        var i = Math.min(st.i || 0, eps.length - 1);
        mode = {kind: 'episode', i: i, k: st.idx || 0};
        epStep(st.idx || 0, st.t || 0); checkStarted();
      });
    } else {
      mode = {kind: 'radio'};
      catalogReady.then(function(){ withPlayer(function(){ loadChunk(st.idx || 0, st.t || 0); setLabel(' \u00b7 24/7 playlist'); checkStarted(); }); });
    }
    return true;
  }

  /* Computers (mouse + big screen): music always plays in the pop-out window, so it keeps
     going after the fan leaves heavymusix.com. Browsers only allow opening a window on a click,
     so this happens on the fan's first play click. Phones keep the pinned player
     (phone browsers pause background tabs anyway). */
  var START = 'hmxStartCmd';
  function wantsPopout(){
    return false;   // owner, Dec 6, 2026: the click must start the music with sound; a new window can't, so play here and offer "Pop out" under More
    if (POPOUT || dock()) return false;
    try { return window.matchMedia('(pointer: fine) and (min-width: 900px)').matches; } catch (x) { return false; }
  }
  function launchPopout(cmd){
    try { localStorage.setItem(START, JSON.stringify(cmd)); } catch (x) {}
    var w = window.open('player.html', 'hmxPlayer', 'popup,width=' + POPW + ',height=' + POPH);
    if (!w){ try { localStorage.removeItem(START); } catch (x) {} return false; }   // pop-ups blocked: use the pinned player
    try { localStorage.setItem(ALIVE, String(Date.now())); } catch (x) {}
    var r = document.getElementById('radio');
    if (r) r.innerHTML = '<button class="playcover" type="button" onclick="startRadio()">' +
      '<span class="pc-kicker">Playing in its own window</span>' +
      '<span class="pc-title">HeavyMusix <em>Radio</em></span>' +
      '<span class="pc-cta">The radio opened in a small window. Keep it open on your screen. If you minimize it, the music pauses.</span></button>';
    return true;
  }
  function runCmd(m){
    if (m.cmd === 'song'){ mode = {kind: 'song', v: m.v, label: m.label}; withPlayer(function(){ player.setLoop(false); player.loadVideoById(playId(m.v)); setLabel(m.label ? ' \u00b7 ' + m.label : ''); checkStarted(); }); }
    if (m.cmd === 'band' && m.ids){ mode = {kind: 'band', ids: m.ids, label: m.label}; withPlayer(function(){ player.setLoop(false); player.loadPlaylist(m.ids.map(playId), 0); setLabel(m.label ? ' \u00b7 ' + m.label : ''); checkStarted(); }); }
    if (m.cmd === 'episode') window.hmxPlayEpisode(m.n);
    if (m.cmd === 'radio') playRadio();
    if (m.cmd === 'toggle' || m.cmd === 'next' || m.cmd === 'prev' || m.cmd === 'size' || m.cmd === 'off') act(m.cmd);
    if (m.cmd === 'show'){ try { window.focus(); } catch (x) {} if (!mode) startDefault(); }
  }

  window.startRadio = function(){
    if (window.hmPop) window.hmPop('CRANK IT! 🤘', true);
    if (window.hmHorns) window.hmHorns();
    if (tellPopout({cmd: 'show'}, window.startRadio)) return;
    if (liveDock() && mode){ dock().classList.remove('min'); return; }
    if (wantsPopout() && launchPopout({cmd: 'show'})) return;
    startDefault();
  };
  window.hmxPlaySong = function(v, label){
    if (BAD[v]){ cantPlay(v, label); return; }
    if (tellPopout({cmd: 'song', v: v, label: label}, function(){ window.hmxPlaySong(v, label); })) return;
    if (wantsPopout() && launchPopout({cmd: 'song', v: v, label: label})) return;
    mode = {kind: 'song', v: v, label: label};
    withPlayer(function(){ player.setLoop(false); player.loadVideoById(playId(v)); setLabel(label ? ' · ' + label : ''); });
  };
  /* Share a song (owner, Dec 9, 2026): the Share button sends heavymusix.com/?song=<id> through the phone's
     own share menu (copy link on computers). The friend lands on HeavyMusix and taps one big Play button
     (browsers never let sound start on its own), hears that song, then HeavyMusix Radio keeps rolling.
     Only songs on HeavyMusix Radio play; any other id is ignored. Shares and opens are counted in GoatCounter. */
  function gcEvent(name){ try { if (window.goatcounter && goatcounter.count) goatcounter.count({path: name, title: name, event: true}); } catch (x) {} }
  function songTitle(id){
    var s = SONGS[id]; if (!s) return '';
    var title = s.t.replace(/\s*[\(\[][^\)\]]*(remaster|official|video|audio|lyric|visuali[sz]er|\bhd\b|4k|explicit)[^\)\]]*[\)\]]/gi, '').trim();
    return s.n + ' — ' + (title || s.t);
  }
  function currentSong(){
    var vd = null; try { vd = player && player.getVideoData && player.getVideoData(); } catch (x) {}
    var id = vd && vd.video_id ? songId(vd.video_id) : (mode && mode.v) || '';
    return SONGS[id] ? id : '';
  }
  function shareSong(){
    var id = currentSong();
    if (!id){ notice('Start a song first, then tap Share to send it to a friend.'); return; }
    var url = location.origin + '/s/' + encodeURIComponent(id) + '.html', text = songTitle(id) + ' on HeavyMusix Radio';
    gcEvent('share-song');
    if (navigator.share){ navigator.share({title: 'HeavyMusix Radio', text: text, url: url}).catch(function(){}); return; }
    var done = function(){ notice('Link copied. Paste it to a friend: ' + esc(text) + '.'); };
    try { navigator.clipboard.writeText(url).then(done, function(){ notice('Copy this link: ' + esc(url)); }); }
    catch (x) { notice('Copy this link: ' + esc(url)); }
  }
  function sharedSong(){
    var m = /[?&]song=([\w-]{6,20})(?:&|$)/.exec(location.search); if (!m) return;
    var id = m[1];
    catalogReady.then(function(){
      if (!SONGS[id] || BAD[id] || document.getElementById('hmx-shared')) return;
      var main = document.getElementById('main'); if (!main) return;
      var box = document.createElement('div');
      box.id = 'hmx-shared'; box.className = 'hm-shared'; box.setAttribute('role', 'region'); box.setAttribute('aria-label', 'A song shared with you');
      box.innerHTML = '<p class="hm-shared-kick">A MetalHead sent you a song</p>' +
        '<button type="button" class="hm-shared-play">&#9654;&#xFE0E; Play: ' + esc(songTitle(id)) + '</button>' +
        '<p class="hm-shared-note">Then HeavyMusix Radio keeps rolling. Free, 24/7.</p>';
      main.insertBefore(box, main.firstChild);
      gcEvent('share-open');
      box.querySelector('.hm-shared-play').addEventListener('click', function(){
        gcEvent('share-play');
        if (window.hmPop) window.hmPop('CRANK IT! Your friend has good taste.', true);
        if (window.hmHorns) window.hmHorns();
        window.hmxPlaySong(id, 'Shared with you');
        if (mode && mode.kind === 'song') mode.then = 'radio';
        box.remove();
      });
      try { history.replaceState(history.state, '', location.pathname + location.hash); } catch (x) {}
    });
  }
  /* "Play this band" (owner, Dec 1, 2026): every song by one band, in a shuffled order, then back to the radio. */
  window.hmxPlayBand = function(ids, label){
    var lead = /^!/.test((ids || [])[0] || '') ? ids[0].slice(1) : '';   // "!id" = this song always plays first (Heavy, Jan 1, 2027: "this is the song I pick")
    ids = (ids || []).map(function(v){ return String(v || '').replace(/^!/, ''); }).filter(function(v){ return v && !BAD[v]; });
    if (!ids.length) return;
    for (var i = ids.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = ids[i]; ids[i] = ids[j]; ids[j] = t; }
    if (lead && ids.indexOf(lead) > 0){ ids.splice(ids.indexOf(lead), 1); ids.unshift(lead); }
    ids = ids.slice(0, 50);
    if (tellPopout({cmd: 'band', ids: ids, label: label}, function(){ window.hmxPlayBand(lead && ids[0] === lead ? ['!' + lead].concat(ids.slice(1)) : ids, label); })) return;
    if (wantsPopout() && launchPopout({cmd: 'band', ids: ids, label: label})) return;
    mode = {kind: 'band', ids: ids, label: label};
    withPlayer(function(){ player.setLoop(false); player.loadPlaylist(ids.map(playId), 0); setLabel(label ? ' \u00b7 ' + label : ''); });
  };
  window.hmxPlayEpisode = function(n){
    if (tellPopout({cmd: 'episode', n: n}, function(){ window.hmxPlayEpisode(n); })) return;
    if (wantsPopout() && launchPopout({cmd: 'episode', n: n})) return;
    loadEpisodes().then(function(eps){
      for (var i = 0; i < eps.length; i++) if (eps[i].n === n) return playEpisode(i);
      playRadio();
    });
  };
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('[data-playband]');
    if (!b) return;
    e.preventDefault();
    if (!(mode && player)) gcEvent('play-tap/band-page');   // Dec 26, 2026: Play on a band page (where our posts send fans) was never counted
    window.hmxPlayBand(String(b.getAttribute('data-playband') || '').split(',').filter(Boolean), b.getAttribute('data-label') || '');
  });
  window.hmxPlayRadio = function(){
    if (tellPopout({cmd: 'radio'}, window.hmxPlayRadio)) return;
    if (wantsPopout() && launchPopout({cmd: 'radio'})) return;
    playRadio();
  };

  /* Keep the player alive: while it is playing, load other pages of the site in place. */
  function sameSite(a){
    if (!a || !a.href || a.target === '_blank' || a.hasAttribute('download')) return false;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin) return false;
    if (/^\/rock(\.html|\/|$)/.test(u.pathname)) return false;   // the rock side is its own page with its own player: metal and rock never mix (Dec 28, 2026)
    if (u.pathname === location.pathname && u.search === location.search && u.hash) return false;
    return /(\.html|\/)$/.test(u.pathname);
  }

  function runScripts(nodes){
    var chain = Promise.resolve();
    nodes.forEach(function(old){
      chain = chain.then(function(){
        if (old.src && /radio\.js/.test(old.src)) return;
        return new Promise(function(done){
          var s = document.createElement('script');
          /* Keep a data block's type and id (<script type="application/json" id="f-data"> on the festivals page):
             without them it ran as code ("Unexpected token ':'") and the page lost its data (Morning check, Dec 27, 2026) */
          if (old.type) s.type = old.type; if (old.id) s.id = old.id;
          if (old.src){ s.src = old.src; s.onload = s.onerror = done; }
          else { s.textContent = old.textContent; }
          document.body.insertBefore(s, dock());
          if (!old.src) done();
        });
      });
    });
    return chain;
  }

  function load(url, push){
    return fetch(url, {credentials: 'same-origin'}).then(function(r){
      if (!r.ok) throw new Error(r.status);
      return r.text();
    }).then(function(html){
      var doc = new DOMParser().parseFromString(html, 'text/html');
      /* Shortcut addresses (radio/, az/, join/, week/ ...) are tiny forwarding pages. Loaded in place their
         forward never ran, so the menu's Radio button showed a blank "Continue" page while music played
         (found Dec 9, 2026). Follow the forward in place instead, keeping any ?query and #hash. */
      var rf = doc.querySelector('meta[http-equiv="refresh" i]'), rm = rf && /url=\s*([^;]+)/i.exec(rf.getAttribute('content') || '');
      if (rm && (load.hops = (load.hops || 0) + 1) < 4){
        var from = new URL(url, location.href), to = new URL(rm[1].trim(), from);
        if (!to.search) to.search = from.search; if (!to.hash) to.hash = from.hash;
        return load(to.href, push);
      }
      load.hops = 0;
      var d = dock();
      document.title = doc.title;
      document.body.className = doc.body.className;
      /* The site's look was updated since this visit started: swap in the new style.css without a reload,
         so the music keeps playing (owner saw the old look after a footer change, Dec 9, 2026). */
      var nl = doc.querySelector('link[rel="stylesheet"][href*="style.css"]'), ol = document.querySelector('link[rel="stylesheet"][href*="style.css"]');
      if (nl && ol && nl.getAttribute('href') !== ol.getAttribute('href')){
        var sl = document.createElement('link'); sl.rel = 'stylesheet'; sl.href = nl.getAttribute('href');
        sl.onload = function(){ ol.remove(); }; ol.parentNode.insertBefore(sl, ol.nextSibling);
      }
      /* Page-only styles (the <style> in a page's head, e.g. the Fair Deal calculator's boxes) come along too,
         and the last page's are dropped. Without this the calculator opened unstyled from the menu while the
         radio played (owner reported, Dec 9, 2026). */
      Array.prototype.slice.call(document.head.querySelectorAll('style')).forEach(function(s){ s.remove(); });
      Array.prototype.slice.call(doc.head.querySelectorAll('style')).forEach(function(s){ document.head.appendChild(document.importNode(s, true)); });
      var nb = document.getElementById('hmx-now'); if (nb) nb.remove();
      var na = document.getElementById('hmx-acts'); if (na) na.remove();   // the Listen button moves along with the scroll (it vanished on the second page once the radio had been started; found Dec 26, 2026)
      Array.prototype.slice.call(document.body.childNodes).forEach(function(n){ if (n !== d && n !== nb) n.remove(); });
      var scripts = [];
      Array.prototype.slice.call(doc.body.childNodes).forEach(function(n){
        if (n.nodeName === 'SCRIPT'){ if (!/goatcounter/.test(n.outerHTML)) scripts.push(n); return; }
        if (n.querySelectorAll) n.querySelectorAll('script').forEach(function(s){ scripts.push(s); s.remove(); });
        document.body.insertBefore(document.importNode(n, true), d);
      });
      if (nb) attachBar(nb);
      if (nb && na) nb.insertAdjacentElement('afterend', na); syncActs();
      if (push) history.pushState({hmx: 1}, '', url);
      try { if (window.goatcounter && goatcounter.count) goatcounter.count({path: location.pathname + location.search, title: document.title}); } catch(e){}
      var hash = new URL(url, location.href).hash;
      var target = hash && document.getElementById(hash.slice(1));
      if (target) openAround(target);
      if (target) target.scrollIntoView(); else window.scrollTo(0, 0);
      return runScripts(scripts).then(function(){ markHome(); citySearch(); nearJoin(); joinBoxes(); });
    }).catch(function(){ location.href = url; });
  }

  /* Search: jump straight to a band page in place (music keeps playing) and replace the search entry,
     so Back doesn't bounce into the jump again. Owner, Dec 1, 2026. */
  window.hmxReplace = function(url){
    return load(url, false).then(function(){ try { history.replaceState({hmx: 1}, '', url); } catch(e){} });
  };

  function radioPlaying(){ try { return !!player && player.getPlayerState() === 1; } catch (x) { return false; } }

  /* Fold-out cards (class "hm-tile", Dec 2, 2026): headlines first, tap to open in place, Close folds it
     back. A link to something inside a folded card (about.html#bloodline) opens that card first. */
  function openAround(el){ for (var d = el; d; d = d.parentElement){ if (d.tagName === 'DETAILS') d.open = true; } }
  window.hmxOpenAround = openAround;
  var calmMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.addEventListener('toggle', function(e){ var t = e.target; if (!t.classList || !t.classList.contains('hm-tile') || !t.open) return;
    var r = t.getBoundingClientRect(); if (r.top < 0 || r.top > innerHeight * 0.4) t.scrollIntoView({block: 'start', behavior: calmMotion ? 'auto' : 'smooth'}); }, true);
  document.addEventListener('click', function(e){ var b = e.target.closest && e.target.closest('.tile-close'); if (!b) return;
    var t = b.closest('details'); t.open = false; var sm = t.querySelector('summary'); sm.focus(); sm.scrollIntoView({block: 'center', behavior: calmMotion ? 'auto' : 'smooth'}); });
  function openHash(){ var h = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (h){ openAround(h); h.scrollIntoView(); } }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', openHash); else openHash();
  window.addEventListener('hashchange', openHash);
  function isPhone(){ return matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches; }
  /* Phones: take target="_blank" off outside links before the tap lands, so the phone opens them in this tab. */
  function sameTabOnPhone(e){
    if (!isPhone()) return;
    var a = e.target && e.target.closest && e.target.closest('a[target]');
    if (a && /^https?:/.test(a.href) && new URL(a.href).origin !== location.origin){ a.removeAttribute('target'); }
  }
  ['touchstart', 'pointerdown', 'click'].forEach(function(t){ document.addEventListener(t, sameTabOnPhone, {capture: true, passive: true}); });

  /* Same-page links ("#main" skip link, "#az-news" jump buttons). Every page has <base href="/">, so the
     browser would send "#main" to the home page; keep them on this page, scroll there and move focus
     (keyboard and screen-reader users rely on the skip link). Caretaker, Nov 28, 2026. */
  document.addEventListener('click', function(e){
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = decodeURIComponent(a.getAttribute('href').slice(1));
    var t = id && document.getElementById(id);
    if (!t) return;
    e.preventDefault();
    openAround(t);
    try { history.replaceState(history.state, '', location.pathname + location.search + '#' + id); } catch (x) {}
    t.scrollIntoView();
    if (!/^(A|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(t.tagName) && !t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1');
    try { t.focus({preventScroll: true}); } catch (x) { t.focus(); }
  }, true);

  /* Outside links (news stories, YouTube, Instagram...) always open in a new tab,
     so HeavyMusix stays open and the music keeps playing. */
  document.addEventListener('click', function(e){
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest('a');
    if (a && /^https?:/.test(a.href) && new URL(a.href).origin !== location.origin){
      /* Phones and tablets: let the phone follow the link itself, in this same tab (no new tab, no script
         navigation). A real tap on an Instagram, YouTube, Threads or Maps link hands it to the app and leaves
         HeavyMusix open right where it was; any other site opens in this tab and Back returns here. A new tab
         (or a script-made jump) was left behind as a blank white page (owner, Nov 26, 2026). */
      /* Band page "official site" links (data-leave): on phones the tap leaves HeavyMusix and stops the radio,
         so ask first while music is playing (owner, Dec 2, 2026). Cancel keeps the fan here. */
      if (isPhone() && a.hasAttribute('data-leave') && radioPlaying() &&
          !window.confirm('Leaving HeavyMusix? The radio will stop.')){ e.preventDefault(); return; }
      if (isPhone()){ return; }
      e.preventDefault();
      window.open(a.href, '_blank', 'noopener');
      return;
    }
    if (!liveDock()) return;
    if (!sameSite(a)) return;
    e.preventDefault();
    load(a.href, true);
  });

  /* Search boxes: open the results in place too, so the music never stops. */
  document.addEventListener('submit', function(e){
    var f = e.target;
    if (e.defaultPrevented || !liveDock() || (f.method || 'get').toLowerCase() !== 'get') return;
    var u = new URL(f.getAttribute('action') || location.href, location.href);
    if (u.origin !== location.origin || !/(\.html|\/)$/.test(u.pathname)) return;
    e.preventDefault();
    u.search = new URLSearchParams(new FormData(f)).toString();
    load(u.href, true);
  });

  window.addEventListener('popstate', function(){
    if (liveDock()) load(location.href, false);
  });

  /* Search as you type (owner, Dec 7, 2026): bands and songs show up under the menu's search box while the fan
     types; tapping one goes straight to the band's page. Enter still runs the full search page. */
  /* Forgiving match (owner, Dec 7, 2026: "booty count" should find Body Count): accents folded, spaces and
     punctuation ignored, and small typos allowed, scaled to the length of what was typed. Lower score = better. */
  function sFold(x){ return String(x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\u00f8/g, 'o').replace(/\u00e6/g, 'ae'); }
  function sNorm(x){ return sFold(x).replace(/^the\s+/, '').replace(/[^a-z0-9]+/g, ''); }
  function sDist(a, b, max){
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var p2 = [], p = [], c, i, j, best;
    for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++){
      c = [i]; best = i;
      for (j = 1; j <= b.length; j++){
        var v = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        c[j] = v; if (v < best) best = v;
      }
      if (best > max) return max + 1;
      p2 = p; p = c;
    }
    return p[b.length];
  }
  function sScore(q, name){
    var n = sNorm(name); if (!n) return 9;
    if (n === q) return 0;
    if (n.indexOf(q) === 0) return 1;
    if (n.indexOf(q) > -1) return 2;
    var max = q.length <= 3 ? 0 : q.length <= 5 ? 1 : q.length <= 9 ? 2 : 3;
    if (!max) return 9;
    var d = sDist(q, n, max);                                     // whole name with a typo or two
    if (d <= max) return 3 + d;
    if (q.length >= 4 && n.length > q.length){                    // still typing: compare with the start of the name
      d = sDist(q, n.slice(0, q.length), max);
      if (d <= max) return 4 + d;
    }
    var words = sFold(name).split(/[^a-z0-9]+/).filter(function(w){ return w.length >= 4; });   // one word of the name
    for (var i = 0; i < words.length; i++){ if (q.length >= 4 && sDist(q, words[i], q.length <= 5 ? 1 : 2) <= (q.length <= 5 ? 1 : 2)) return 6; }
    return 9;
  }
  /* One search everywhere (owner, Dec 16, 2026): the home page's search box, list and Enter key work the same on
     every page. Pages without the news get the newest headlines quietly, the first time a fan taps a search box. */
  var SBOX = 'form.navfind input[type=search], form.hsearch:not(.csearch) input[type=search]', NEWSX = null, newsAsked = false;
  function newsData(){ return (window.NEWS && window.storyUrl) ? {list: window.NEWS, url: window.storyUrl} : NEWSX; }
  function askNews(){
    if (newsAsked || newsData()) return; newsAsked = true;
    fetch('news-latest.js?v=1').then(function(r){ if (!r.ok) throw 0; return r.text(); }).then(function(t){
      NEWSX = new Function(t + '\nreturn {list: NEWS, url: storyUrl};')();   // our own file; kept apart so it never swaps out a page's full news
      var a = document.activeElement; if (a && a.matches && a.matches(SBOX) && a.value) suggest(a);
    }).catch(function(){ newsAsked = false; });
  }
  /* The band list is read once per visit (the page loads in place so the music keeps playing), so a fan who stays on
     the site never saw bands added since. Tapping a search box re-reads it when it's over 5 minutes old (owner, Dec 19, 2026:
     a newly added band was missing from search). Only the search lists and song names change; the radio order is untouched. */
  var listsAt = Date.now();
  function freshLists(){
    if (Date.now() - listsAt < 300000) return; listsAt = Date.now();
    Promise.all([fetch('show/bands.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : null; }),
                 fetch('show/catalog.json', {cache: 'no-cache'}).then(function(r){ return r.ok ? r.json() : null; })])
      .then(function(a){
        if (a[0]) BANDS = a[0];
        if (a[1] && a[1].length){ CAT = a[1]; CAT.forEach(function(x){ if (x.v) SONGS[x.v] = x; }); }
        var f = document.activeElement; if (f && f.matches && f.matches(SBOX) && f.value) suggest(f);
      }).catch(function(){ listsAt = 0; });
  }
  document.addEventListener('focusin', function(e){ if (e.target.matches && e.target.matches(SBOX)){ askNews(); freshLists(); } });
  document.addEventListener('submit', function(e){ var b = e.target.nextElementSibling; if (b && b.classList.contains('navsugg')) b.innerHTML = ''; });
  document.addEventListener('input', function(e){
    var inp = e.target.closest && e.target.closest(SBOX);
    if (inp){ askNews(); suggest(inp); }
  });
  function suggest(inp){
    var form = inp.form, box = form.nextElementSibling;
    if (!box || !box.classList.contains('navsugg')){
      box = document.createElement('div'); box.className = 'navsugg'; box.id = 'navsugg-' + Math.random().toString(36).slice(2, 7);
      form.parentNode.insertBefore(box, form.nextSibling);
      inp.setAttribute('aria-controls', box.id); inp.setAttribute('autocomplete', 'off');
    }
    var raw = inp.value.trim(), q = sNorm(raw);
    if (q.length < 2){ box.innerHTML = ''; return; }
    var bands = [], songs = [];
    Object.keys(BANDS).forEach(function(k){
      var b = BANDS[k]; if (!b || !b.songs || !b.name) return;
      var sc = sScore(q, b.name);
      if (sc < 9) bands.push({k: k, n: b.name, w: sc, c: [b.city, b.country].filter(Boolean).join(', ')});
    });
    bands.sort(function(a, b){ return a.w - b.w || a.n.localeCompare(b.n); });
    (CAT || []).forEach(function(x){
      if (!x.t || !x.b || !BANDS[x.b] || !BANDS[x.b].songs) return;
      var t = x.t.replace(/\s*[\(\[][^\)\]]*[\)\]]/g, '').trim(), sc = sScore(q, t);
      if (sc < 9) songs.push({k: x.b, t: t, n: x.n, w: sc});
    });
    songs.sort(function(a, b){ return a.w - b.w; }); songs = songs.slice(0, 3);
    var stories = [], nd = newsData();   // headlines too
    if (q.length >= 3 && nd){
      var fq = sFold(raw);
      nd.list.some(function(n){ if (sFold(n.title).indexOf(fq) > -1) stories.push(n); return stories.length >= 2; });
    }
    var html = bands.slice(0, stories.length ? 4 : 5).map(function(b){ return '<a href="bands/' + esc(b.k) + '.html"><strong>' + esc(b.n) + '</strong>' + (b.c ? '<span>' + esc(b.c) + '</span>' : '') + '</a>'; }).join('') +
      songs.map(function(x){ return '<a href="bands/' + esc(x.k) + '.html"><strong>' + esc(x.t) + '</strong><span>Song by ' + esc(x.n) + '</span></a>'; }).join('') +
      stories.map(function(n){ return '<a href="' + esc(nd.url(n)) + '"><strong>' + esc(n.title) + '</strong><span>News</span></a>'; }).join('');
    box.innerHTML = (html || '<p>Not on HeavyMusix Radio yet. Tap below to search the news and shows.</p>') +
      '<a class="navsugg-all" href="search.html?q=' + encodeURIComponent(raw) + '">Search everything for &ldquo;' + esc(raw) + '&rdquo; &rsaquo;</a>';
  }
  document.addEventListener('click', function(e){
    if (e.target.closest && e.target.closest('.navsugg a')){ var b = e.target.closest('.navsugg'); setTimeout(function(){ b.innerHTML = ''; var f = b.previousElementSibling; if (f && f.reset) f.reset(); }, 0); }
  });


  /* City search (owner, Dec 22, 2026: "Instead of pick your city, search like the others searches as drop down and type in").
     Any <select data-citysearch> becomes the site's search box: type a city, pick it from the drop-down. The select stays
     (hidden) and still does the work, so the page's own "change" code is untouched. */
  function citySearch(){
    Array.prototype.slice.call(document.querySelectorAll('select[data-citysearch]:not([data-cs])')).forEach(function(sel){
      sel.setAttribute('data-cs', '1');
      var id = sel.id + '-q', lab = document.querySelector('label[for="' + sel.id + '"]');
      var form = document.createElement('form'); form.className = 'hsearch csearch'; form.setAttribute('role', 'search');
      form.innerHTML = '<input type="search" id="' + id + '" placeholder="Type your city" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="' + id + '-list"><button type="submit">Find</button>';
      var box = document.createElement('div'); box.className = 'navsugg'; box.id = id + '-list'; box.setAttribute('role', 'listbox'); box.setAttribute('aria-label', 'Cities');
      sel.parentNode.insertBefore(form, sel); sel.parentNode.insertBefore(box, sel.nextSibling); sel.hidden = true;
      if (lab) lab.setAttribute('for', id);
      var inp = form.querySelector('input');
      function opts(){ var a = []; Array.prototype.slice.call(sel.options).forEach(function(o){ if (o.value) a.push({v: o.value, t: o.text.replace(/\s*\(\d+\)\s*$/, ''), n: (o.text.match(/\((\d+)\)\s*$/) || [])[1], g: o.parentNode.label || ''}); }); return a; }
      function shown(){ var o = sel.options[sel.selectedIndex]; inp.value = o && o.value ? o.text.replace(/\s*\(\d+\)\s*$/, '') : ''; }
      function list(){
        var q = sFold(inp.value.trim()), hits = [];
        if (q){ opts().forEach(function(c){ var t = sFold(c.t), g = sFold(c.g), w = t.indexOf(q) === 0 ? 0 : t.indexOf(' ' + q) > -1 ? 1 : t.indexOf(q) > -1 ? 2 : g.indexOf(q) > -1 ? 3 : 9; if (w < 9) hits.push({c: c, w: w}); });
          hits.sort(function(a, b){ return a.w - b.w || a.c.t.localeCompare(b.c.t); }); }
        box.innerHTML = !q ? '' : hits.length ? hits.slice(0, 8).map(function(h){ var c = h.c;
            return '<button type="button" role="option" data-v="' + esc(c.v) + '"><strong>' + esc(c.t) + '</strong><span>' + esc(c.g.replace(/^United States: /, '')) + (c.n ? ' · ' + c.n + (c.n === '1' ? ' show' : ' shows') : '') + '</span></button>'; }).join('')
          : '<p>No shows listed there yet. Try a city nearby, or request yours below.</p>';
        inp.setAttribute('aria-expanded', box.innerHTML ? 'true' : 'false');
      }
      function pick(v){ sel.value = v; sel.dispatchEvent(new Event('change', {bubbles: true})); shown(); box.innerHTML = ''; inp.setAttribute('aria-expanded', 'false'); }
      inp.addEventListener('input', list);
      inp.addEventListener('focus', function(){ if (inp.value) inp.select(); });
      inp.addEventListener('keydown', function(e){ if (e.key === 'Escape'){ box.innerHTML = ''; shown(); } if (e.key === 'ArrowDown'){ var b = box.querySelector('button'); if (b){ e.preventDefault(); b.focus(); } } });
      box.addEventListener('keydown', function(e){ var b = e.target.closest('button'); if (!b) return;
        if (e.key === 'ArrowDown' && b.nextElementSibling){ e.preventDefault(); b.nextElementSibling.focus(); }
        if (e.key === 'ArrowUp'){ e.preventDefault(); (b.previousElementSibling || inp).focus(); } });
      box.addEventListener('click', function(e){ var b = e.target.closest('button[data-v]'); if (b) pick(b.getAttribute('data-v')); });
      form.addEventListener('submit', function(e){ e.preventDefault(); if (!inp.value.trim()){ pick(''); return; } list(); var b = box.querySelector('button[data-v]'); if (b) pick(b.getAttribute('data-v')); });
      sel.addEventListener('change', shown);
      try { new MutationObserver(function(){ if (document.activeElement !== inp) shown(); }).observe(sel, {childList: true, subtree: true}); } catch (x) {}
      setTimeout(shown, 0); setTimeout(shown, 800);
    });
  }
  window.hmxCitySearch = citySearch;

  function boot(){
    if (!POPOUT){
      buildNowBar(); var resumed = resumeIfPlaying(); markHome(); sharedSong(); citySearch();
      if (!resumed){   // warm the player up quietly so the fan's first tap starts the music right away
        var warm = function(){ if (!dock() && !popoutAlive()) buildDock(true); };
        var idle = window.requestIdleCallback || function(f){ return setTimeout(f, 1); };
        setTimeout(function(){ idle(warm); }, 2500);
        ['pointerdown', 'touchstart', 'keydown'].forEach(function(ev){ document.addEventListener(ev, warm, {once: true, passive: true}); });
      }
      return;
    }
    /* Pop-out window: say it is alive, take requests from the site's pages, start the music. */
    buildNowBar();
    /* Shrink the window to fit: the 200x200 video (YouTube's smallest allowed) plus the two button rows. */
    setTimeout(function(){ try { var top = document.querySelector('#hmx-dock .dock-top'), nb = document.getElementById('hmx-now'); var need = 200 + (top ? top.offsetHeight + 2 : 42) + (nb ? nb.offsetHeight : 47); window.resizeTo(Math.max(232, window.outerWidth - window.innerWidth + 204), window.outerHeight - window.innerHeight + need); } catch (x) {} }, 300);
    var beat = function(){ try { localStorage.setItem(ALIVE, String(Date.now())); } catch (x) {} };
    beat(); setInterval(beat, 2000);
    window.addEventListener('pagehide', function(){ forget(); try { localStorage.removeItem(ALIVE); } catch (x) {} });   // closing the window stops the radio
    if (chan) chan.onmessage = function(e){ var m = e.data || {}; if (!m.cmd) return; chan.postMessage({ack: m.id}); runCmd(m); };
    var first = null;
    try { first = JSON.parse(localStorage.getItem(START) || 'null'); localStorage.removeItem(START); } catch (x) {}
    if (first && first.cmd !== 'show'){ runCmd(first); return; }
    if (first){ forget(); startDefault(); setTimeout(function(){ if (player) checkStarted(); }, 1500); return; }
    if (!resumeIfPlaying()){ startDefault(); setTimeout(function(){ if (player) checkStarted(); }, 1500); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();

/* Get the app: fans can put HeavyMusix Radio on their phone's home screen or their computer
   (it opens straight to the site and the radio). Any button with data-install opens it. */
(function(){
  if (window.hmxAppReady) return; window.hmxAppReady = true;
  var deferred = null;
  var standalone = function(){ try { return matchMedia('(display-mode: standalone)').matches || navigator.standalone === true; } catch (x) { return false; } };
  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', function(){ navigator.serviceWorker.register('/sw.js').catch(function(){}); });
  }
  window.addEventListener('beforeinstallprompt', function(e){ e.preventDefault(); deferred = e; });
  window.addEventListener('appinstalled', function(){ deferred = null; hideButtons(); });
  function hideButtons(){ if (standalone()) document.querySelectorAll('[data-install]').forEach(function(b){ b.hidden = true; }); }
  function steps(){
    var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    var android = /Android/.test(ua), mac = /Macintosh/.test(ua) && !ios, safari = /Safari/.test(ua) && !/Chrome|CriOS|FxiOS|Edg|OPR/.test(ua);
    var firefox = /Firefox|FxiOS/.test(ua);
    if (ios) return '<li>Tap the <strong>Share</strong> button (the square with an arrow).</li><li>Scroll and tap <strong>Add to Home Screen</strong>, then <strong>Add</strong>.</li><li>Tap the HeavyMusix skull on your home screen any time to open the radio.</li>';
    if (android) return '<li>Tap your browser&rsquo;s menu (&#8942;).</li><li>Tap <strong>Install app</strong> or <strong>Add to Home screen</strong>.</li><li>Tap the HeavyMusix skull on your home screen any time to open the radio.</li>';
    if (mac && safari) return '<li>In the Safari menu bar, choose <strong>File &gt; Add to Dock</strong>.</li><li>Click the HeavyMusix skull in your Dock any time to open the radio.</li>';
    if (firefox) return '<li>Press <strong>Ctrl+D</strong> (or <strong>Cmd+D</strong> on a Mac) to bookmark HeavyMusix.</li><li>Or make it your home page: <strong>Settings &gt; Home &gt; Homepage</strong>, then enter heavymusix.com/radio.</li>';
    return '<li>Click the <strong>install</strong> icon at the right end of the address bar, or open the browser menu (&#8942;) and choose <strong>Install HeavyMusix</strong> (in Edge: <strong>Apps &gt; Install this site as an app</strong>).</li><li>HeavyMusix gets its own icon on your desktop and taskbar.</li>';
  }
  function showHelp(opener){
    var d = document.getElementById('hmx-app');
    if (!d){
      d = document.createElement('dialog'); d.id = 'hmx-app'; d.setAttribute('aria-labelledby', 'hmx-app-h');
      document.body.appendChild(d);
      d.addEventListener('click', function(e){ if (e.target === d || e.target.closest('.app-close')) d.close(); });
      d.addEventListener('close', function(){ if (d._opener) try { d._opener.focus(); } catch (x) {} });
    }
    d.innerHTML = '<h2 id="hmx-app-h">Put HeavyMusix Radio on your phone or computer</h2>' +
      '<ol>' + steps() + '</ol>' +
      '<p class="muted">Want it to open every time you start your browser? Set your browser&rsquo;s start page or home page to <strong>heavymusix.com/radio</strong> (Settings &gt; On startup, or Settings &gt; Home page).</p>' +
      '<button type="button" class="btn app-close">Got it</button>';
    d._opener = opener;
    try { d.showModal(); } catch (x) { d.setAttribute('open', ''); }
    var c = d.querySelector('.app-close'); if (c) c.focus();
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('[data-install]');
    if (!b) return;
    e.preventDefault();
    if (deferred){
      var p = deferred; deferred = null;
      p.prompt();
      p.userChoice.then(function(r){ if (r.outcome !== 'accepted') deferred = p; }).catch(function(){});
      return;
    }
    showHelp(b);
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hideButtons); else hideButtons();
  if (standalone()) new MutationObserver(hideButtons).observe(document.body, {childList: true});   // pages load in place: keep the buttons hidden inside the app
})();

/* Pop-up headbanger (owner, Dec 7, 2026: "pop up characters appearing", "fun metal"). A HeavyMusix character
   pops up in the bottom-left corner once per visit with one line in Heavy's voice (clean, friendly, a little
   spooky), bangs its head and ducks back down. Tap it to send it away. Decorative only (aria-hidden), never
   covers the player on phones, and holds still for prefers-reduced-motion. window.hmPop(text) shows a line. */
(function(){
  if (window.hmPop || /[?&]popout=/.test(location.search)) return;
  var LINES = [
    'Get in the pit, MetalHead! 🤘',
    'New here? Hit play and get up front.',
    'Got a band? We want to hear it. Tap "Get heard".',
    'Hit a local show this week. Buy the shirt. Support the scene!',
    'Too quiet in here. Crank it up!',
    'Stay heavy! 🤘'
  ];
  /* Who pops up (owner, Dec 16, 2026: "I want the new characters"): the drummer on band pages, the bassist on
     tips and deal pages, the horned doorman in today's skin everywhere else. Files: images/pop/<who>.webp
     (head-banging loop) and <who>-still.webp for reduced motion. */
  function who(){
    var p = location.pathname;
    if (/\/bands(\/|\.html)|submit|unsigned-picks/.test(p)) return 'drummer';
    if (/series|band-kit|fair-deal|checklist/.test(p)) return 'bassist';
    return document.documentElement.getAttribute('data-skin') || 'blood';
  }
  var el = null, hideT = 0;
  function make(){
    if (el && document.body.contains(el)) return el;
    el = document.createElement('div'); el.id = 'hm-pop'; el.setAttribute('aria-hidden', 'true');
    el.innerHTML = '<img alt="" width="292" height="400"><p></p>';
    el.addEventListener('click', down);
    document.body.appendChild(el); return el;
  }
  function down(){ if (el) el.classList.remove('up'); clearTimeout(hideT); }
  /* Never under the player (Heavy, Dec 30, 2026: "Check player and pop up pop up covers it"): on phones the
     speech bubble reached under the open player. Stay down whenever the player overlaps any part of the
     character or his bubble, wherever the player was dragged or sized. */
  function dockCovers(){
    var d = document.getElementById('hmx-dock'); if (!d) return false;
    var r = d.getBoundingClientRect(); if (!r.width || !r.height) return false;
    var e = make(), w = e.offsetWidth || Math.min(innerWidth - 20, 400), h = e.offsetHeight || 200;
    var L = 0, R = 10 + w + 8, T = innerHeight - h - 8;
    return r.left < R && r.right > L && r.bottom > T && r.top < innerHeight;
  }
  setInterval(function(){ if (el && el.classList.contains('up') && dockCovers()) down(); }, 400);   // the player opened while he was up
  /* Never over a form (Dec 21, 2026: on phones the bubble covered the email sign-up's city box and Subscribe
     button). Stay down when any visible form field, button or embedded form (the sign-up box) sits in the
     corner he rises into, or while someone is typing in a form. */
  function formCovers(){
    var a = document.activeElement;
    if (a && /^(INPUT|TEXTAREA|SELECT|IFRAME)$/.test(a.tagName) && !(a.closest && a.closest('#hmx-dock'))) return true;
    var zoneR = Math.min(innerWidth, 440), zoneT = innerHeight - 360;
    var els = document.querySelectorAll('input[type=email],textarea,iframe:not([src*="youtube"])');   // sign-up boxes, not the search bars
    for (var i = 0; i < els.length; i++){
      if (els[i].closest && els[i].closest('#hmx-dock,#hm-pop,header,nav')) continue;
      var r = els[i].getBoundingClientRect();
      if (r.width && r.height && r.bottom > zoneT && r.top < innerHeight && r.left < zoneR && r.right > 0) return true;
    }
    return false;
  }
  document.addEventListener('focusin', function(ev){ var t = ev.target; if (t && /^(INPUT|TEXTAREA|SELECT|IFRAME)$/.test(t.tagName)) down(); });
  document.addEventListener('click', function(){ setTimeout(function(){ if (el && el.classList.contains('up') && formCovers()) down(); }, 600); }, true);   // a tap that opens the sign-up box sends him away
  window.addEventListener('scroll', function(){ if (el && el.classList.contains('up') && formCovers()) down(); }, {passive: true});
  window.addEventListener('blur', function(){ if (document.activeElement && document.activeElement.tagName === 'IFRAME') down(); });   // tapping into the sign-up box
  window.hmPop = function(text, soon){
    setTimeout(function(){
      var e = make(); e.querySelector('p').textContent = text;
      if (dockCovers() || formCovers()) return;
      var im = e.querySelector('img'), calm = false; try { calm = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (x) {}
      var src = 'images/pop/' + who() + (calm ? '-still' : '') + '.webp';
      function up(){ im.onload = im.onerror = null; void e.offsetWidth; e.classList.add('up'); clearTimeout(hideT); hideT = setTimeout(down, 6500); }
      if (im.getAttribute('src') === src && im.complete) up();
      else { im.onload = up; im.onerror = null; im.src = src; }                // rises only once his picture is ready
    }, soon ? 900 : 0);
  };
  var PAGE = [
    [/news|this-week-in-metal/, 'Fresh metal news. Read it loud.'],
    [/arizona-metal-shows|arizona-metal-tours/, 'Grab your crew and hit a show this week. Support the scene!'],
    [/arizona/, 'Arizona metal: desert heat, heavy riffs.'],
    [/submit|fair-deal|series|band-kit/, 'Got a band? We want to hear it. And we\u2019ve got your back.'],
    [/bands\//, 'Riff approved? Star this band so you never lose \u2019em.'],
    [/history/, 'Metal history went down on this day. Bang your head to it.']
  ];
  function pick(){
    var path = location.pathname;
    for (var i = 0; i < PAGE.length; i++) if (PAGE[i][0].test(path) && Math.random() < 0.7) return PAGE[i][1];
    return LINES[Math.floor(Math.random() * LINES.length)];
  }
  /* A burst of horns from the Play button when the radio starts. */
  window.hmHorns = function(){
    try { if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch (x) {}
    var src = document.activeElement && document.activeElement.getBoundingClientRect ? document.activeElement.getBoundingClientRect() : null;
    var x0 = src && src.width ? src.left + src.width / 2 : innerWidth / 2, y0 = src && src.height ? src.top + src.height / 2 : innerHeight / 2;
    for (var i = 0; i < 9; i++){
      var h = document.createElement('span'); h.className = 'hm-horn'; h.setAttribute('aria-hidden', 'true'); h.textContent = '\uD83E\uDD18';
      var a = -Math.PI / 2 + (Math.random() - .5) * 2.2, d = 90 + Math.random() * 110;
      h.style.left = (x0 - 13) + 'px'; h.style.top = (y0 - 13) + 'px';
      h.style.setProperty('--dx', Math.round(Math.cos(a) * d) + 'px'); h.style.setProperty('--dy', Math.round(Math.sin(a) * d) + 'px');
      h.style.setProperty('--rot', Math.round((Math.random() - .5) * 120) + 'deg'); h.style.animationDelay = (i * 35) + 'ms';
      document.body.appendChild(h); setTimeout(function(n){ return function(){ n.remove(); }; }(h), 1400);
    }
  };
  function greet(){
    var seen = false; try { seen = sessionStorage.getItem('hm-pop') === '1'; sessionStorage.setItem('hm-pop', '1'); } catch (x) {}
    if (seen) return;
    setTimeout(function(){ window.hmPop(pick()); }, 9000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', greet); else greet();
})();
