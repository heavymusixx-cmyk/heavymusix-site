/* The doors (owner, Dec 16, 2026: "go ahead and update the site with those openings using new skins").
   Every time someone arrives at the home page, the HeavyMusix character forces the doors open onto the site
   in the current skin (a short hold on the logo, then about 3 seconds). Owner, Dec 16, 2026: "Always come up", a tap sends him away. Already inside
   the site (tapping the logo, a menu link or Back) goes straight to the home page, no doors (owner, Dec 2026).
   - Runs in <head> so the doors cover the page before it paints. Home page only, full page loads only.
   - No Skip button (owner, Dec 2026: "No skip. It's really fast"); a tap anywhere or Esc still ends it. Never shown with reduced motion or data saver.
   - If the video can't play, the doors simply open on their own. Nothing is ever left covering the page.
   - The character is images/doors/<skin>.mp4: color in the top half, its cutout in the bottom half, drawn
     with WebGL so it stands in front of the real page on every phone and computer.
   Preview any time: heavymusix.com/?doors=1 (add &skin=halloween and so on). Turn it all off: set ON to false. */
(function(){
  var ON = true;
  var HOLD = 1800;   // owner, Dec 18, 2026: a moment to read the logo on the closed doors before they burst open (ms, counted once the logo shows)
  var D = document.documentElement, q = location.search, force = /[?&]doors=1/.test(q);
  if (!ON || !/^\/(index\.html)?$/.test(location.pathname) || /[?&]popout=/.test(q)) return;
  if (!force && location.hash) return;                                   // a link to one section goes straight there
  var nav = 'navigate'; try { nav = performance.getEntriesByType('navigation')[0].type; } catch (e) {}
  if (!force && (nav === 'back_forward' || (nav !== 'reload' && document.referrer.indexOf(location.origin + '/') === 0))) return;   // already inside the site (the logo, a menu link, Back): straight to the page
  var skin = D.getAttribute('data-skin') || 'blood';
  try {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (navigator.connection && navigator.connection.saveData) return;
  } catch (e) {}

  var css = document.createElement('style');
  css.textContent =
    'html.hmd,html.hmd body{overflow:hidden}html.hmd:not(.hmd-on){background:#0a0506}html.hmd:not(.hmd-on) body{visibility:hidden}' +   // nothing shows before the doors do
    '#hmd{position:fixed;inset:0;z-index:99991;overflow:hidden;cursor:pointer}' +
    '#hmd .sh{position:absolute;inset:0;background:radial-gradient(60% 45% at 50% 38%,rgba(var(--glow,209,22,31),.5),transparent),rgba(0,0,0,.6)}' +
    '#hmd .dr{position:absolute;top:0;bottom:0;width:50%;overflow:hidden;will-change:transform}' +
    '#hmd.go .dl{box-shadow:inset -3px 0 var(--holb,var(--blood-hot)),0 0 60px #000}#hmd.go .dr2{box-shadow:inset 3px 0 var(--holb,var(--blood-hot)),0 0 60px #000}' +   // no seam line while the logo is read (owner, Dec 18, 2026); it shows once he starts pushing
    '#hmd .dl{left:0;width:calc(50% + 1px);background:linear-gradient(90deg,var(--hol2,#0d0809),var(--hol1,var(--blood)) 55%,var(--hol1,var(--blood)))}' +   // the doors meet in one smooth color: no dark crack down the middle (owner, Dec 18, 2026)
    '#hmd .dr2{right:0;background:linear-gradient(270deg,var(--hol2,#0d0809),var(--hol1,var(--blood)) 55%,var(--hol1,var(--blood)))}' +
    'html:not([data-skin=christmas]):not([data-skin=newyear]):not([data-skin=valentine]):not([data-skin=stpatrick]):not([data-skin=july4]):not([data-skin=halloween]):not([data-skin=thanksgiving]) #hmd .dr::before{content:"";position:absolute;inset:0;background:rgba(0,0,0,.45)}' +
    '#hmd .st{position:absolute;top:0;width:100vw;height:84px;background:var(--strip,none) 0 0/auto 84px repeat-x}#hmd .st.b{top:auto;bottom:0}#hmd .dl .st{left:0}#hmd .dr2 .st{right:0}' +
    '#hmd canvas{position:absolute;pointer-events:none}' +
    // the shock flash (owner, Dec 18, 2026: "a big shock eye catching flash", "first a flash, wall shows up"): ONE burst of light, then the wall appears out of it, plus a jolt.
    // One flash only, well under the 3-flashes-a-second accessibility limit; never shown with reduced motion (the doors skip entirely).
    '#hmd .fl{position:absolute;inset:0;opacity:0;pointer-events:none;mix-blend-mode:screen;background:radial-gradient(circle at 50% 46%,#fff 0,#fff 30%,rgba(var(--glow,209,22,31),.95) 62%,rgba(var(--glow,209,22,31),.6) 100%)}' +
    '#hmd .fl{opacity:1}#hmd .fl.on{animation:hmdf .7s ease-out forwards}@keyframes hmdf{0%,12%{opacity:1}100%{opacity:0}}' +
    '#hmd.bang{animation:hmdj .32s ease-out}@keyframes hmdj{0%,100%{transform:none}20%{transform:translate(-7px,4px)}45%{transform:translate(6px,-5px)}70%{transform:translate(-3px,2px)}}';
  document.head.appendChild(css); D.classList.add('hmd');

  var logo = new Image(); logo.src = 'images/doors/logo.webp';
  var v = document.createElement('video'); v.muted = true; v.defaultMuted = true; v.playsInline = true; v.preload = 'auto';
  v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.src = 'images/doors/' + skin + '.mp4'; v.load();
  var root, L, R, cv, gl, lc = [], done = false, raf = 0, start = 0, own = 0, holdEnd = 0, kicked = false, flashed = false, bad = false;
  var safety = setTimeout(end, 9000 + HOLD);                                    // whatever happens, the page is free

  function cl(x){ return x < 0 ? 0 : x > 1 ? 1 : x; }
  function ss(x){ x = cl(x); return x * x * (3 - 2 * x); }
  function size(){
    var vw = innerWidth, vh = innerHeight, h = Math.max(vh, vw < vh ? vw / .5625 : vh), w = h * .5625;
    root.W = vw; root.C = w;
    cv.style.cssText = 'width:' + w + 'px;height:' + h + 'px;left:' + (vw - w) / 2 + 'px;top:' + (vh - h) / 2 + 'px';
    var dpr = Math.min(2, devicePixelRatio || 1), lw = Math.min(vw * .92, 760);
    lc.forEach(function(c, i){ var cw = i > 1 ? vw : vw / 2; c.width = cw * dpr; c.height = lw * .36 * dpr; c.style.cssText = 'width:' + cw + 'px;height:' + lw * .36 + 'px;top:' + vh * .42 + 'px;' + (i === 1 ? 'right:0' : 'left:0'); c.lw = lw; c.dpr = dpr; c.dirty = true; });
  }
  function drawLogo(t, whole){                                           // the logo ripples like a flag: one whole piece while the doors are shut
    if (!logo.naturalWidth) return;                                      // (no crack through the hand, owner Dec 18, 2026), split across both doors once they move
    lc.forEach(function(c, i){
      var x = c.getContext('2d'), on = whole ? i > 1 : i < 2;
      x.setTransform(c.dpr, 0, 0, c.dpr, 0, 0);
      if (!on) { if (c.dirty) { x.clearRect(0, 0, root.W, c.height); c.dirty = false; } return; }
      var k = c.lw / logo.naturalWidth, H = logo.naturalHeight * k, x0 = (root.W - c.lw) / 2 - (i === 1 ? root.W / 2 : 0);
      x.clearRect(0, 0, root.W, c.height); c.dirty = true;
      for (var u = 0; u < logo.naturalWidth; u += 4) x.drawImage(logo, u, 0, 4, logo.naturalHeight, x0 + u * k, c.lw * .06 + c.lw * .011 * Math.sin(u * .0105 - t * 4.2), 4 * k + .6, H);
    });
  }
  function webgl(){
    gl = cv.getContext('webgl', {alpha: true, premultipliedAlpha: true, antialias: false}); if (!gl) return;
    function sh(t, s){ var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
    var p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, 'attribute vec2 a;varying vec2 u;void main(){u=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, 'precision mediump float;varying vec2 u;uniform sampler2D s;uniform float f;void main(){float y=clamp(u.y,.002,.998)*.5;vec3 c=texture2D(s,vec2(u.x,y)).rgb;float a=smoothstep(.1,.9,texture2D(s,vec2(u.x,y+.5)).r);float e=mix(1.,smoothstep(0.,.07,u.x)*smoothstep(0.,.07,1.-u.x),f);gl_FragColor=vec4(min(c,vec3(a))*e,a*e);}'));
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { gl = null; return; }
    gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); var a = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); ['MIN_FILTER', 'MAG_FILTER'].forEach(function(n){ gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + n], gl.LINEAR); });
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    p.f = gl.getUniformLocation(p, 'f'); gl.prog = p;
  }
  function build(){
    if (done) return;
    root = document.createElement('div'); root.id = 'hmd'; root.setAttribute('aria-hidden', 'true');
    root.innerHTML = '<div class="sh"></div><div class="dr dl"><div class="st"></div><div class="st b"></div><canvas aria-hidden="true"></canvas></div><div class="dr dr2"><div class="st"></div><div class="st b"></div><canvas aria-hidden="true"></canvas></div><canvas class="lg" aria-hidden="true"></canvas><div class="fl"></div><canvas class="him" aria-hidden="true"></canvas>';
    document.body.insertBefore(root, document.body.firstChild); D.classList.add('hmd-on');
    L = root.querySelector('.dl'); R = root.querySelector('.dr2'); lc = [L.querySelector('canvas'), R.querySelector('canvas'), root.querySelector('.lg')]; cv = root.querySelector('.him');
    cv.width = 540; cv.height = 960; webgl(); size(); addEventListener('resize', size);
    root.addEventListener('click', end); document.addEventListener('keydown', key);
    start = performance.now(); raf = requestAnimationFrame(tick);
    if (gl){ v.addEventListener('error', fail); v.addEventListener('ended', end); }
  }
  function fail(){ if (kicked) own = own || performance.now(); else bad = true; }
  function kick(){                                                       // the hold is over: he forces the doors
    kicked = true; root.classList.add('go');
    if (!gl || bad) { own = performance.now(); return; }
    var go = function(){ if (own || done || !v.paused) return; var p = v.play(); if (p && p.catch) p.catch(fail); };
    if (v.readyState >= 3) go(); else v.addEventListener('canplay', go, {once: true});
    setTimeout(function(){ if (!v.currentTime) { fail(); v.pause(); } }, 2600);     // slow connection: open without him
  }
  function key(e){ if (e.key === 'Escape') end(); }
  function tick(n){
    if (done) return; raf = requestAnimationFrame(tick);
    if (!flashed && (logo.naturalWidth || n - start > 1500)) { flashed = true; root.querySelector('.fl').classList.add('on'); root.classList.add('bang'); }   // the flash comes first, the wall appears out of it (owner, Dec 18, 2026)
    if (!holdEnd && (logo.naturalWidth || n - start > 1500)) holdEnd = n + HOLD + 500;   // + the flash fading, so the logo still gets its full time to be read   // the hold starts once the logo is on the doors
    if (!kicked && holdEnd && n >= holdEnd) kick();
    var T = own ? .9 + (n - own) / 1000 : v.currentTime, t = T < 1.5 ? .3 + T * 1.467 : 2.5 + (T - 1.5), half = root.C / 2, rip = Math.pow(cl((t - 2.12) / .38), 2);
    if (own && T > 2.1) return end();
    var p = own ? 0 : .05 * ss((t - .35) / .4) + .16 * ss((t - 1) / .25) + .2 * ss((t - 1.5) / .25);
    var x = (p + .75 * rip) * half + Math.pow(own ? rip : cl((T - 1.47) / .16), 1.6) * Math.max(0, root.W / 2 + 40 - half) + (!own && t > 1 && t < 2.2 ? Math.sin(t * 70) * .011 * half : 0);
    L.style.transform = 'translate3d(' + -x + 'px,0,0)'; R.style.transform = 'translate3d(' + x + 'px,0,0)';
    root.firstChild.style.opacity = 1 - ss((T - 1.75) / 1.05);
    if (x < root.W / 2) drawLogo((n - start) / 1000, x < .5);
    if (gl && !own && v.readyState >= 2 && v.currentTime > 0){
      try { gl.viewport(0, 0, 540, 960); gl.uniform1f(gl.prog.f, root.W > root.C ? 1 : 0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, v); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } catch (x2) { own = n; }
    }
  }
  function end(){
    if (done) return; done = true; clearTimeout(safety); cancelAnimationFrame(raf); removeEventListener('resize', size); document.removeEventListener('keydown', key);
    try { v.pause(); v.removeAttribute('src'); v.load(); } catch (x) {}
    D.classList.remove('hmd', 'hmd-on'); if (root && root.parentNode) root.parentNode.removeChild(root);
  }
  function go(){ try { build(); } catch (x) { end(); } }
  if (document.body) go(); else {                                        // the moment <body> exists, before the page paints
    var mo = new MutationObserver(function(){ if (document.body){ mo.disconnect(); go(); } }); mo.observe(D, {childList: true});
    document.addEventListener('DOMContentLoaded', function(){ if (!root && !done) go(); });
  }
})();
