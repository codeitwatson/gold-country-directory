"""Build goldcountrylocal.com: the hub page that introduces the three county guides, plus its privacy page.

Writes index.html, privacy/index.html, 404.html and robots.txt at the repo root (served by GitHub Pages).
Numbers and town lists are baked in from data/<county>/ so search engines and AI crawlers read real content
without running any script. Rerun after build_data.py (the daily and monthly workflows do).
"""
import json, os, datetime, html
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://goldcountrylocal.com'
E = html.escape

COUNTIES = [
    {'key': 'amador', 'name': 'Amador', 'domain': 'amadorlocal.com', 'dom': '#6b1734', 'acc': '#d4a23c', 'night': '#1b0c11',
     'photo': 'suttercreek-main', 'photo2': 'shenandoah', 'pos': '50% 60%', 'seat': 'Jackson', 'est': '1854',
     'tag': 'Wine country with a Gold Rush soul',
     'lede': 'A string of 1850s main streets along Highway 49, with Shenandoah Valley vineyards on one side and Highway 88 climbing to the High Sierra on the other.',
     'known': ['Shenandoah Valley wineries and old-vine Zinfandel', 'Gold Rush main streets in Sutter Creek, Amador City and Jackson', 'Black Chasm Cavern and Indian Grinding Rock', 'Highway 88 to Kirkwood and Carson Pass'],
     'where': 'about an hour southeast of Sacramento'},
    {'key': 'calaveras', 'name': 'Calaveras', 'domain': 'calaveraslocal.com', 'dom': '#2f5a3c', 'acc': '#c98a4b', 'night': '#0e1913',
     'photo': 'big-trees-3', 'photo2': 'ebbetts-pass-3', 'pos': '50% 45%', 'seat': 'San Andreas', 'est': '1850',
     'tag': 'Giant sequoias, deep caverns and Main Street wine towns',
     'lede': 'From the oak foothills of Valley Springs and Copperopolis up through Angels Camp and Murphys to the giant sequoias of Arnold and the high country of Ebbetts Pass.',
     'known': ['Giant sequoias at Calaveras Big Trees State Park', 'Mark Twain\'s Jumping Frog and the Angels Camp jubilee', 'The tasting rooms of Murphys', 'Moaning Cavern, California Cavern and New Melones Lake'],
     'where': 'east of Stockton'},
    {'key': 'tuolumne', 'name': 'Tuolumne', 'domain': 'tuolumnelocal.com', 'dom': '#24506e', 'acc': '#d97b54', 'night': '#0c1620',
     'photo': 'columbia-stage-2', 'photo2': 'hetch-hetchy-2', 'pos': '50% 50%', 'seat': 'Sonora', 'est': '1850',
     'tag': 'Gold Rush streets and the road to Yosemite',
     'lede': 'From the Gold Rush streets of Sonora, Columbia and Jamestown up Highway 108 to Pinecrest and Sonora Pass, and out Highway 120 through Groveland to Yosemite.',
     'known': ['Columbia State Historic Park', 'Railtown 1897 in Jamestown', 'The Highway 120 gateway to Yosemite', 'Pinecrest Lake, Dodge Ridge and the Stanislaus National Forest'],
     'where': 'east of Modesto, reaching to Yosemite'},
]
HWY49 = [('amador', 'Plymouth'), ('amador', 'Drytown'), ('amador', 'Amador City'), ('amador', 'Sutter Creek'), ('amador', 'Jackson'),
         ('calaveras', 'Mokelumne Hill'), ('calaveras', 'San Andreas'), ('calaveras', 'Angels Camp'),
         ('tuolumne', 'Sonora'), ('tuolumne', 'Jamestown')]


def photo(pid, w):
    return f'/photos/{pid}-{w}.webp'


def stats(c):
    d = os.path.join(ROOT, 'data', c['key'])
    biz = json.load(open(os.path.join(d, 'businesses.json')))
    ev = json.load(open(os.path.join(d, 'events.json'))) if os.path.exists(os.path.join(d, 'events.json')) else []
    today = datetime.date.today().isoformat()
    towns = {}
    for r in biz:
        if r['town'] != 'Countywide':
            towns[r['town']] = towns.get(r['town'], 0) + 1
    cats = {}
    for r in biz:
        cats[r['cat']] = cats.get(r['cat'], 0) + 1
    meta = json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}
    return {'n': len(biz), 'towns': sorted(towns.items(), key=lambda x: -x[1]), 'cats': cats,
            'events': len([e for e in ev if (e.get('end') or e.get('date', '')) >= today]), 'updated': meta.get('updated', today)}


def town_url(c, t):
    return f"https://{c['domain']}/town?id={quote(t, safe='')}"


ICON_ARROW = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON_CHEV = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'

