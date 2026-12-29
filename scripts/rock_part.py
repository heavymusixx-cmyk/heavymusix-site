# ---------------------------------------------------------------- HeavyMusix Rock (Heavy, Dec 28, 2026)
# "Like to see if we can add Metal and Rock so people know we offer both", "even cross over"; the Metal | Rock switch he
# approved the same day. Writes rock.html: the 24/7 hard rock playlist, rock and crossover news, rock and crossover shows.
# Metal is metal and rock is rock: this page never loads radio.js, so the metal radio is never on it, and it lists only
# rock bands (social/rock_playlist_draft.json) and crossover bands (social/crossover.json). A mixed bill shows its rock names.
# Executed inside build_pages.py (exec) after world_shows_part.py: uses W_ROWS, news, esc, slug_of, fmt_date, cut, FOOTER.
_rk_cross = load_json("social/crossover.json", {}).get("crossover", {}).get("bands", [])
_rk_draft = load_json("social/rock_playlist_draft.json", {})
_rk_block = {_nh(b) for b in load_json("rotator/not_here.json", {}).get("bands", [])}
_rk_bands = {}
for _b in _rk_cross + [e["band"] for e in _rk_draft.get("ranked", []) + _rk_draft.get("your_call", [])
                       if e.get("fit") is not False and not e.get("cut")]:
    if _nh(_b) not in _rk_block:
        _rk_bands.setdefault(_nh(_b), _b)
_rk_pid = _rk_draft.get("playlist_id", "")
_RK_MOODS = json.dumps([[m["id"], m["name"]] for m in load_json("social/rock_moods.json", {}).get("moods", [])], ensure_ascii=False)

_rk_rows, _rk_seen = [], set()
for _r in sorted(W_ROWS, key=lambda r: r["d"]):
    _names = [_x.strip() for _x in re.split(r",|\+", re.sub(r"\([^)]*\)", "", _r["bands"]))]
    _mine = [_rk_bands[_nh(_x)] for _x in _names if _nh(_x) in _rk_bands]
    _k = (_r["d"], _r["name"], tuple(_mine))
    if _mine and _k not in _rk_seen:
        _rk_seen.add(_k)
        _rk_rows.append((_r, _mine))


def _rk_show(r, mine):
    d = datetime.date.fromisoformat(r["d"])
    place = ", ".join(x for x in (r["name"], r["region"] or r["country"]) if x)
    return (f'<li><time datetime="{r["d"]}">{d.strftime("%a, %b %-d, %Y")}</time><strong>{esc(", ".join(mine))}</strong>'
            f'<span>{esc(place)}{" &middot; " + esc(r["venue"]) if r["venue"] else ""}</span></li>')


def _rk_is_news(n):
    t = n["title"]
    if re.match(r"On this day|New Metal Friday|New metal releases|Big week|This week|Today in", t, re.I):
        return False
    if (TODAY - datetime.date.fromisoformat(n["date"])).days > 60:
        return False
    return any(len(b) > 3 and re.search(r"(?<![\w])" + re.escape(b) + r"(?![\w])", t)
               for b in _rk_cross + [b for b in _rk_bands.values() if " " in b or b in _rk_cross])


_rk_news = [n for n in news if _rk_is_news(n)][:8]
_rk_newshtml = "".join(f'<li><a href="news/{esc(slug_of(n))}.html">{esc(n["title"])}</a><span>{fmt_date(n["date"])}</span></li>' for n in _rk_news)
_rk_first = "".join(_rk_show(*x) for x in _rk_rows[:10])
_rk_more = "".join(_rk_show(*x) for x in _rk_rows[10:200])
_rk_desc = ("Free 24/7 hard rock, classic rock, glam and grunge: AC/DC, Guns N' Roses, Van Halen, Led Zeppelin and more, "
            "plus rock news and shows. No sign-up. HeavyMusix Rock.")