CSS = r"""
@font-face{font-family:"Fraunces";font-style:normal;font-weight:100 900;font-display:swap;src:url(/site/fonts/fraunces-latin-full-normal.woff2) format("woff2")}
@font-face{font-family:"Fraunces";font-style:italic;font-weight:100 900;font-display:swap;src:url(/site/fonts/fraunces-latin-full-italic.woff2) format("woff2")}
@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;src:url(/site/fonts/inter-latin-wght-normal.woff2) format("woff2")}
:root{--bg:#f7f3ec;--bg2:#efe8dc;--ink:#17120f;--ink2:#4d4540;--ink3:#6f655e;--line:#e2d9cb;--gold:#d4a23c;--gold2:#f0cf86;--night:#120d0a;--night2:#1d1612;
 --serif:"Fraunces",Georgia,serif;--sans:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;--ease:cubic-bezier(.2,.7,.2,1);--wrap:min(1320px,100% - clamp(40px,7vw,120px))}
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.6 var(--sans);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img{display:block;max-width:100%}
a{color:inherit}
h1,h2,h3{font-family:var(--serif);font-weight:500;letter-spacing:-.025em;line-height:1;margin:0;text-wrap:balance;font-optical-sizing:auto}
p{margin:0}
em{font-style:italic}
:focus-visible{outline:2.5px solid var(--gold);outline-offset:3px;border-radius:6px}
.wrap{width:var(--wrap);margin-inline:auto}
.skip{position:fixed;left:16px;top:-80px;z-index:100;background:var(--ink);color:#fff;padding:12px 20px;border-radius:99px;font-weight:600;text-decoration:none;transition:top .2s}
.skip:focus{top:16px}
.sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.kick{display:inline-flex;align-items:center;gap:14px;font:600 12px/1 var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--k,var(--ink3))}
.kick::before{content:"";width:34px;height:1px;background:currentColor}
.grain::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.07;mix-blend-mode:overlay;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
/* header */
.hdr{position:fixed;inset:0 0 auto;z-index:50;color:#fff;transition:background .4s,color .4s,box-shadow .4s}
.hdr .wrap{display:flex;align-items:center;justify-content:space-between;height:78px;gap:24px}
.hdr.sc{background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:saturate(1.4) blur(16px);-webkit-backdrop-filter:saturate(1.4) blur(16px);color:var(--ink);box-shadow:0 1px 0 var(--line)}
.wm{display:inline-flex;align-items:baseline;gap:9px;text-decoration:none;white-space:nowrap}
.wm em{font:italic 400 27px/1 var(--serif);letter-spacing:-.02em}
.wm i{width:7px;height:7px;border-radius:50%;background:var(--gold);display:inline-block;transform:translateY(-3px);margin-left:2px}
.wm b{font:600 11px/1 var(--sans);letter-spacing:.28em;text-transform:uppercase;padding-left:10px;border-left:1px solid currentColor}
.nav{display:flex;gap:6px}
.nav a{text-decoration:none;font:500 13px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;padding:12px 14px;border-radius:99px;transition:background .2s}
.nav a:hover{background:color-mix(in srgb,currentColor 12%,transparent)}
@media (max-width:720px){.nav a:not(.cta-n){display:none}}
/* hero */
.hero{position:relative;min-height:max(680px,100svh);display:flex;flex-direction:column;justify-content:flex-end;color:#fff;overflow:hidden;background:var(--night);isolation:isolate}
.hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%;z-index:-2;animation:kb 22s var(--ease) both}
@keyframes kb{from{transform:scale(1.14)}to{transform:scale(1.02)}}
.hero::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(18,13,10,.55) 0%,rgba(18,13,10,.12) 30%,rgba(18,13,10,.35) 58%,rgba(18,13,10,.94) 100%)}
.hero .wrap{padding:calc(78px + 40px) 0 clamp(40px,6vw,80px)}
.hero .kick{--k:var(--gold2)}
.hero h1{font-size:clamp(58px,min(11vw,17vh),188px);line-height:.88;margin:26px 0 0;letter-spacing:-.04em}
.hero h1 .pre{display:block;font:400 clamp(20px,2vw,28px)/1.2 var(--serif);letter-spacing:-.01em;margin-bottom:14px;font-style:italic;color:rgba(255,255,255,.86)}
.hero h1 em{color:var(--gold2)}
.hero .lede{max-width:56ch;margin-top:28px;font-size:clamp(17px,1.4vw,20px);color:rgba(255,255,255,.86)}
.picks{display:flex;flex-wrap:wrap;gap:12px;margin-top:36px}
.pick{--c:var(--gold);display:inline-flex;align-items:center;gap:12px;text-decoration:none;padding:10px 20px 10px 12px;border-radius:99px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);font:500 16px var(--sans);transition:background .25s,transform .25s var(--ease)}
.pick:hover{background:rgba(255,255,255,.2);transform:translateY(-2px)}
.pick .dot{width:30px;height:30px;border-radius:50%;background:var(--c);display:grid;place-items:center;font:italic 500 16px/1 var(--serif);color:#fff}
.hstats{display:flex;gap:clamp(28px,5vw,80px);margin-top:clamp(40px,6vw,72px);padding-top:26px;border-top:1px solid rgba(255,255,255,.18)}
.hstats div{display:flex;flex-direction:column}
.hstats b{font:400 clamp(34px,3.6vw,54px)/1 var(--serif);letter-spacing:-.02em}
.hstats span{font:600 11.5px var(--sans);letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.72);margin-top:8px}
/* sections */
.sec{padding:clamp(80px,10vw,160px) 0;position:relative}
.sh{display:flex;justify-content:space-between;align-items:end;gap:40px;margin-bottom:clamp(40px,5vw,70px)}
.sh h2{font-size:clamp(44px,6vw,96px);margin-top:20px}
.sh h2 em{color:#8a5a1c}
.sh p{max-width:44ch;color:var(--ink2)}
@media (max-width:860px){.sh{flex-direction:column;align-items:flex-start;gap:20px}}
/* county cards */
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(14px,1.6vw,22px)}
.card{--c:#000;position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:clamp(520px,62vh,700px);border-radius:28px;overflow:hidden;color:#fff;text-decoration:none;isolation:isolate;background:var(--n)}
.card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;transition:transform 1.2s var(--ease)}
.card::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(0,0,0,.18) 0%,rgba(0,0,0,0) 22%,color-mix(in srgb,var(--n) 72%,transparent) 50%,var(--n) 86%);transition:opacity .6s}
.card:hover img,.card:focus-visible img{transform:scale(1.07)}
.card .no{position:absolute;top:24px;left:26px;font:italic 400 20px var(--serif);color:rgba(255,255,255,.85)}
.card .est{position:absolute;top:22px;right:22px;font:600 10.5px var(--sans);letter-spacing:.22em;text-transform:uppercase;padding:9px 13px;border:1px solid rgba(255,255,255,.4);border-radius:99px;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
.card .bd{padding:clamp(24px,2.4vw,34px)}
.card h3{font-size:clamp(46px,4.4vw,74px);letter-spacing:-.035em}
.card h3 small{display:block;font:600 11px var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--a);margin-bottom:12px}
.card p{margin-top:14px;color:rgba(255,255,255,.86);font-size:16px;max-width:34ch}
.card .ms{display:flex;gap:22px;margin-top:22px;font-size:13px;color:rgba(255,255,255,.75)}
.card .ms b{display:block;font:400 26px/1 var(--serif);color:#fff;margin-bottom:4px}
.card .go{display:flex;align-items:center;justify-content:space-between;margin-top:26px;padding-top:18px;border-top:1px solid rgba(255,255,255,.2);font:500 15px var(--sans)}
.card .go span{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--a);color:var(--n);transition:transform .4s var(--ease)}
.card:hover .go span{transform:translateX(4px) rotate(-45deg)}
@media (max-width:980px){.cards{grid-template-columns:1fr}.card{min-height:480px}}
/* highway 49 */
.hwy{background:var(--night);color:#f6efe6;overflow:hidden}
.hwy .sh h2 em{color:var(--gold2)}
.hwy .sh p{color:rgba(246,239,230,.75)}
.hwy .kick{--k:var(--gold2)}
.road{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(10,1fr);position:relative}
.road::before{content:"";position:absolute;left:0;right:0;top:27px;height:8px;border-radius:8px;background:linear-gradient(90deg,#6b1734 0 46%,#2f5a3c 46% 76%,#24506e 76% 100%)}
.road li{position:relative;padding-top:64px}
.road a{text-decoration:none;display:block;padding-right:10px}
.road a::before{content:"";position:absolute;top:17px;left:0;width:28px;height:28px;border-radius:50%;background:var(--night);border:4px solid #f6efe6;transition:background .25s,transform .25s var(--ease)}
.road a:hover::before,.road a:focus-visible::before{background:var(--gold);transform:scale(1.15)}
.road b{display:block;font:400 clamp(18px,1.5vw,23px)/1.15 var(--serif);letter-spacing:-.01em}
.road span{display:block;margin-top:6px;font:600 10.5px var(--sans);letter-spacing:.18em;text-transform:uppercase;color:rgba(246,239,230,.62)}
.segs{display:grid;grid-template-columns:5fr 3fr 2fr;margin-bottom:22px}
.segs span{font:600 11.5px var(--sans);letter-spacing:.22em;text-transform:uppercase;color:var(--a);display:flex;align-items:center;gap:12px}
.segs span::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,color-mix(in srgb,var(--a) 50%,transparent),transparent);margin-right:24px}
@media (max-width:860px){.road{grid-template-columns:1fr;gap:0}.road::before{left:11px;right:auto;top:0;bottom:0;width:8px;height:auto;background:linear-gradient(180deg,#6b1734 0 50%,#2f5a3c 50% 80%,#24506e 80% 100%)}
 .road li{padding:14px 0 14px 54px}.road a::before{top:14px;left:1px}.segs{display:none}}
.hwynote{margin-top:48px;max-width:70ch;color:rgba(246,239,230,.72);font-size:15.5px}
/* county features */
.feat{display:grid;grid-template-columns:1.05fr 1fr;gap:clamp(40px,6vw,110px);align-items:center}
.feat+.feat{margin-top:clamp(90px,11vw,170px)}
.feat.flip .ph{order:2}
.feat .ph{position:relative;aspect-ratio:5/4.4}
.feat .ph img{position:absolute;object-fit:cover;border-radius:24px;box-shadow:0 30px 60px -30px rgba(23,18,15,.45)}
.feat .ph .a{inset:0 18% 14% 0;width:82%;height:86%}
.feat .ph .b{right:0;bottom:0;width:46%;height:52%;border:8px solid var(--bg)}
.feat .ph .seal{position:absolute;left:-14px;bottom:4%;width:128px;height:128px;border-radius:50%;background:var(--c);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;text-align:center;font:italic 400 22px/1 var(--serif);box-shadow:0 14px 30px -12px rgba(0,0,0,.5)}
.feat .ph .seal small{display:block;font:600 9.5px/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;font-style:normal;opacity:.85}
.feat .kick{--k:var(--c)}
.feat h2{font-size:clamp(46px,5.4vw,86px);margin-top:20px}
.feat h2 em{color:var(--c)}
.feat .lead{margin-top:24px;font-size:18.5px;color:var(--ink2);max-width:52ch}
.feat h3{font:600 12px var(--sans);letter-spacing:.22em;text-transform:uppercase;color:var(--ink3);margin:34px 0 14px}
.known{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.known li{display:flex;gap:14px;align-items:baseline;font-size:16.5px}
.known li::before{content:"";flex:none;width:7px;height:7px;border-radius:50%;background:var(--c);transform:translateY(-2px)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips a{text-decoration:none;font-size:14.5px;padding:8px 14px;border-radius:99px;border:1px solid var(--line);background:#fff;transition:border-color .2s,background .2s,color .2s}
.chips a small{color:var(--ink3);margin-left:4px}
.chips a:hover{border-color:var(--c);background:var(--c);color:#fff}
.chips a:hover small{color:rgba(255,255,255,.8)}
.btn{display:inline-flex;align-items:center;gap:10px;margin-top:36px;text-decoration:none;font:600 15.5px var(--sans);padding:16px 26px;border-radius:99px;background:var(--c,var(--ink));color:#fff;transition:transform .25s var(--ease),box-shadow .25s}
.btn:hover{transform:translateY(-2px);box-shadow:0 14px 30px -14px var(--c)}
@media (max-width:900px){.feat{grid-template-columns:1fr}.feat.flip .ph{order:0}.feat .ph .seal{left:8px}}
/* faq */
.faqw{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(36px,6vw,100px);align-items:start}
.faqw h2{font-size:clamp(42px,5vw,76px);margin-top:20px}
.faqw h2 em{color:#8a5a1c}
.faqw .side p{margin-top:20px;color:var(--ink2)}
details{border-top:1px solid var(--line)}
details:last-child{border-bottom:1px solid var(--line)}
summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;gap:20px;align-items:center;padding:22px 2px;font:400 clamp(20px,1.8vw,25px)/1.25 var(--serif)}
summary::-webkit-details-marker{display:none}
summary svg{flex:none;transition:transform .3s var(--ease);color:#8a5a1c}
details[open] summary svg{transform:rotate(180deg)}
details p{padding:0 2px 24px;max-width:64ch;color:var(--ink2);font-size:16.5px}
details p a{color:#7a4a14;text-underline-offset:3px}
@media (max-width:860px){.faqw{grid-template-columns:1fr}}
/* cta */
.cta{position:relative;overflow:hidden;color:#fff;background:var(--night);isolation:isolate;text-align:center}
.cta>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;opacity:.55}
.cta::before{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(ellipse at center,rgba(18,13,10,.35),rgba(18,13,10,.9))}
.cta .kick{--k:var(--gold2);justify-content:center}
.cta h2{font-size:clamp(44px,6vw,98px);margin:22px auto 0;max-width:14ch}
.cta h2 em{color:var(--gold2)}
.cta p{margin:24px auto 0;max-width:52ch;color:rgba(255,255,255,.85);font-size:18px}
.cta .row{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin-top:36px}
.cta .row a{--c:var(--gold);margin:0}
.cta .row a:nth-child(2){--c:#c98a4b}.cta .row a:nth-child(3){--c:#d97b54}
.cta .row a{color:#1b1206}
/* footer */
.foot{background:var(--night2);color:rgba(246,239,230,.78);padding:80px 0 40px;font-size:15px}
.foot .g{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:40px}
.foot .wm{color:#fff}
.foot h2{font:600 11px var(--sans);letter-spacing:.22em;text-transform:uppercase;color:var(--gold2);margin-bottom:16px}
.foot ul{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.foot a{text-decoration:none}
.foot a:hover{color:#fff;text-decoration:underline}
.foot .base{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-top:64px;padding-top:24px;border-top:1px solid rgba(255,255,255,.12);font-size:13px;color:rgba(246,239,230,.62)}
@media (max-width:860px){.foot .g{grid-template-columns:1fr 1fr}}
/* reveal */
.js [data-rv]{opacity:0;transform:translateY(28px);transition:opacity .9s var(--ease),transform .9s var(--ease);transition-delay:var(--d,0ms)}
.js [data-rv].in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}.js [data-rv]{opacity:1;transform:none}}
/* privacy page */
.doc{padding:calc(78px + clamp(50px,7vw,100px)) 0 clamp(80px,9vw,140px)}
.doc .wrap{max-width:780px}
.doc h1{font-size:clamp(48px,6vw,84px)}
.doc h1 em{color:#8a5a1c}
.doc .upd{margin-top:18px;color:var(--ink3);font-size:14.5px}
.doc h2{font-size:clamp(26px,2.4vw,34px);margin:52px 0 14px}
.doc p,.doc li{color:var(--ink2);font-size:17px}
.doc p+p{margin-top:14px}
.doc ul{padding-left:22px;display:grid;gap:8px;margin:14px 0}
.doc a{color:#7a4a14}
.page .hdr{color:var(--ink)}
"""

JS = r"""
document.documentElement.classList.add('js');
(function(){var h=document.querySelector('.hdr');function f(){h.classList.toggle('sc',scrollY>40||document.body.classList.contains('page'))}addEventListener('scroll',f,{passive:true});f();
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){document.querySelectorAll('[data-rv]').forEach(function(e){e.classList.add('in')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px',threshold:.08});
document.querySelectorAll('[data-rv]').forEach(function(e){io.observe(e)})})();
"""


def head(title, desc, path, img, ld, extra=''):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#120d0a">
<meta name="geo.region" content="US-CA">
<meta name="geo.placename" content="Gold Country, California">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Gold Country Local">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/site/og/gold-country.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Gold Country Local: the local guides to Amador, Calaveras and Tuolumne counties">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{SITE}/site/og/gold-country.jpg">
<link rel="icon" href="/site/favicons/gold.svg" type="image/svg+xml">
<link rel="icon" href="/site/favicons/gold-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/site/favicons/gold-180.png">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="preload" href="/site/fonts/fraunces-latin-full-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/site/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{extra}<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
"""


def header():
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap"><a class="wm" href="/" aria-label="Gold Country Local home"><em>Gold Country</em><i></i><b>Local</b></a>
<nav class="nav" aria-label="County guides">{''.join(f'<a href="https://{c["domain"]}/">{c["name"]}</a>' for c in COUNTIES)}<a href="/#faq">About</a></nav></div></header>
"""