_rk_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>HeavyMusix Rock | Free 24/7 Hard Rock Playlist, Rock News and Shows</title>
<meta name="description" content="{esc(_rk_desc)}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{SITE}rock.html">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HeavyMusix">
<meta property="og:title" content="HeavyMusix Rock | Free 24/7 Hard Rock Playlist, Rock News and Shows">
<meta property="og:description" content="{esc(_rk_desc)}">
<meta property="og:url" content="{SITE}rock.html">
<meta property="og:image" content="{SITE}images/brand/rock-share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#0a0a0d">
<script src="skin.js?v=7"></script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=New+Rocker&family=Archivo:wght@500;700&display=swap" rel="stylesheet">
<style>
:root{{--a:#e8962a;--at:#f5b24a;--ag:232,150,42;--ai:#140d02;--strip:none}}   /* rock amber; every holiday and weekly skin swaps the accent (Heavy, Dec 28, 2026: "Should work for all the skins") */
html[data-skin=crypt]{{--a:#c9a14a;--at:#d4a94e;--ag:201,161,74}}html[data-skin=toxic]{{--a:#7fd61a;--at:#9ef01a;--ag:127,214,26}}html[data-skin=frost]{{--a:#7db6f5;--at:#9cc9ff;--ag:90,160,240}}
html[data-skin=valentine]{{--a:#ff6b84;--at:#ff8a9d;--ag:255,79,106;--strip:url(images/skins/strip-hearts.svg)}}html[data-skin=stpatrick]{{--a:#3fd47a;--at:#4fe08a;--ag:63,212,122;--strip:url(images/skins/strip-shamrocks.svg)}}html[data-skin=july4]{{--a:#f2f4f8;--at:#ff7a80;--ag:90,140,240;--strip:url(images/skins/strip-bunting.svg)}}
html[data-skin=halloween]{{--a:#ff8a1f;--at:#ff9d42;--ag:255,138,31;--strip:url(images/skins/strip-bats.svg)}}html[data-skin=thanksgiving]{{--a:#e08a1e;--at:#f0a23a;--ag:224,138,30;--strip:url(images/skins/strip-leaves.svg)}}html[data-skin=christmas]{{--a:#ff6a6e;--at:#ff7a7e;--ag:224,38,47;--strip:url(images/skins/strip-lights.svg)}}html[data-skin=newyear]{{--a:#f2c94c;--at:#f2c94c;--ag:242,201,76;--strip:url(images/skins/strip-confetti.svg)}}
.deco{{height:26px;background:var(--strip) 0 0/auto 26px repeat-x}}html:not([data-skin=valentine]):not([data-skin=stpatrick]):not([data-skin=july4]):not([data-skin=halloween]):not([data-skin=thanksgiving]):not([data-skin=christmas]):not([data-skin=newyear]) .deco{{display:none}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;background:#0a0a0d;color:#ece9e1;font:500 16px/1.5 Archivo,system-ui,sans-serif}}
a{{color:#ece9e1}}a:hover{{color:#fff}}:focus-visible{{outline:3px solid #fff;outline-offset:2px}}
.skip{{position:absolute;left:-999px}}.skip:focus{{left:8px;top:8px;background:#fff;color:#000;padding:10px;z-index:9}}
.sideswitch{{display:flex;justify-content:center;background:#050506;border-bottom:1px solid #26252a}}
.sideswitch a{{display:flex;align-items:center;justify-content:center;min-height:44px;padding:0 26px;font:700 13px/1 Archivo,system-ui,sans-serif;letter-spacing:.22em;text-transform:uppercase;text-decoration:none;color:#a39f95;border-bottom:3px solid transparent}}
.sideswitch a[aria-current]{{color:#ece9e1;border-color:var(--a)}}
.bar{{display:flex;justify-content:space-between;align-items:center;max-width:1120px;margin:-12px auto 0;text-align:left}}.dd summary{{list-style:none;display:flex;align-items:center;gap:10px;min-height:44px;color:#ece9e1;font:700 13px/1 Archivo,system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase}}.dd summary::-webkit-details-marker{{display:none}}.dd summary.join{{background:var(--a);color:var(--ai);padding:0 18px;font-size:12px}}
.top{{position:relative}}.pan{{position:absolute;z-index:20;left:16px;right:16px;top:58px;max-width:860px;margin:0 auto;padding:18px;background:#101015;border:1px solid #57525e;border-top:2px solid var(--a)}}.r .pan{{left:auto;width:min(360px,calc(100vw - 32px))}}
.pan p{{margin:8px 0 2px;color:var(--at);font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase}}.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:6px 20px;margin-top:10px}}.cols a{{display:flex;align-items:center;min-height:44px;text-decoration:none;font-weight:700}}.cols a:hover{{text-decoration:underline}}.r .btn{{width:100%;margin:6px 0}}.sm{{font-size:14px;color:#b9b3a6}}
.pan form{{display:flex;gap:8px}}.pan input{{flex:1;min-width:0;min-height:44px;padding:0 12px;background:#0a0a0d;color:#ece9e1;border:1px solid #57525e;font:inherit}}.pan button{{min-height:44px;padding:0 16px;background:var(--a);color:var(--ai);border:0;font:700 14px/1 Archivo,system-ui,sans-serif;cursor:pointer}}
@media(min-width:900px){{.top>a{{margin-top:-34px;display:inline-block}}}}
.top{{text-align:center;padding:22px 16px 0}}.top img{{width:min(270px,64vw);height:auto;display:block;margin:0 auto}}
.rk{{font-weight:700;font-size:15px;letter-spacing:.6em;padding-left:.6em;color:var(--at)}}.tag{{margin:8px 0 0;font-weight:700;font-size:13px;letter-spacing:.14em;color:#b9b3a6;text-transform:uppercase}}
.pages{{display:flex;justify-content:center;gap:clamp(14px,4vw,48px);margin-top:12px;font-weight:700;font-size:clamp(12px,3.3vw,15px);letter-spacing:.12em;text-transform:uppercase}}.pages a{{display:flex;align-items:center;min-height:44px;text-decoration:none}}
.tick{{border-top:1px solid #26252a;border-bottom:1px solid #26252a;overflow:hidden;white-space:nowrap;margin-top:10px;font-weight:700;font-size:15px}}
.move{{display:inline-flex;animation:mv 34s linear infinite}}.move>span{{flex:none;min-width:100vw;padding:11px 40px 11px 14px}}.tick:hover .move{{animation-play-state:paused}}
.move b{{color:var(--at);letter-spacing:.16em;font-size:12px;margin-right:8px;text-transform:uppercase}}.move i{{font-style:normal;margin-right:40px}}.move a{{text-decoration:none}}.move a:hover{{text-decoration:underline}}
@keyframes mv{{to{{transform:translateX(-50%)}}}}@media(prefers-reduced-motion:reduce){{.move{{animation:none}}.move>span+span{{display:none}}html{{scroll-behavior:auto}}}}
.hero{{text-align:center;padding:26px 16px 30px;background:radial-gradient(60% 80% at 50% 100%,rgba(var(--ag),.2),transparent)}}
h1,h2{{font-family:'New Rocker',Georgia,serif;font-weight:400;line-height:1.1;text-wrap:balance}}h1{{font-size:clamp(34px,6vw,58px);margin:0 auto 18px;max-width:900px}}h2{{font-size:clamp(28px,4.4vw,40px);margin:0 0 10px}}
.go{{display:inline-flex;align-items:center;gap:14px;width:min(380px,100%);padding:10px 14px;background:var(--a);color:var(--ai);border:0;font:inherit;text-align:left;cursor:pointer}}.go:hover{{background:var(--at)}}
.go .c{{flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;background:#fff}}.go strong{{display:block;letter-spacing:.18em;text-transform:uppercase;font-size:15px}}.go small{{font-size:13px}}
#stage{{max-width:560px;margin:18px auto 0}}#stage .v{{position:relative;aspect-ratio:16/9;background:#000;border:2px solid var(--a)}}#stage iframe{{position:absolute;inset:0;width:100%;height:100%}}
.ctl{{display:flex;justify-content:center;gap:10px;margin-top:10px}}.ctl button,.btn{{min-height:44px;padding:0 18px;background:#17161b;color:#ece9e1;border:1px solid #4a4650;font:700 14px/1 Archivo,system-ui,sans-serif;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center}}.btn.y{{background:var(--a);color:var(--ai);border-color:var(--a)}}
.moods{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;max-width:760px;margin:18px auto 0}}.moods[hidden]{{display:none}}.moods button{{min-height:44px;padding:0 16px;background:transparent;color:#ece9e1;border:1px solid #57525e;font:700 14px/1 Archivo,system-ui,sans-serif;cursor:pointer}}.moods button:hover{{border-color:var(--a)}}.moods button[aria-pressed=true]{{background:var(--a);border-color:var(--a);color:var(--ai)}}
.note{{color:#b9b3a6;margin:12px 0 0;font-size:15px}}
section.s{{max-width:1040px;margin:0 auto;padding:38px 16px 8px}}.s ul{{list-style:none;margin:0;padding:0}}.s li{{padding:13px 0;border-top:1px solid #26252a}}.s li a{{font-weight:700;font-size:18px;text-decoration:none}}.s li a:hover{{text-decoration:underline}}.s li span{{display:block;color:#b9b3a6;font-size:15px}}
#shows li{{display:grid;grid-template-columns:170px 1fr;gap:0 18px}}#shows time{{color:var(--at);font-weight:700;grid-row:span 2}}#shows strong{{font-size:18px}}@media(max-width:600px){{#shows li{{display:block}}#shows time,#shows strong{{display:block}}.sideswitch a{{flex:1 1 0}}}}
summary{{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700;color:var(--at)}}.row{{display:flex;flex-wrap:wrap;gap:12px;margin-top:14px}}
.bands{{color:#d5d0c5;line-height:1.9}}footer{{margin-top:44px;padding:26px 16px 40px;border-top:1px solid #26252a;text-align:center;color:#b9b3a6;font-size:14px}}footer a{{display:inline-flex;align-items:center;min-height:44px;margin:0 9px}}
</style>
</head>
<body>
<!-- Built by scripts/rock_part.py. Do not edit by hand. -->
<a class="skip" href="#main">Skip to content</a>
<nav class="sideswitch" aria-label="Metal or rock"><a href="/">Metal</a><a href="rock.html" aria-current="page">Rock</a></nav>
<header class="top"><div class="bar">
<details class="dd" name="top"><summary><svg aria-hidden="true" width="22" height="14" viewBox="0 0 22 14" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 2h20M1 12h20"/></svg>Menu</summary><div class="pan">
<form action="search.html" role="search"><input type="search" name="q" placeholder="Band, song, city or story" aria-label="Search HeavyMusix"><button type="submit">Search</button></form>
<div class="cols"><div><p>Rock side</p><a href="rock.html#main">Listen free</a><a href="rock.html#shows">Rock shows</a><a href="rock.html#news">Rock news</a><a href="rock.html#bands">On the playlist</a></div>
<div><p>For bands</p><a href="submit.html">Get heard</a><a href="series.html">Band Survival Kit</a><a href="fair-deal.html">Fair Deal calculator</a></div>
<div><p>Metal side</p><a href="/">Metal home</a><a href="metal-shows.html">Metal shows</a><a href="metal-festivals.html">Festivals</a><a href="news.html">Metal news</a></div>
<div><p>HeavyMusix</p><a href="about.html">About</a><a href="ideas.html">Share an idea</a></div></div></div></details>
<details class="dd r" name="top"><summary class="join">Join free</summary><div class="pan"><p>Follow the rock side</p><a class="btn y" href="https://www.youtube.com/@HeavyMusixRock?sub_confirmation=1" target="_blank" rel="noopener">HeavyMusix Rock on YouTube</a>
<p>Get the free email</p><a class="btn" href="newsletter.html">The HeavyMusix email, every Tuesday</a><span class="sm">Metal news and shows, crossover bands included. One-click unsubscribe.</span></div></details></div><a href="rock.html" aria-label="HeavyMusix Rock"><img src="images/doors/logo.webp" alt="HeavyMusix" width="1000" height="231"></a><div class="rk">ROCK</div><p class="tag">Where the Rockers live.&trade;</p>
<nav class="pages" aria-label="On this page"><a href="rock.html#shows">Shows</a><a href="rock.html#news">News</a><a href="rock.html#bands">Bands</a><a href="rock.html#heard">Get heard</a></nav></header>
<div class="tick" id="tick" hidden><div class="move"><span></span><span aria-hidden="true"></span></div></div>
<div class="deco" aria-hidden="true"></div>
<main id="main">
<div class="hero"><h1>Hard rock with the volume up. Free, 24/7.</h1>
<button class="go" id="go" type="button"><span class="c" aria-hidden="true"><svg width="16" height="18" viewBox="0 0 16 18"><path d="M2 1l13 8-13 8z" fill="#111"/></svg></span><span><strong id="golab">Listen free</strong><small>24/7 hard rock playlist. No sign-up.</small></span></button>
<div class="moods" id="moods" role="group" aria-label="Pick a mix" hidden></div>
<div id="stage" hidden><div class="v"><div id="yt"></div></div><div class="ctl"><button type="button" id="pv">Back</button><button type="button" id="st">Stop</button><button type="button" id="nx">Next song</button></div></div>
<p class="note" id="say" role="status">New songs added daily. Shuffled every day.</p>
<p class="note"><a href="https://www.youtube.com/playlist?list={esc(_rk_pid)}" target="_blank" rel="noopener">Open the playlist on YouTube</a></p></div>
<section class="s" id="shows"><h2>Rock shows</h2>{f'<p class="note" style="margin:0 0 14px">{len(_rk_rows)} upcoming dates from rock bands and the bands both sides claim.</p><ul>{_rk_first}</ul>' if _rk_first else '<p class="note">New dates are added every day.</p>'}
{f'<details><summary>Show {min(len(_rk_rows), 200) - 10} more dates</summary><ul>{_rk_more}</ul></details>' if _rk_more else ''}</section>
<section class="s" id="news"><h2>Rock news</h2><ul>{_rk_newshtml or '<li>New stories soon.</li>'}</ul></section>
<section class="s" id="bands"><h2>On the playlist</h2><p class="bands" id="bandlist">AC/DC, Guns N&rsquo; Roses, Led Zeppelin, Van Halen and more.</p>
<div class="row"><a class="btn y" href="https://www.youtube.com/@HeavyMusixRock?sub_confirmation=1" target="_blank" rel="noopener">Follow HeavyMusix Rock on YouTube</a><a class="btn" href="/">Go to the metal side</a></div></section>
<section class="s" id="heard"><h2>Got a rock band?</h2><p>HeavyMusix is free for bands and never exclusive. Nobody can pay for a spot.</p><div class="row"><a class="btn" href="submit.html">What we do for bands</a></div></section>
</main>
<footer><a href="about.html">About</a><a href="privacy.html">Privacy</a><a href="mailto:info@heavymusix.com">Contact</a><p>&copy; {TODAY.year} HeavyMusix, Phoenix, Arizona. All rights reserved.<br>Free to express, never to harm. Hate and racism are not welcome here.</p></footer>
<script>
(function(){{
  var P, S=[], M={{}}, bad=0, el=function(i){{return document.getElementById(i);}};
  function ev(p){{try{{goatcounter.count({{path:p,title:p,event:true}});}}catch(e){{}}}}
  function line(b,s,l){{var o=document.createElement('i'),k=document.createElement('b');k.textContent=l;o.appendChild(k);o.appendChild(document.createTextNode(b+' \\u00b7 '+s));return o;}}
  var X=[],xi=0,cur=0,CN=innerWidth>=1000?4:2;
  function extra(x){{if(!X.length)return;for(var k=0;k<CN;k++){{var o=X[(xi+k)%X.length],s=line('','',o.k),a=document.createElement('a');s.lastChild.textContent='';a.href=o.u;a.textContent=o.t;if(/^https/.test(o.u)){{a.target='_blank';a.rel='noopener';}}s.appendChild(a);x.appendChild(s);}}}}
  function speed(){{var m=document.querySelector('.move'),w=m.firstElementChild.offsetWidth;if(w)m.style.animationDuration=Math.max(12,Math.round(w/45))+'s';}}
  fetch('show/scroll.json',{{cache:'no-cache'}}).then(function(r){{return r.json();}}).then(function(d){{var t=new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,10);X=(d.rock||[]).filter(function(o){{return !o.d||o.d>=t;}});show(cur);}}).catch(function(){{}});
  document.querySelector('.move').addEventListener('animationiteration',function(){{if(X.length<5)return;xi=(xi+CN)%X.length;var m=this;m.style.animation='none';show(cur);void m.offsetWidth;m.style.animation='';speed();}});
  function show(i){{cur=i;if(!S.length)return;var a=S[i%S.length],b=S[(i+1)%S.length];[].forEach.call(document.querySelectorAll('.move>span'),function(x){{x.textContent='';x.appendChild(line(a.n,a.t,'Now playing'));x.appendChild(line(b.n,b.t,'Up next'));extra(x);}});el('tick').hidden=false;speed();}}
  var start=0, ready=fetch('show/rock_playlist.json',{{cache:'no-cache'}}).then(function(r){{return r.json();}}).then(function(d){{
    ALL=d.songs||[];moods();S=ALL.slice();start=Math.floor(Math.random()*S.length);S=S.slice(start).concat(S.slice(0,start));S.forEach(function(s,i){{M[s.v]=i;}});show(0);
    var seen={{}},n=[];S.forEach(function(s){{if(!seen[s.n]){{seen[s.n]=1;n.push(s.n);}}}});n.sort();if(n.length)el('bandlist').textContent=n.join(', ')+'.';}}).catch(function(){{}});
  var ALL=[],NAMES={_RK_MOODS};
  function moods(){{var box=el('moods'),list=[['','All rock']].concat(NAMES.filter(function(m){{return ALL.filter(function(s){{return (s.m||[]).indexOf(m[0])>-1;}}).length>=8;}}));
    if(list.length<2)return;list.forEach(function(m){{var b=document.createElement('button');b.type='button';b.textContent=m[1];b.setAttribute('aria-pressed',m[0]?'false':'true');b.onclick=function(){{pick(m[0],b);}};box.appendChild(b);}});box.hidden=false;}}
  function pick(id,b){{[].forEach.call(el('moods').children,function(x){{x.setAttribute('aria-pressed',x===b?'true':'false');}});
    var l=ALL.filter(function(s){{return !id||(s.m||[]).indexOf(id)>-1;}}),k=Math.floor(Math.random()*l.length);S=l.slice(k).concat(l.slice(0,k));M={{}};S.forEach(function(s,i){{M[s.v]=i;}});show(0);ev('rock-mix/'+(id||'all'));
    if(P&&P.loadPlaylist){{P.loadPlaylist(S.slice(0,200).map(function(s){{return s.v;}}));P.setLoop(true);}}else play();}}
  function now(){{try{{var v=P.getVideoData().video_id;if(v in M)show(M[v]);}}catch(e){{}}}}
  function play(){{
    if(P&&P.playVideo){{P.playVideo();return;}}
    if(P)return;
    el('stage').hidden=false;el('golab').textContent='Starting\\u2026';ev('play-tap/rock');
    P={{}};window.onYouTubeIframeAPIReady=function(){{ready.then(function(){{
      P=new YT.Player('yt',{{width:'100%',height:'100%',playerVars:{{playsinline:1,rel:0}},events:{{
        onReady:function(e){{if(S.length)e.target.loadPlaylist(S.slice(0,200).map(function(s){{return s.v;}}));else e.target.loadPlaylist({{list:'{esc(_rk_pid)}',listType:'playlist'}});e.target.setLoop(true);}},
        onStateChange:function(e){{if(e.data===1){{bad=0;now();el('golab').textContent='Playing. Tap to stop';el('st').textContent='Stop';}}else if(e.data===2){{el('golab').textContent='Listen free';el('st').textContent='Play';}}}},
        onError:function(){{if(++bad<8)P.nextVideo();else el('say').textContent='YouTube is not answering here. Use the playlist link below.';}}}}}});}});}};
    var s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.onerror=function(){{el('say').textContent='The player is blocked here. Use the playlist link below.';el('golab').textContent='Listen free';P=null;}};document.head.appendChild(s);
  }}
  function toggle(){{if(P&&P.getPlayerState&&P.getPlayerState()===1)P.pauseVideo();else play();}}
  document.addEventListener('click',function(e){{[].forEach.call(document.querySelectorAll('.dd[open]'),function(d){{if(!d.contains(e.target)||e.target.closest('.pan a'))d.open=false;}});}});document.addEventListener('keydown',function(e){{if(e.key==='Escape')[].forEach.call(document.querySelectorAll('.dd[open]'),function(d){{d.open=false;d.querySelector('summary').focus();}});}});
  el('go').onclick=toggle;el('st').onclick=toggle;el('nx').onclick=function(){{if(P&&P.nextVideo)P.nextVideo();}};el('pv').onclick=function(){{if(P&&P.previousVideo)P.previousVideo();}};
}})();
</script>
<script data-goatcounter="https://heavymusix.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""
# The rotating lines in the now-playing scroll on computers (Heavy, Dec 28, 2026: "Add more to computer scroll so people can
# read others ... like a rotation ... promoting us as well both Rock and Metal"). radio.js and rock.html read show/scroll.json.
# Each line: k = small label, t = text, u = link, d = the last day it is true (shows only).
def _sc_news(lst):
    return [{"k": "News", "t": cut(n["title"], 95), "u": "/news/" + slug_of(n) + ".html"} for n in lst]


def _sc_shows(rows, url, names):
    out, seen = [], set()
    for r in rows:
        who = names(r)
        if who in seen or not who:
            continue
        seen.add(who)
        d = datetime.date.fromisoformat(r["d"])
        out.append({"k": "Upcoming show", "t": f'{who} · {r["name"]} · {d.strftime("%a, %b %-d")}', "u": url, "d": r["d"]})
        if len(out) == 8:
            break
    return out


def _sc_mix(a, b, c):   # news, promo, show, news, promo, show ...
    out = []
    for i in range(max(len(a), len(b), len(c))):
        out += [x[i % len(x)] for x in (a, b, c) if x and (i < len(x) or x is b)]
    return out


_sc_fresh = [n for n in news if not re.match(r"On this day|New Metal Friday|New metal releases|Big week", n["title"], re.I)
             and (TODAY - datetime.date.fromisoformat(n["date"])).days <= 10][:8]
_sc_metal_promo = [
    {"k": "HeavyMusix Rock", "t": "Love hard rock too? Our rock side plays free, 24/7", "u": "/rock.html"},
    {"k": "For bands", "t": "Got a band? Get heard free. Never exclusive", "u": "/submit.html"},
    {"k": "Your city", "t": "Find the next metal shows near you", "u": "/metal-shows.html"},
    {"k": "Free email", "t": "The big metal news and shows, every Tuesday", "u": "/newsletter.html"},
    {"k": "Band tips", "t": "3 free business tips for bands, new every day", "u": "/series.html"},
    {"k": "Find a band", "t": "Every band on HeavyMusix Radio, from legends to underground", "u": "/bands.html"}]
_sc_rock_promo = [
    {"k": "HeavyMusix Metal", "t": "Want it heavier? Metal radio, news and shows, free, 24/7", "u": "/"},
    {"k": "YouTube", "t": "Follow HeavyMusix Rock on YouTube", "u": "https://www.youtube.com/@HeavyMusixRock"},
    {"k": "For bands", "t": "Got a rock band? Free for bands, never exclusive", "u": "/submit.html"}]
with open("show/scroll.json", "w", encoding="utf-8") as f:
    json.dump({"metal": _sc_mix(_sc_news(_sc_fresh), _sc_metal_promo,
                                _sc_shows(sorted(W_ROWS, key=lambda r: r["d"]), "/metal-shows.html", lambda r: cut(r["bands"].split(",")[0].strip(), 40))),
               "rock": _sc_mix(_sc_news(_rk_news), _sc_rock_promo,
                               _sc_shows([r for r, m in _rk_rows], "/rock.html#shows",
                                         lambda r: next((_rk_bands[_nh(x.strip())] for x in r["bands"].split(",") if _nh(x.strip()) in _rk_bands), "")))},
              f, indent=0, ensure_ascii=False)

if _rk_pid:   # only once the playlist is real
    with open("rock.html", "w", encoding="utf-8") as f:
        f.write(_rk_html)
    print(f"HeavyMusix Rock page: {len(_rk_rows)} shows, {len(_rk_news)} stories.")