def footer(st):
    today = datetime.date.today()
    return f"""<footer class="foot"><div class="wrap"><div class="g">
<div><a class="wm" href="/"><em>Gold Country</em><i></i><b>Local</b></a><p style="margin-top:20px;max-width:38ch">Free, independent guides to the local businesses and events of Amador, Calaveras and Tuolumne counties in California's Gold Country.</p></div>
<div><h2>County guides</h2><ul>{''.join(f'<li><a href="https://{c["domain"]}/">{c["name"]} Local</a></li>' for c in COUNTIES)}</ul></div>
<div><h2>Events</h2><ul>{''.join(f'<li><a href="https://{c["domain"]}/events">{c["name"]} County events</a></li>' for c in COUNTIES)}</ul></div>
<div><h2>More</h2><ul>{''.join(f'<li><a href="https://{c["domain"]}/about#add">Add {"an" if c["name"][0] in "AEIOU" else "a"} {c["name"]} business</a></li>' for c in COUNTIES)}<li><a href="/privacy/">Privacy</a></li></ul></div>
</div><div class="base"><span>&copy; {today.year} Gold Country Local &middot; {sum(s['n'] for s in st.values()):,} listings &middot; Updated {today.strftime('%B %-d, %Y')}</span><span>Built by <a href="https://www.coremapbuilds.com/">CoreMap Builds</a> &middot; Photos from Wikimedia Commons</span></div></div></footer>
<script>{JS}</script>
</body></html>
"""


def faqs(st):
    total = sum(s['n'] for s in st.values())
    towns = sum(len(s['towns']) for s in st.values())
    links = ', '.join(f'<a href="https://{c["domain"]}/">{c["name"]} Local</a>' for c in COUNTIES)
    return [
        ("What is California's Gold Country?", "Gold Country is the stretch of the Sierra Nevada foothills where the 1848 discovery of gold set off the California Gold Rush. State Route 49, named for the forty-niners, links its old mining towns from north to south. Amador, Calaveras and Tuolumne counties sit at its heart."),
        ("Which counties does Gold Country Local cover?", f"Three, each with its own guide: {links}. Together they list {total:,} local businesses in {towns} towns."),
        ("How far is Gold Country from Sacramento, Stockton and the Bay Area?", "Amador County is about an hour southeast of Sacramento. Calaveras County is east of Stockton, and Tuolumne County is east of Modesto on the way to Yosemite. All three are an easy drive from the Bay Area by Highways 4, 88, 108 and 120."),
        ("What is there to do in Gold Country?", "Wine tasting in the Shenandoah Valley and Murphys, walking Gold Rush main streets like Sutter Creek, Columbia and Jamestown, giant sequoias at Calaveras Big Trees, caverns, lakes, and the high country of Carson, Ebbetts and Sonora passes. Each county guide has a daily events calendar."),
        ("Is it free to list a business?", "Yes. Listings are always free. Use the add-a-listing form on any county guide's About page to add a business or update hours, photos and contact details."),
        ("Where does the information come from, and how often is it updated?", "Listings come from public sources such as business websites, California ABC and CSLB license records, Google and OpenStreetMap, checked against each other. Events refresh every morning and the full directories refresh monthly."),
        ("Who runs Gold Country Local?", 'Gold Country Local is an independent project built and run by <a href="https://www.coremapbuilds.com/">CoreMap Builds</a> in Jackson, California. It is not affiliated with any county government or visitor bureau.'),
    ]


def build_index(st):
    total = sum(s['n'] for s in st.values())
    towns = sum(len(s['towns']) for s in st.values())
    events = sum(s['events'] for s in st.values())
    title = 'Gold Country Local | Local guides to Amador, Calaveras & Tuolumne counties'
    desc = f"Free local guides to California's Gold Country: {total:,} businesses and upcoming events across Amador, Calaveras and Tuolumne counties along Highway 49."
    fq = faqs(st)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'Gold Country Local', 'url': SITE + '/', 'logo': SITE + '/site/favicons/gold-512.png',
         'parentOrganization': {'@type': 'Organization', 'name': 'CoreMap Builds, Inc.', 'url': 'https://www.coremapbuilds.com/'}},
        {'@type': 'WebSite', '@id': SITE + '/#website', 'name': 'Gold Country Local', 'url': SITE + '/', 'inLanguage': 'en-US', 'publisher': {'@id': SITE + '/#org'}},
        {'@type': 'WebPage', '@id': SITE + '/#webpage', 'url': SITE + '/', 'name': title, 'description': desc, 'isPartOf': {'@id': SITE + '/#website'},
         'about': {'@type': 'Place', 'name': "Gold Country, California", 'sameAs': 'https://en.wikipedia.org/wiki/Gold_Country'},
         'primaryImageOfPage': {'@type': 'ImageObject', 'url': SITE + photo('sonora-pass-sunset', 2000)}, 'dateModified': datetime.date.today().isoformat()},
        {'@type': 'ItemList', '@id': SITE + '/#guides', 'name': 'Gold Country county guides', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'WebSite', 'name': f"{c['name']} Local", 'url': f"https://{c['domain']}/",
             'description': f"Local businesses and events in {c['name']} County, California", 'about': {'@type': 'AdministrativeArea', 'name': f"{c['name']} County", 'sameAs': f"https://en.wikipedia.org/wiki/{c['name']}_County,_California"}}}
            for i, c in enumerate(COUNTIES)]},
        {'@type': 'FAQPage', '@id': SITE + '/#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(__import__('re').sub(r'<[^>]+>', '', a))}} for q, a in fq]}]}
    hero_img = photo('sonora-pass-sunset', 2000)
    out = [head(title, desc, '/', hero_img, ld, f'<link rel="preload" as="image" href="{hero_img}" fetchpriority="high">\n'), '<body>\n', header()]
    out.append(f"""<main id="main">
<section class="hero grain" aria-labelledby="h1">
<img src="{hero_img}" srcset="{photo('sonora-pass-sunset', 900)} 900w, {hero_img} 2000w" sizes="100vw" alt="Highway 108 climbing toward Sonora Pass at sunset" fetchpriority="high">
<div class="wrap">
<span class="kick">California &middot; Highway 49</span>
<h1 id="h1"><span class="pre">The local guides to</span>Gold <em>Country</em></h1>
<p class="lede">Every winery, kitchen, inn, shop and trade we can find across Amador, Calaveras and Tuolumne counties, plus what is happening this week. Three free guides, one road through the Gold Rush.</p>
<div class="picks">{''.join(f'<a class="pick" href="https://{c["domain"]}/" style="--c:{c["dom"]}"><span class="dot" aria-hidden="true">{c["name"][0]}</span>{c["name"]} County</a>' for c in COUNTIES)}</div>
<div class="hstats"><div><b>{total:,}</b><span>Local listings</span></div><div><b>{towns}</b><span>Towns</span></div><div><b>{events}</b><span>Upcoming events</span></div></div>
</div></section>

<section class="sec" aria-labelledby="pick-h"><div class="wrap">
<div class="sh" data-rv><div><span class="kick">Three counties</span><h2 id="pick-h">Choose your <em>county</em></h2></div><p>Each guide covers one county in depth: search every listing, wander town by town, and see this month's events.</p></div>
<div class="cards">""")
    for i, c in enumerate(COUNTIES):
        s = st[c['key']]
        out.append(f"""<a class="card" href="https://{c['domain']}/" style="--n:{c['night']};--a:{c['acc']};--d:{i * 90}ms" data-rv>
<img src="{photo(c['photo'], 900)}" srcset="{photo(c['photo'], 900)} 900w, {photo(c['photo'], 2000)} 2000w" sizes="(max-width:980px) 100vw, 33vw" alt="" loading="lazy" decoding="async" style="object-position:{c['pos']}">
<span class="no" aria-hidden="true">0{i + 1}</span><span class="est">Est. {c['est']}</span>
<div class="bd"><h3><small>{c['domain']}</small>{c['name']}</h3><p>{E(c['tag'])}.</p>
<div class="ms"><div><b>{s['n']:,}</b>listings</div><div><b>{len(s['towns'])}</b>towns</div><div><b>{s['events']}</b>events</div></div>
<div class="go">Explore {c['name']} Local<span>{ICON_ARROW}</span></div></div></a>""")
    out.append("""</div></div></section>

<section class="sec hwy grain" aria-labelledby="hwy-h"><div class="wrap">
<div class="sh" data-rv><div><span class="kick">North to south</span><h2 id="hwy-h">Ride <em>Highway 49</em></h2></div><p>The Golden Chain Highway strings the three counties together. Tap a town to see everything that is there.</p></div>
<div data-rv><div class="segs" aria-hidden="true">""" + ''.join(f'<span style="--a:{c["acc"]}">{c["name"]} County</span>' for c in COUNTIES) + """</div><ol class="road">""")
    prev = None
    for k, t in HWY49:
        c = next(x for x in COUNTIES if x['key'] == k)
        n = dict(st[k]['towns']).get(t, 0)
        out.append(f'<li class="{"cs" if k != prev else ""}" style="--a:{c["acc"]}"><a href="{town_url(c, t)}"><b>{E(t)}</b><span>{n} listings<i class="sr"> in {c["name"]} County</i></span></a></li>')
        prev = k
    out.append("""</ol></div>
<p class="hwynote" data-rv>Side roads climb into the high country: Highway 88 from Jackson to Kirkwood and Carson Pass, Highway 4 from Angels Camp through Murphys and Arnold to Ebbetts Pass, and Highways 108 and 120 from Sonora toward Sonora Pass and Yosemite.</p>
</div></section>

<section class="sec" aria-label="The counties"><div class="wrap">""")
    for i, c in enumerate(COUNTIES):
        s = st[c['key']]
        out.append(f"""<article class="feat{' flip' if i % 2 else ''}" style="--c:{c['dom']}" aria-labelledby="c-{c['key']}">
<div class="ph" data-rv><img class="a" src="{photo(c['photo2'], 900)}" alt="" loading="lazy" decoding="async"><img class="b" src="{photo(c['photo'], 900)}" alt="" loading="lazy" decoding="async"><div class="seal" aria-hidden="true">{c['name']}<small>Est. {c['est']}</small></div></div>
<div data-rv style="--d:120ms"><span class="kick">{c['name']} County &middot; seat: {c['seat']}</span>
<h2 id="c-{c['key']}">{E(c['tag'].split(' and ')[0] if ' and ' in c['tag'] else c['tag'])}<em>{' and ' + E(c['tag'].split(' and ', 1)[1]) if ' and ' in c['tag'] else ''}</em></h2>
<p class="lead">{E(c['lede'])} {c['name']} County is {c['where']}.</p>
<h3>Known for</h3><ul class="known">{''.join(f'<li>{E(k)}</li>' for k in c['known'])}</ul>
<h3>Towns</h3><div class="chips">{''.join(f'<a href="{town_url(c, t)}">{E(t)}<small>{n}</small></a>' for t, n in s['towns'][:10])}</div>
<a class="btn" href="https://{c['domain']}/">Visit {c['domain']} {ICON_ARROW}</a></div></article>""")
    out.append(f"""</div></section>

<section class="sec" id="faq" aria-labelledby="faq-h" style="background:var(--bg2)"><div class="wrap faqw">
<div class="side" data-rv><span class="kick">Good to know</span><h2 id="faq-h">Gold Country, <em>answered</em></h2><p>Quick answers about the region and these guides.</p></div>
<div data-rv style="--d:120ms">{''.join(f'<details{" open" if j == 0 else ""}><summary>{E(q)}{ICON_CHEV}</summary><p>{a}</p></details>' for j, (q, a) in enumerate(fq))}</div>
</div></section>

<section class="sec cta grain" aria-labelledby="cta-h"><img src="{photo('shenandoah', 2000)}" alt="" loading="lazy" decoding="async">
<div class="wrap" data-rv><span class="kick">For local businesses</span><h2 id="cta-h">Own a business in <em>Gold Country</em>?</h2>
<p>Listings are always free. Add yours, fix your hours, or send a logo and photos, and locals and visitors will find you.</p>
<div class="row">{''.join(f'<a class="btn" href="https://{c["domain"]}/about#add">Add {"an" if c["name"][0] in "AEIOU" else "a"} {c["name"]} listing</a>' for c in COUNTIES)}</div></div></section>
</main>
""")
    out.append(footer(st))
    return ''.join(out)


def build_privacy(st):
    title = 'Privacy | Gold Country Local'
    desc = 'How Gold Country Local, Amador Local, Calaveras Local and Tuolumne Local handle the information you share, cookies and browser storage.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': SITE + '/privacy/', 'isPartOf': {'@id': SITE + '/#website'}}
    eff = 'December 9, 2026'
    body = f"""<body class="page">
{header()}<main id="main" class="doc"><div class="wrap">
<span class="kick">Gold Country Local</span>
<h1 style="margin-top:20px">Privacy, <em>plainly</em></h1>
<p class="upd">Effective {eff}. Covers goldcountrylocal.com, amadorlocal.com, calaveraslocal.com and tuolumnelocal.com.</p>

<h2>Who we are</h2>
<p>Gold Country Local and its three county guides are run by CoreMap Builds, Inc., Jackson, California. Questions: <a href="mailto:mindy@goldcountrylocal.com">mindy@goldcountrylocal.com</a>.</p>

<h2>What you share with us</h2>
<p>We only collect personal information when you send it to us through a form: the newsletter sign-up, a listing request, an advertising inquiry or a Local of the Month nomination. That can include your name, email, phone number, business name and the message you write.</p>
<p>We use it to answer you, publish or update a listing you asked about, send the newsletter you signed up for, and follow up on a nomination. Form submissions are stored in our customer database (HighLevel). We do not sell your information, and we do not share it for cross-site advertising.</p>

<h2>Cookies and browser storage</h2>
<ul>
<li><strong>Saved places and view settings.</strong> When you tap the heart on a business or choose grid or list view, that choice is kept in your own browser (local storage). It never leaves your device.</li>
<li><strong>Website platform.</strong> The county guides are hosted on HighLevel, which sets a first-party session cookie and keeps a short record of pages visited in your browser, so that if you send us a form we can see which pages led you to it.</li>
<li><strong>Visit counts.</strong> We may use privacy-friendly, cookieless analytics (such as Cloudflare Web Analytics) that count visits without identifying you.</li>
</ul>
<p>We do not use advertising or cross-site tracking cookies, so there is no cookie banner. You can clear cookies and local storage at any time in your browser settings, and the sites keep working.</p>

<h2>Business listings</h2>
<p>Listings show information businesses publish themselves, gathered from public sources such as business websites, California ABC and CSLB license records, Google and OpenStreetMap. Business owners can ask us to correct or remove a listing at any time.</p>

<h2>Your California privacy rights</h2>
<p>If you live in California you can ask to know what personal information we hold about you, ask us to correct or delete it, and opt out of its sale or sharing (we do neither). Email <a href="mailto:mindy@goldcountrylocal.com">mindy@goldcountrylocal.com</a> and we will respond within 45 days. We will not treat you differently for making a request. Unsubscribe links are in every newsletter.</p>

<h2>Children</h2>
<p>These sites are meant for adults and are not directed to children under 13. We do not knowingly collect information from children.</p>

<h2>Changes</h2>
<p>If we change this notice we will update the date above. Material changes will also be noted on the county guides.</p>
<p style="margin-top:40px"><a href="/">Back to Gold Country Local</a></p>
</div></main>
"""
    return head(title, desc, '/privacy/', photo('sonora-pass-sunset', 2000), ld) + body + footer(st)


def build_404(st):
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Page not found'}
    return (head('Page not found | Gold Country Local', 'That page could not be found.', '/404.html', photo('sonora-pass-sunset', 2000), ld).replace('index, follow, max-image-preview:large', 'noindex')
            + f"""<body class="page">{header()}<main id="main" class="doc"><div class="wrap"><span class="kick">404</span><h1 style="margin-top:20px">Off the <em>map</em></h1>
<p class="upd">That page is not here. Try one of the county guides:</p><ul>{''.join(f'<li><a href="https://{c["domain"]}/">{c["name"]} Local</a></li>' for c in COUNTIES)}</ul></div></main>""" + footer(st))


ROBOTS = f"""User-agent: *
Allow: /
Disallow: /preview/
Disallow: /raw/
Disallow: /data/
Disallow: /ghl/
Disallow: /scripts/
Disallow: /build/
Disallow: /newsletter/
Allow: /photos/
Allow: /site/
Allow: /llms/
Allow: /sitemaps/

Sitemap: {SITE}/sitemap.xml
Sitemap: {SITE}/sitemaps/amador.xml
Sitemap: {SITE}/sitemaps/calaveras.xml
Sitemap: {SITE}/sitemaps/tuolumne.xml
"""


def llms(st):
    total = sum(s['n'] for s in st.values())
    out = [f"# Gold Country Local\n\n> Free, independent guides to local businesses and events in Amador, Calaveras and Tuolumne counties, California Gold Country. {total:,} listings.\n",
           "Gold Country is the region of the Sierra Nevada foothills where the 1848 discovery of gold set off the California Gold Rush. State Route 49 links its towns.\n", "## County guides"]
    for c in COUNTIES:
        s = st[c['key']]
        out.append(f"- [{c['name']} Local](https://{c['domain']}/): {s['n']:,} listings in {len(s['towns'])} towns. {c['tag']}. Seat: {c['seat']}. Full listing text: {SITE}/llms/{c['key']}.txt")
    out.append(f"\n## Optional\n- [Privacy]({SITE}/privacy/)")
    return '\n'.join(out) + '\n'


def main():
    st = {c['key']: stats(c) for c in COUNTIES}
    w = lambda rel, txt: (os.makedirs(os.path.dirname(os.path.join(ROOT, rel)) or ROOT, exist_ok=True), open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(txt))
    w('index.html', build_index(st))
    w('privacy/index.html', build_privacy(st))
    w('404.html', build_404(st))
    w('robots.txt', ROBOTS)
    w('llms.txt', llms(st))
    w('CNAME', 'goldcountrylocal.com\n')
    print('master site built', {k: v['n'] for k, v in st.items()})


if __name__ == '__main__':
    main()
