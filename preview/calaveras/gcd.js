/* Gold Country Directory app. Renders one page into <div id="gcd" data-county data-page data-data data-routes>.
   Works inside GHL custom code blocks (query-string routes) and in static previews (hash routes). */
(() => {
'use strict';
let root = document.getElementById('gcd');
// Site-wide mode: the website's body tracking code loads this script with window.GCD_COUNTY set; every page gets the app.
if (!root && window.GCD_COUNTY) { root = document.createElement('div'); root.id = 'gcd'; document.body.prepend(root); document.documentElement.classList.add('gcd-site'); }
if (!root) return;
const GCD_BASE = (() => { try { const s = document.currentScript && document.currentScript.src; if (s && !/jsdelivr/.test(s)) return new URL('..', s).href; } catch (e) {} return 'https://goldcountrylocal.com/'; })();
{ const c0 = String(window.GCD_COUNTY || (location.hostname.match(/amador|calaveras|tuolumne/) || [''])[0]).toLowerCase(); if (c0) { const F = GCD_BASE + 'site/favicons/' + c0; document.querySelectorAll('link[rel~="icon"],link[rel="apple-touch-icon"]').forEach(l => l.remove()); [['icon', F + '.svg', 'image/svg+xml'], ['icon', F + '-32.png', 'image/png'], ['apple-touch-icon', F + '-180.png', '']].forEach(([r, h, t]) => { const l = document.createElement('link'); l.rel = r; l.href = h; if (t) l.type = t; document.head.appendChild(l); }); } }
if (!document.getElementById('gcd-wrapfix')) { const st = document.createElement('style'); st.id = 'gcd-wrapfix'; st.textContent = '#gcd,#gcd *{overflow-wrap:normal;word-wrap:normal;word-break:normal}#gcd .hdr a,#gcd .hdr button,#gcd .brand{white-space:nowrap}#gcd a[href^="mailto:"],#gcd .bd p{overflow-wrap:anywhere}#gcd .slide.was img{animation:gcdkb 9s linear forwards}'; document.head.appendChild(st); }
// Auto mode (no data-county on #gcd): one identical snippet on every GHL page. County comes from window.GCD_COUNTY
// (set once in the website's head tracking code) or the domain; the page comes from the URL path.
const AUTO = !root.dataset.county;
const HOOKS = {amador: 'https://services.leadconnectorhq.com/hooks/heJIxF1DJAJ6rbl9is7u/webhook-trigger/b360c062-f5d3-4cf2-b039-af04251ad14c',
  calaveras: 'https://services.leadconnectorhq.com/hooks/yUKtEgUPBysWPpR43Hpi/webhook-trigger/2bf87668-65f8-4065-97d1-3e7091ff2c26',
  tuolumne: 'https://services.leadconnectorhq.com/hooks/M5ngdr3CmfiYts8mDnQT/webhook-trigger/4fd82b7a-498e-45a6-871d-8213368f14d1'};
const ROOT_ROUTES = {home:'/',directory:'/directory',business:'/business',towns:'/towns',town:'/town',categories:'/categories',category:'/type',events:'/events',about:'/about',newsletter:'/newsletter',advertise:'/advertise'};
const autoCounty = () => { const g = String(window.GCD_COUNTY || '').toLowerCase(); if (HOOKS[g]) return g; const m = location.hostname.match(/amador|calaveras|tuolumne/); return m ? m[0] : 'amador'; };
const ROUTE_BY_PATH = Object.fromEntries(Object.entries(ROOT_ROUTES).map(([k,v]) => [v.slice(1), k]));
const autoPage = () => { const segs = location.pathname.toLowerCase().split('/').filter(Boolean); const hit = segs.reverse().find(x => ROUTE_BY_PATH[x] && x !== ''); return (hit && ROUTE_BY_PATH[hit]) || 'home'; };
const county0 = root.dataset.county || autoCounty();
const CFG = {
  county: county0,
  page: root.dataset.page || (AUTO ? autoPage() : 'home'),
  data: (root.dataset.data || (AUTO ? `https://raw.githubusercontent.com/codeitwatson/gold-country-directory/main/data/${county0}/` : 'data/')).replace(/\/?$/, '/'),
  chrome: root.dataset.chrome || 'full',
  routes: Object.assign(AUTO ? {...ROOT_ROUTES} : {home:'index.html',directory:'directory.html',business:'business.html',towns:'towns.html',town:'town.html',categories:'categories.html',category:'category.html',events:'events.html',about:'about.html',newsletter:'newsletter.html',advertise:'advertise.html'}, safeJSON(root.dataset.routes) || {}),
  contact: 'mindy@' + (root.dataset.county || 'goldcountry') + 'local.com',
  net: Object.assign({amador: 'https://amadorlocal.com/', calaveras: 'https://calaveraslocal.com/', tuolumne: 'https://tuolumnelocal.com/'}, safeJSON(root.dataset.net) || {}),
  photos: (root.dataset.photos || GCD_BASE + 'photos/').replace(/\/?$/, '/'),
  signup: root.dataset.signup || (AUTO ? HOOKS[county0] : ''),
  inquiry: root.dataset.inquiry || '',
  hashMode: root.dataset.params === 'hash'
};
root.classList.add('gcd');
root.dataset.county = CFG.county;
const COUNTY = {
  amador: {name:'Amador County', short:'Amador', brand:'Amador Local', tag:'Wine country, Gold Rush towns and the High Sierra',
    eyebrow:'Amador County &middot; Heart of the Mother Lode',
    h1:'Wine country with a <em>Gold Rush</em> soul',
    lede:'The independent guide to the tasting rooms, kitchens, inns, shops and trades of Amador County. Search every listing, wander town by town, and see what is happening this month.',
    story:['Amador is a string of 1850s main streets along Highway 49, with the Shenandoah Valley vineyards on one side and Highway 88 climbing to the High Sierra on the other.',
      'This guide gathers every local business we can find into one place, from Plymouth tasting rooms to Jackson diners, Sutter Creek inns and the trades that keep it all running.'],
    seat:'Jackson', near:'about an hour southeast of Sacramento along Highway 49', wiki:'https://en.wikipedia.org/wiki/Amador_County,_California',
    known:'the Shenandoah Valley wineries and their old-vine Zinfandel, the Gold Rush main streets of Sutter Creek, Amador City and Jackson, the Kennedy Tailing Wheels, Black Chasm Cavern, Indian Grinding Rock State Historic Park, and Highway 88 up to Kirkwood and Carson Pass',
    seal:'Est. 1854', road:'Ride <em>Highway 49</em>', roadP:'Highway 49 strings the Gold Rush towns together. Highway 88 climbs from Jackson through Pine Grove and Pioneer to Kirkwood. Tap any stop to see what is there.',
    sugg:['Barbera','Breakfast','Sutter Creek','Antiques','Plumber','Bed and breakfast']},
  calaveras: {name:'Calaveras County', short:'Calaveras', brand:'Calaveras Local', tag:'Big Trees, caverns and Main Street wine towns',
    eyebrow:'Calaveras County &middot; Home of the Jumping Frog',
    h1:'Giant sequoias, deep caverns &amp; <em>Main Street</em> magic',
    lede:'The independent guide to the tasting rooms, cabins, cafes, outfitters and trades of Calaveras County. Search every listing, wander town by town, and see what is happening this month.',
    story:['Calaveras runs from the oak foothills of Valley Springs and Copperopolis up through Angels Camp and Murphys to the giant sequoias of Arnold and the high country of Ebbetts Pass.',
      'This guide gathers every local business we can find into one place, from Murphys tasting rooms to Angels Camp diners, mountain cabins and the trades that keep it all running.'],
    seat:'San Andreas', near:'east of Stockton in the central Sierra Nevada foothills', wiki:'https://en.wikipedia.org/wiki/Calaveras_County,_California',
    known:'the giant sequoias of Calaveras Big Trees State Park, Mark Twain\'s Jumping Frog story and the Jumping Frog Jubilee in Angels Camp, the tasting rooms of Murphys, Moaning Cavern and California Cavern, and New Melones Lake',
    seal:'Est. 1850', road:'Follow <em>Highway 4</em>', roadP:'Highway 49 runs north to south through San Andreas and Angels Camp. Highway 4 climbs east through Murphys and Arnold toward Ebbetts Pass. Tap any stop to see what is there.',
    sugg:['Zinfandel','Cabin','Murphys','Pizza','Caverns','Hiking']},
  tuolumne: {name:'Tuolumne County', short:'Tuolumne', brand:'Tuolumne Local', tag:'Yosemite gateway, Gold Rush towns and the High Sierra',
    eyebrow:'Tuolumne County &middot; Gateway to Yosemite',
    h1:'Gold Rush streets &amp; the road to <em>Yosemite</em>',
    lede:'The independent guide to the inns, cafes, tasting rooms, outfitters and trades of Tuolumne County. Search every listing, wander town by town, and see what is happening this month.',
    story:['Tuolumne runs from the Gold Rush streets of Sonora, Columbia and Jamestown up Highway 108 through Twain Harte and Pinecrest to Sonora Pass, and out Highway 120 through Groveland to the edge of Yosemite.',
      'This guide gathers every local business we can find into one place, from Columbia candy shops to Sonora diners, mountain cabins, rafting outfitters and the trades that keep it all running.'],
    seat:'Sonora', near:'east of Modesto, reaching all the way to Yosemite National Park', wiki:'https://en.wikipedia.org/wiki/Tuolumne_County,_California',
    known:'Columbia State Historic Park, Railtown 1897 State Historic Park in Jamestown, the Highway 120 gateway to Yosemite, Pinecrest Lake and Dodge Ridge, and the Stanislaus National Forest',
    seal:'Est. 1850', road:'Climb <em>Highway 108</em>', roadP:'Highway 49 links Jamestown, Sonora and Columbia. Highway 108 climbs east through Twain Harte and Pinecrest toward Sonora Pass, and Highway 120 runs through Groveland to Yosemite. Tap any stop to see what is there.',
    sugg:['Railtown','Pizza','Cabin','Columbia','Rafting','Coffee']}
}[CFG.county];
const NET = [['amador', 'Amador', 'Wine country with a Gold Rush soul', 'shenandoah'], ['calaveras', 'Calaveras', 'Giant sequoias, caverns and Main Street wine towns', 'big-trees'], ['tuolumne', 'Tuolumne', 'Gold Rush streets and the road to Yosemite', 'hetch-hetchy']];
/* photographs (Wikimedia Commons, credited on the About page) */
const PH = {
  amador: {hero:[['suttercreek-main','Sutter Creek','Main Street','50% 60%'],['shenandoah','Shenandoah Valley','Vineyards near Plymouth','50% 50%'],['daffodil-hill','Volcano','Daffodil Hill in spring','40% 60%'],['black-chasm','Volcano','Black Chasm Cavern','50% 50%'],['tailing-wheel','Jackson','Kennedy Tailing Wheels','50% 50%'],['carson-pass','Highway 88','Carson Pass','50% 40%'],['preston-castle','Ione','Preston Castle','50% 40%']],
    towns:{'Jackson':'jackson-main','Sutter Creek':'suttercreek-main','Amador City':'amadorcity-main','Plymouth':'shenandoah','Ione':'preston-castle','Volcano':'daffodil-hill-2','Pine Grove':'carson-pass-2','Pioneer':'round-top-lake','Kirkwood':'kirkwood','Drytown':'plymouth-winery','Fiddletown':'amador-vineyard','River Pines':'amador-vineyard','Countywide':'suttercreek-pano'},
    cats:{wine:'amador-vineyard',dining:'am-buffalo-chips',lodging:'suttercreek-inn',shopping:'amadorcity-imperial',attractions:'black-chasm-2',drinks:'am-volcano-saloon',food:'plymouth-winery',events:'shenandoah',realestate:'am-ione-house',community:'am-sc-church',auto:'carson-pass-2',home:'am-knight-foundry',pro:'am-courthouse',wellness:'round-top-lake',pets:'am-fair-horses'},
    intro:['suttercreek-inn','amadorcity-imperial'], events:'daffodil-hill', cta:'shenandoah', dir:'suttercreek-pano', towns_:'jackson-main', cats_:'amador-vineyard', about:'tailing-wheel', ev_:'daffodil-hill-2',
    pool:['shenandoah','suttercreek-main','amador-vineyard','jackson-main','carson-pass']},
  calaveras: {hero:[['big-trees','Arnold','Calaveras Big Trees','50% 50%'],['murphys-winter','Murphys','Main Street in winter','50% 60%'],['ironstone','Murphys','Vineyards outside town','50% 50%'],['mercer-caverns','Murphys','Mercer Caverns','50% 50%'],['new-melones','Lake country','New Melones Lake','50% 50%'],['ebbetts-pass','Highway 4','Ebbetts Pass','50% 40%'],['angels-frog-art','Angels Camp','Home of the jumping frog','50% 50%']],
    towns:{'Murphys':'murphys-winter','Angels Camp':'angels-frog-art','San Andreas':'calaveras-cattle','Arnold':'big-trees','Valley Springs':'valley-springs','Copperopolis':'copperopolis-store','Mokelumne Hill':'mokehill-ioof','West Point':'stanislaus-sandbar','Avery':'big-trees-2','Vallecito':'mercer-caverns-2','Mountain Ranch':'fowler-peak','Burson':'calaveras-cattle-2','Wallace':'calaveras-cattle-2','Glencoe':'fowler-peak','Douglas Flat':'vines-rocks','Rail Road Flat':'fowler-peak','Hathaway Pines':'big-trees-3','Milton':'new-melones-2','Countywide':'murphys-banner'},
    cats:{wine:'ironstone',dining:'murphys-banner',lodging:'murphys-hotel-1936',shopping:'copperopolis-store',attractions:'mercer-caverns',drinks:'murphys-winter',food:'vines-rocks',events:'ironstone-amph',realestate:'cv-utica-mansion',community:'cv-mokehill-church',auto:'ebbetts-pass-3',home:'copperopolis-armory',pro:'cv-courthouse',wellness:'cv-bigtrees-trail',pets:'cv-livestock'},
    intro:['murphys-hotel-1936','big-trees-3'], events:'ironstone-amph', cta:'ebbetts-pass-2', dir:'murphys-banner', towns_:'murphys-winter', cats_:'ironstone', about:'lightner-mine', ev_:'frog-jump',
    pool:['murphys-winter','big-trees','new-melones','ironstone','ebbetts-pass']},
  tuolumne: {hero:[['columbia-stage','Columbia','Stagecoach on Main Street','50% 55%'],['hetch-hetchy','Yosemite','Hetch Hetchy','50% 50%'],['jamestown-main','Jamestown','Main Street','50% 55%'],['pinecrest-lake','Pinecrest','Pinecrest Lake','50% 50%'],['sonora-pass-sunset','Highway 108','Sonora Pass at sunset','50% 50%'],['groveland-main','Groveland','Main Street','50% 55%'],['tuolumne-meadows','High country','Tuolumne Meadows','50% 50%']],
    towns:{'Sonora':'sonora-street','Columbia':'columbia-fallon','Jamestown':'jamestown-hotel','Twain Harte':'pinecrest-shore','Groveland':'groveland-main-2','Tuolumne':'strawberry-river','Pinecrest':'pinecrest-lake-2','Mi-Wuk Village':'dodge-ridge','Long Barn':'relief-reservoir','Soulsbyville':'tuolumne-river','Chinese Camp':'chinese-camp','Countywide':'sonora-pass'},
    cats:{wine:'tuolumne-river-2',dining:'jamestown-main',lodging:'columbia-fallon',shopping:'columbia-towle',attractions:'railtown-shop',drinks:'groveland-saloon',food:'columbia-holiday',events:'pinecrest-lake-3',realestate:'tu-sugg-house',community:'tu-st-james',auto:'tu-hwy108',home:'jamestown-blacksmith',pro:'tu-courthouse',wellness:'rainbow-pools',pets:'tu-bella-horse-meadow'},
    intro:['columbia-stage-2','pinecrest-lake'], events:'columbia-holiday', cta:'sonora-pass-sunset', dir:'jamestown-main', towns_:'groveland-main', cats_:'columbia-towle', about:'railtown-shop', ev_:'columbia-stage',
    pool:['hetch-hetchy-2','pinecrest-lake-3','piute-lake','huckleberry-lake','tuolumne-canyon']}
}[CFG.county];
let CREDITS = {};
const pimg = (id, w = 900) => `${CFG.photos}${id}-${w}.webp`;
const hashN = s => [...String(s)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
const townPhoto = t => PH.towns[t] || PH.pool[hashN(t) % PH.pool.length];
const catPhoto = k => PH.cats[k] || PH.pool[hashN(k) % PH.pool.length];
const img = (id, alt, w = 900, eager = false) => `<img src="${pimg(id, w)}"${w === 2000 ? ` srcset="${pimg(id, 900)} 900w, ${pimg(id, 2000)} 2000w" sizes="100vw"` : ''} alt="${esc(alt)}" loading="${eager ? 'eager' : 'lazy'}" decoding="async">`;
const credit = id => { const c = CREDITS[id]; return c ? `Photo: ${esc(c.artist)}, ${esc(c.license)}` : ''; };
function pageHero({photo, crumbs = [], kick = '', title, sub = '', meta = '', short = false, room = false}) {
  return `<section class="phero${short ? ' short' : ''}${room ? ' room' : ''} grain" data-par>${img(photo, '', 2000, true)}<div class="wrap">
    ${crumbs.length ? `<nav class="crumbs" aria-label="Breadcrumb">${crumbs.map(([h, l]) => h ? `<a href="${h}">${esc(l)}</a>` : `<span>${esc(l)}</span>`).join('<span aria-hidden="true">/</span>')}</nav>` : ''}
    ${kick ? `<span class="kick">${kick}</span>` : ''}<h1>${title}</h1>${sub ? `<p class="sub">${sub}</p>` : ''}${meta ? `<div class="meta">${meta}</div>` : ''}</div>
    <span class="pc2" data-credit="${photo}">${credit(photo)}</span></section>`;
}
const CATS = [
  ['wine','Wineries & Tasting Rooms','Estate wineries, Main Street tasting rooms and wine tours'],
  ['dining','Restaurants & Cafes','Breakfast spots, bakeries, coffee and dinner'],
  ['lodging','Lodging & Camping','Inns, B&Bs, cabins, resorts and RV parks'],
  ['shopping','Shopping & Antiques','Boutiques, antiques, gifts and outfitters'],
  ['attractions','Attractions, Arts & Recreation','Caverns, museums, theater, trails and lakes'],
  ['drinks','Breweries, Bars & Nightlife','Taprooms, saloons, lounges and live music'],
  ['food','Groceries & Specialty Food','Markets, farm stands and local makers'],
  ['wellness','Health, Beauty & Wellness','Salons, spas, fitness and healthcare'],
  ['home','Home & Trade Services','Builders, plumbers, electricians and more'],
  ['pro','Professional & Financial Services','Insurance, finance, legal, marketing and tech'],
  ['realestate','Real Estate','Agents, brokers, title and property management'],
  ['auto','Auto & Transportation','Repair, tires, fuel, drivers and shuttles'],
  ['events','Events, Weddings & Catering','Venues, caterers, rentals and photographers'],
  ['pets','Pets & Animals','Vets, grooming, boarding and rescue'],
  ['community','Community & Nonprofits','Clubs, foundations, churches and services']
];
const CATMAP = Object.fromEntries(CATS.map(c => [c[0], c]));
const IC = {
  search:'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14Zm9 16-4.3-4.3', heart:'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z',
  menu:'M4 7h16M4 12h16M4 17h16', x:'M6 6l12 12M18 6 6 18', pin:'M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11Zm0-9.2a1.8 1.8 0 1 0 0-.1',
  clock:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 4.5V12l3 2', phone:'M6.6 3.5 9 3l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2-.5 2.4A2.5 2.5 0 0 1 18 19.5 15.5 15.5 0 0 1 4.5 6 2.5 2.5 0 0 1 6.6 3.5Z',
  mail:'M3.5 6h17v12h-17zM3.5 6l8.5 7 8.5-7', ig:'M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4ZM12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7ZM17.2 6.8h.01', fb:'M14 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5H17V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H8.2v3H11V21', web:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18',
  share:'M12 3v12M7 8l5-5 5 5M5 13v6h14v-6', arrow:'M5 12h14m-5-5 5 5-5 5', grid:'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z', list:'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01',
  filter:'M4 6h16M7 12h10M10 18h4', cal:'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4', chev:'M9 6l6 6-6 6', chevl:'M15 6l-6 6 6 6',plus:'M12 5v14M5 12h14', dir:'M12 2 2 12l10 10 10-10Zm-2 13v-3h4l-1.5-1.5L14 9', copy:'M8 8h12v12H8zM4 16V4h12',
  wine:'M8 2h8l-.6 6.5a3.4 3.4 0 0 1-6.8 0L8 2Zm4 10.5V20m-4 0h8', dining:'M6 2v8a2 2 0 0 0 4 0V2M8 2v20M17 2c-2.2 2.3-2.2 7.5 0 9.5V22', drinks:'M5 4h12l-1.2 15.2A2 2 0 0 1 13.8 21H8.2a2 2 0 0 1-2-1.8L5 4Zm12 4h2a2.5 2.5 0 0 1 0 5h-2.4',
  lodging:'M3 20V8.5L12 3l9 5.5V20M9 20v-6h6v6', shopping:'M5 8h14l-1.2 13H6.2L5 8Zm4 0V6a3 3 0 0 1 6 0v2', food:'M4 10h16l-2 10H6L4 10Zm4-5 2.5 5M16 5l-2.5 5',
  attractions:'M3 20 9 9l4 6 3-4 5 9H3Zm13.5-13a2 2 0 1 0 0-.1', wellness:'M12 21s-8-5-8-11a4.2 4.2 0 0 1 8-1.8A4.2 4.2 0 0 1 20 10c0 6-8 11-8 11Z',
  home:'M3 11l9-7 9 7v9H3v-9Zm6 9v-5h6v5', auto:'M4 15l2-6h12l2 6v4H4v-4Zm3 4v2m10-2v2M4 15h16', realestate:'M4 21V10l8-6 8 6v11M10 14h4m-2-2v4', pro:'M4 7h16v12H4V7Zm5 0V5h6v2M4 12h16',
  events:'M5 5h14v15H5V5Zm0 5h14M9 3v4m6-4v4', pets:'M6 11a2 2 0 1 0 0-.1M18 11a2 2 0 1 0 0-.1M9 7a2 2 0 1 0 0-.1M15 7a2 2 0 1 0 0-.1M8 18c0-3 2-5 4-5s4 2 4 5-8 3-8 0Z',
  star:'M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.5 2.9 1-6.1L3.2 9.5l6.1-.9L12 3Z',
  community:'M8 11a3 3 0 1 0 0-.1M16 11a3 3 0 1 0 0-.1M3 20c0-3 2-5 5-5s5 2 5 5m-2-1c0-3 2-4 5-4s5 2 5 5'
};
const svg = (k, s = 20, w = 1.8) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${IC[k] || IC.pro}"/></svg>`;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
function safeJSON(s) { try { return s ? JSON.parse(s) : null } catch (e) { return null } }
const $ = (s, el = root) => el.querySelector(s);
const $$ = (s, el = root) => [...el.querySelectorAll(s)];
const store = {get(k, d) { try { const v = localStorage.getItem('gcd:' + CFG.county + ':' + k); return v ? JSON.parse(v) : d } catch (e) { return d } },
  set(k, v) { try { localStorage.setItem('gcd:' + CFG.county + ':' + k, JSON.stringify(v)) } catch (e) {} }};

/* routing */
function url(page, param) {
  const base = CFG.routes[page] || CFG.routes.home;
  if (!param) return base;
  return CFG.hashMode ? base + '#' + encodeURIComponent(param) : base + (base.includes('?') ? '&' : '?') + 'id=' + encodeURIComponent(param);
}
function param() {
  const q = new URLSearchParams(location.search);
  return decodeURIComponent(q.get('id') || q.get('town') || q.get('cat') || location.hash.slice(1) || '');
}

/* data */
let SPOT = [], DATA = [], EVENTS = [], SPRITE = {cols: 20, rows: 1}, META = {}, TYL = {};
const tyLabel = r => (r.ty && TYL[r.cat]?.[r.ty]) || '';
const PAL = {amador: ['#6b1734','#b08528','#6f7f4e','#46566b','#8a5a3b','#9c3b54','#5e6b3a','#7a4a2a'], calaveras: ['#2f5a3c','#b5763a','#4a6b80','#8a7660','#5b7a3f','#6e5a4a','#3e5f63','#9a5f34'], tuolumne: ['#24506e','#c56a45','#5e7a4a','#7d6a58','#3d6a7d','#a4573a','#4d5f73','#8b6d3f']}[CFG.county];
async function load() {
  const j = p => fetch(CFG.data + p, {cache: 'no-cache'}).then(r => { if (!r.ok) throw new Error(p); return r.json() });
  const [b, e, s, m] = await Promise.all([j('businesses.json'), j('events.json').catch(() => []), j('sprite.json').catch(() => ({cols: 20, rows: 1})), j('meta.json').catch(() => ({}))]);
  TYL = Object.fromEntries(Object.entries(m.types || {}).map(([c, ts]) => [c, Object.fromEntries(ts)]));
  DATA = b.map(r => ({...r, _s: [r.name, r.town, CATMAP[r.cat]?.[1], tyLabel(r), r.intro, r.address].join(' ').toLowerCase()}));
  EVENTS = e; SPRITE = s; META = m;
  SPOT = await j('spotlight.json').catch(() => []);
  CREDITS = await fetch(CFG.photos + 'credits.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
}
const byId = id => DATA.find(r => r.id === id);
const townsList = () => Object.entries(DATA.reduce((a, r) => (a[r.town] = (a[r.town] || 0) + 1, a), {})).sort((a, b) => a[0] === 'Countywide' ? 1 : b[0] === 'Countywide' ? -1 : b[1] - a[1]);
const catCount = k => DATA.filter(r => r.cat === k).length;

/* time (Pacific) */
function nowPT() {
  const p = new Intl.DateTimeFormat('en-US', {timeZone: 'America/Los_Angeles', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false}).formatToParts(new Date());
  const g = t => p.find(x => x.type === t)?.value;
  return {d: ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(g('weekday')), m: (+g('hour') % 24) * 60 + (+g('minute'))};
}
function todayPT() { const s = new Date().toLocaleDateString('en-CA', {timeZone: 'America/Los_Angeles'}); return s; }
function openState(r) {
  if (!r.hz) return null;
  const {d, m} = nowPT();
  const today = r.hz[d];
  if (today === undefined) return null;
  if (!today || !today.length) return {open: false, label: 'Closed today'};
  for (const [a, b] of today) if (m >= a && m < b) return {open: true, label: 'Open until ' + fmtMin(b)};
  const next = today.find(([a]) => m < a);
  return {open: false, label: next ? 'Opens ' + fmtMin(next[0]) : 'Closed now'};
}
function fmtMin(x) { x = x % 1440; const h = Math.floor(x / 60), mm = x % 60; const ap = h >= 12 ? 'pm' : 'am'; const hh = h % 12 || 12; return hh + (mm ? ':' + String(mm).padStart(2, '0') : '') + ap; }

/* pieces */
function logo(r, cls = '') {
  if (r.logo !== undefined && r.logo !== null) {
    const s = cls.includes('xl') ? 84 : cls.includes('sm') ? 32 : 50;
    return `<span class="lg ${cls}" role="img" aria-label="${esc(r.name)} logo"><i style="background-image:url('${CFG.data}logos.webp');background-size:${SPRITE.cols * s}px ${SPRITE.rows * s}px;background-position:-${(r.logo % SPRITE.cols) * s}px -${Math.floor(r.logo / SPRITE.cols) * s}px;width:${s}px;height:${s}px"></i></span>`;
  }
  const ini = r.name.replace(/^(the|a)\s+/i, '').split(/\s+/).filter(w => /[A-Za-z]/.test(w)).slice(0, 2).map(w => w.replace(/[^A-Za-z]/g, '')[0] || '').join('').toUpperCase();
  const col = PAL[[...r.name].reduce((a, c) => a + c.charCodeAt(0), 0) % PAL.length];
  return `<span class="lg mono ${cls}" style="background:color-mix(in srgb,${col} 80%,#000)" aria-hidden="true">${esc(ini || '?')}</span>`;
}
const saved = () => store.get('saved', []);
function heart(r) { const on = saved().includes(r.id); return `<button class="heart" type="button" data-save="${esc(r.id)}" aria-pressed="${on}" aria-label="${on ? 'Remove from saved' : 'Save'} ${esc(r.name)}">${svg('heart', 18, 2)}</button>`; }
function openBadge(r) { const o = openState(r); return o ? `<span class="badge ${o.open ? 'open' : 'closed'}"><span class="dt"></span>${esc(o.label)}</span>` : ''; }
function card(r, i = 0) {
  return `<article class="bc" style="animation-delay:${Math.min(i, 12) * 25}ms">
    <div class="top">${logo(r)}<div><h3><a href="${url('business', r.id)}">${esc(r.name)}</a></h3><div class="meta"><span class="cattag">${esc(tyLabel(r) || CATMAP[r.cat]?.[1] || '')}</span><span>${esc(r.town)}</span></div></div></div>
    <p class="in">${esc(r.intro)}</p>${r.tc ? `<p class="tcn">${svg('phone', 14)} Shown online as closed, which may be out of date. Call ahead.</p>` : ''}
    <div class="ft">${openBadge(r)}${r.phone ? `<a class="ph" href="tel:+1${r.phone.replace(/\D/g, '')}">${esc(r.phone)}</a>` : ''}<span class="sv">${heart(r)}</span></div></article>`;
}
function skel(n = 6) { return `<div class="grid">${Array.from({length: n}, () => '<div class="skel"></div>').join('')}</div>`; }
function toast(msg) { const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg; root.appendChild(t); setTimeout(() => t.remove(), 2200); }

/* line map */
const MAPS = {
  amador: {w: 640, h: 420, roads: [
      {id:'49', c:'--line1', pts:[[150,40],[150,250],[210,310]]},
      {id:'88', c:'--line2', pts:[[210,310],[300,310],[360,250],[600,250]]},
      {id:'104', c:'--line3', pts:[[150,250],[150,290],[60,380]]},
      {id:'E16', c:'--line4', pts:[[150,40],[290,40]]},
      {id:'V', c:'--line4', pts:[[360,250],[360,160]]}],
    st:{'Plymouth':[150,40,'l'],'Fiddletown':[290,40,'r'],'Drytown':[150,105,'l'],'Amador City':[150,175,'l'],'Sutter Creek':[150,250,'l'],'Jackson':[210,310,'b'],'Ione':[60,380,'r'],'Pine Grove':[360,250,'b',34],'Volcano':[360,160,'r'],'Pioneer':[470,250,'b'],'Kirkwood':[600,250,'t']},
    breaks:[[535,250]]},
  calaveras: {w: 640, h: 420, roads: [
      {id:'49', c:'--line1', pts:[[220,40],[220,170],[270,230]]},
      {id:'4', c:'--line2', pts:[[110,350],[200,260],[270,230],[420,230],[520,130],[600,130]]},
      {id:'12', c:'--line3', pts:[[220,170],[150,170],[70,250]]},
      {id:'26', c:'--line4', pts:[[220,40],[300,40],[340,0]]},
      {id:'MR', c:'--line4', pts:[[220,170],[340,170]]}],
    st:{'Mokelumne Hill':[220,40,'l'],'West Point':[330,10,'r'],'San Andreas':[220,170,'r',0,-16],'Mountain Ranch':[340,170,'r'],'Valley Springs':[70,250,'r'],'Burson':[110,210,'l'],'Angels Camp':[270,230,'b'],'Copperopolis':[110,350,'r'],'Vallecito':[350,230,'b'],'Douglas Flat':[385,230,'t'],'Murphys':[420,230,'b'],'Arnold':[520,130,'t'],'Wallace':[40,290,'r'],'Glencoe':[300,40,'b']},
    breaks:[]},
  tuolumne: {w: 640, h: 420, roads: [
      {id:'49', c:'--line1', pts:[[190,40],[190,160],[130,240],[130,350]]},
      {id:'108', c:'--line2', pts:[[190,160],[300,160],[380,110],[450,80],[520,60],[610,40]]},
      {id:'120', c:'--line3', pts:[[130,350],[260,380],[420,380],[540,380]]},
      {id:'TR', c:'--line4', pts:[[300,160],[340,240]]}],
    st:{'Columbia':[190,40,'l'],'Sonora':[190,160,'l'],'Jamestown':[130,240,'l'],'Chinese Camp':[130,350,'l'],'Soulsbyville':[300,160,'b',0,6],'Twain Harte':[380,110,'b'],'Mi-Wuk Village':[450,80,'t'],'Long Barn':[520,60,'b'],'Pinecrest':[610,40,'t'],'Tuolumne':[340,240,'r'],'Groveland':[420,380,'t']},
    breaks:[[490,380]]}
};
function lineMap(hiTown, small) {
  const M = MAPS[CFG.county]; const counts = Object.fromEntries(townsList());
  const roads = M.roads.map(rd => `<polyline class="rd" points="${rd.pts.map(p => p.join(',')).join(' ')}" style="stroke:var(${rd.c})"/>`).join('');
  const brk = M.breaks.map(([x, y]) => `<g><rect x="${x - 7}" y="${y - 12}" width="14" height="24" fill="var(--card)"/><path d="M${x - 7} ${y - 12} l6 24 M${x + 1} ${y - 12} l6 24" stroke="var(--ink3)" stroke-width="2"/></g>`).join('');
  const sts = Object.entries(M.st).filter(([t]) => counts[t] || t === hiTown).map(([t, [x, y, pos]]) => {
    const n = counts[t] || 0; const r = Math.max(7, Math.min(15, 5 + Math.sqrt(n) * 1.1));
    const dx = M.st[t][3] || 0;
    const tx = (pos === 'l' ? x - r - 8 : pos === 'r' ? x + r + 8 : x) + dx; const ty = (pos === 't' ? y - r - 24 : pos === 'b' ? y + r + 18 : y + 5) + (M.st[t][4] || 0);
    const an = pos === 'l' ? 'end' : pos === 'r' ? 'start' : 'middle';
    const cls = hiTown ? (t === hiTown ? ' hi' : ' dim') : '';
    return `<a class="st${cls}" href="${url('town', t)}" aria-label="${esc(t)}, ${n} listings"><circle class="o" cx="${x}" cy="${y}" r="${r}"/><text x="${tx}" y="${ty}" text-anchor="${an}">${esc(t)}</text>${small ? '' : `<text class="n" x="${tx}" y="${ty + 16}" text-anchor="${an}">${n}</text>`}</a>`;
  }).join('');
  return `<svg class="lmap" viewBox="-30 -30 ${M.w + 60} ${M.h + 50}" role="group" aria-label="Map of towns in ${COUNTY.name} along the main highways">${roads}${brk}${sts}</svg>`;
}
function legend() {
  const names = {amador: [['--line1','Highway 49'],['--line2','Highway 88'],['--line3','Highway 104'],['--line4','Local roads']], calaveras: [['--line1','Highway 49'],['--line2','Highway 4'],['--line3','Highway 12'],['--line4','Highway 26 and local roads']], tuolumne: [['--line1','Highway 49'],['--line2','Highway 108'],['--line3','Highway 120 to Yosemite'],['--line4','Tuolumne Road']]}[CFG.county];
  return `<div class="legend">${names.map(([c, n]) => `<span><i style="background:var(${c})"></i>${n}</span>`).join('')}<span>Not to scale</span></div>`;
}

/* chrome */
function wordmark() { return `<span class="wm"><em>${esc(COUNTY.short)}</em><i></i><b>Local</b></span>`; }
function header() {
  const n = saved().length; const p = CFG.page;
  const nav = [['directory','Directory'],['towns','Towns'],['categories','Categories'],['events','Events'],['newsletter','Newsletter']];
  const cur = k => (p === k || (k === 'towns' && p === 'town') || (k === 'categories' && p === 'category') || (k === 'directory' && p === 'business')) ? ' aria-current="page"' : '';
  return `<header class="hdr ov"><div class="wrap">
    <a href="${url('home')}" aria-label="${esc(COUNTY.brand)} home">${wordmark()}</a>
    <div class="csw"><button class="cswb" type="button" data-csw aria-expanded="false" aria-label="Switch county">${svg('chev', 14, 2.2)}</button><div class="cswp"><span class="kick">Gold Country Local</span>${NET.map(([k, n, t]) => `<a href="${k === CFG.county ? url('home') : CFG.net[k]}"${k === CFG.county ? ' aria-current="page"' : ''}><b>${n}<i>Local</i></b><span>${t}</span></a>`).join('')}</div></div>
    <nav class="nav" aria-label="Main">${nav.map(([k, l]) => `<a href="${url(k)}"${cur(k)}>${l}</a>`).join('')}</nav>
    <div class="hact"><a class="kpill adv" href="${url('advertise')}"${p === 'advertise' ? ' aria-current="page"' : ''}>Advertise</a><button class="kpill" type="button" data-pal aria-label="Search">${svg('search', 17)}<span>Search</span><kbd>Ctrl K</kbd></button>
    <button class="ibtn" type="button" data-savedopen aria-label="Saved businesses">${svg('heart', 18)}${n ? `<span class="bd">${n}</span>` : ''}</button>
    <button class="ibtn menu" type="button" data-menu aria-label="Menu">${svg('menu', 20)}</button></div></div></header>`;
}
function footer() {
  const towns = townsList().filter(t => t[0] !== 'Countywide').slice(0, 7);
  return `<footer class="foot"><span class="ghostw" aria-hidden="true">${esc(COUNTY.short)}</span><div class="wrap"><div class="fg2">
    <div>${wordmark()}<p style="margin-top:22px;max-width:36ch">An independent, free guide to the local businesses and events of ${esc(COUNTY.name)}, California. Events refresh daily; the full directory refreshes monthly.</p>
      <a class="btn acc sm" style="margin-top:22px" href="${url('about')}#add">Add your business ${svg('arrow', 16, 2)}</a></div>
    <div><h2>Explore</h2><ul><li><a href="${url('directory')}">All businesses</a></li><li><a href="${url('categories')}">Categories</a></li><li><a href="${url('events')}">Events calendar</a></li><li><a href="${url('towns')}">Towns</a></li></ul></div>
    <div><h2>Towns</h2><ul>${towns.map(([t]) => `<li><a href="${url('town', t)}">${esc(t)}</a></li>`).join('')}</ul><h2 style="margin-top:26px">Gold Country Local</h2><ul>${NET.map(([k, n]) => `<li><a href="${k === CFG.county ? url('home') : CFG.net[k]}">${n} Local${k === CFG.county ? ' (you are here)' : ''}</a></li>`).join('')}</ul></div>
    <div><h2>For businesses</h2><ul><li><a href="${url('advertise')}">Advertise &amp; spotlights</a></li><li><a href="${url('newsletter')}">The weekly newsletter</a></li><li><a href="${url('about')}#add">Add a listing</a></li><li><a href="${url('about')}#add">Update a listing</a></li><li><a href="${url('about')}">About this guide</a></li><li><a href="${url('about')}#photos">Photo credits</a></li></ul></div>
  </div><div class="base"><span>${esc(COUNTY.brand)} &middot; ${DATA.length.toLocaleString()} listings${META.updated ? ' &middot; Updated ' + esc(fmtDate(META.updated)) : ''}</span><span><a href="https://goldcountrylocal.com/privacy/">Privacy</a> &middot; <a href="https://goldcountrylocal.com/">Gold Country Local</a> &middot; Built by <a href="https://www.coremapbuilds.com/">CoreMap Builds</a></span></div></div></footer>`;
}
function fmtDate(s) { const [y, m, d] = s.slice(0, 10).split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString('en-US', {month: 'long', day: 'numeric', year: 'numeric'}); }
function frame(inner) {
  return (CFG.chrome === 'none' ? '' : `<a class="skip" href="#gcdmain">Skip to content</a>` + header()) + `<main id="gcdmain" tabindex="-1">${inner}</main>` + (CFG.chrome === 'none' ? '' : footer()) +
    `<div class="pal" role="dialog" aria-modal="true" aria-label="Search"><div class="sh" data-close></div><div class="bx"><div class="in">${svg('search', 22)}<input type="search" placeholder="Search businesses, towns, categories" aria-label="Search" autocomplete="off"><button class="ibtn" type="button" data-close aria-label="Close">${svg('x', 18)}</button></div><div class="res" role="listbox"></div><div class="ft"><span><kbd>&uarr;</kbd> <kbd>&darr;</kbd> to move</span><span><kbd>Enter</kbd> to open</span><span><kbd>Esc</kbd> to close</span></div></div></div>
     <div class="drawer" data-dr="menu"><div class="sh" data-close></div><div class="pn"><button class="ibtn" type="button" data-close aria-label="Close menu" style="align-self:flex-end;color:#fff">${svg('x', 18)}</button><h3>${wordmark()}</h3>${[['home','Home'],['directory','Directory'],['towns','Towns'],['categories','Categories'],['events','Events'],['newsletter','Newsletter'],['advertise','Advertise'],['about','About &amp; add a listing']].map(([k, l]) => `<a href="${url(k)}">${l}</a>`).join('')}<span class="kick" style="margin-top:26px">Next door</span>${NET.filter(n => n[0] !== CFG.county).map(([k, n]) => `<a href="${CFG.net[k]}">${n} Local ${svg('arrow', 18, 1.6)}</a>`).join('')}</div></div>
     <div class="drawer" data-dr="saved"><div class="sh" data-close></div><div class="pn"><h3>Saved <em>places</em></h3><div data-savedlist></div></div></div>`;
}
const sparks = (n = 26) => `<div class="sparks" aria-hidden="true">${Array.from({length: n}, (_, i) => `<i style="left:${(hashN('x' + i) % 1000) / 10}%;top:${40 + (hashN('y' + i) % 600) / 10}%;animation-duration:${6 + (hashN('d' + i) % 80) / 10}s;animation-delay:-${(hashN('e' + i) % 90) / 10}s"></i>`).join('')}</div>`;

function nextDoor(h2 = 'Cross the county line') {
  const n = NET.filter(x => x[0] !== CFG.county);
  return `<section class="sec nd"><div class="wrap"><div class="sh2" data-rv><div><span class="kick">Gold Country Local</span><h2>${h2.replace(/(line|door)$/, '<em>$1</em>')}</h2><p>${esc(COUNTY.short)}, ${n.map(x => x[1]).join(' and ')} sit side by side, and plenty of us cross between them every day. Each has its own guide.</p></div></div>
    <div class="ndg">${n.map(([k, nm, t, ph], i) => `<a class="ndc" href="${CFG.net[k]}" data-rv style="--d:${i * 100}ms">${img(ph, nm + ' County')}<div><span class="kick">${nm} County</span><h3>${nm} <em>Local</em></h3><p>${esc(t)}</p><span class="lk">Visit ${nm.toLowerCase()}local.com ${svg('arrow', 16, 2)}</span></div></a>`).join('')}</div></div></section>`;
}

/* pages */
/* Local of the month: human-interest nominations */
const LX_PHOTOS = [
  ['photo-1593100126453-19b562a800c1', 'Turning 100', 'A grandmother hugging her granddaughter', '45% 40%'],
  ['photo-1581952975975-08cd95a728d4', 'Welcome to the world', 'New parents holding their baby', '50% 45%'],
  ['photo-1571984129381-41d698ebca6b', 'Just married', 'A bride and groom laughing among the pines', '50% 40%'],
  ['photo-1753351052617-62818ffc9173', 'Open for business', 'Two shop owners in aprons', '50% 30%'],
  ['photo-1665713462883-19da5a746acd', 'Class of ' + new Date().getFullYear(), 'A graduate between proud parents', '50% 35%'],
  ['photo-1611432550708-bccd4702d6f9', 'A lifetime on the land', 'A rancher in a straw hat', '55% 35%']];
const lxImg = (id, w) => `https://images.unsplash.com/${id}?w=${w}&q=72&auto=format&fit=crop`;
function localSpotlight() {
  const month = pd(todayPT()).toLocaleString('en-US', {month: 'long'});
  return `<section class="sec lxsec" aria-labelledby="lx-h"><div class="wrap lx">
      <div class="lxv" data-rv aria-hidden="true">${LX_PHOTOS.map(([id, cap, alt, pos], i) => `<figure class="lxs${i === 0 ? ' on' : ''}"><img src="${lxImg(id, 1000)}" srcset="${lxImg(id, 700)} 700w, ${lxImg(id, 1200)} 1200w" sizes="(max-width:860px) 100vw, 46vw" alt="${esc(alt)}" style="object-position:${pos}" loading="lazy" decoding="async"><figcaption>${esc(cap)}</figcaption></figure>`).join('')}
        <span class="lxcr">Photos: Unsplash</span></div>
      <div data-rv style="--d:120ms"><span class="kick">Local of the month</span><h2 id="lx-h">This month's <em>${esc(COUNTY.brand)}</em></h2>
        <p>Once a month we turn the spotlight on one neighbor. A 100th birthday, a brand-new baby, a wedding, a ribbon cutting, a graduation, fifty years on the same ranch. The milestones that make ${esc(COUNTY.name)} home.</p>
        <p>Know someone who deserves a moment? Tell us about them. A friend, a family member, a coworker, or yourself.</p>
        <div class="lxopen">${svg('star', 16)}<span>${esc(month)}'s ${esc(COUNTY.brand)} is open for nominations</span></div>
        <form class="form lxf" data-nominate novalidate>
          <div class="row2"><label><span>Your name <b class="req" aria-hidden="true">*</b></span><input name="first_name" required autocomplete="name"></label><label><span>Phone <b class="req" aria-hidden="true">*</b></span><input name="phone" type="tel" required autocomplete="tel"></label></div>
          <label>Email<input name="email" type="email" autocomplete="email"></label>
          <label>Who should we feature, and what's the story?<textarea name="story" rows="4" placeholder="Their name, the town, and what makes this month special"></textarea></label>
          <button class="btn pri" type="submit">Nominate a local ${svg('arrow', 16, 2)}</button>
          <p class="note lxnote">We'll reach out to you to confirm they'd like to be featured and to hear the whole story. Nothing is published without their OK.</p>
          <p class="note lxok" data-lxok role="status" hidden></p></form></div>
    </div></section>`;
}
function home() {
  const towns = townsList().filter(t => t[0] !== 'Countywide');
  const upcoming = upcomingEvents();
  const okCat = r => ['wine','dining','lodging','attractions','shopping','drinks'].includes(r.cat);
  let feat = DATA.filter(r => r.logo !== undefined && r.about && r.phone && okCat(r));
  if (feat.length < 8) feat = feat.concat(DATA.filter(r => !feat.includes(r) && (r.about || r.intro || '').length > 120 && r.phone && okCat(r)));
  feat = feat.sort(() => Math.random() - .5).slice(0, 8);
  const cats = CATS.map(c => [...c, catCount(c[0])]).filter(c => c[3]).sort((a, b) => b[3] - a[3]);
  const photoCats = ['wine', 'dining', 'lodging', 'attractions'];
  const pc = photoCats.map(k => cats.find(c => c[0] === k)).filter(Boolean);
  const rest = cats.filter(c => !photoCats.includes(c[0])).slice(0, 8);
  const openNow = DATA.filter(r => openState(r)?.open).length;
  const t = todayPT(); const ym = t.slice(0, 7);
  const thisMonth = upcoming.filter(e => e.date.slice(0, 7) <= ym).length;
  const H = PH.hero;
  const tick = [...towns.map(([n]) => n), ...CATS.slice(0, 6).map(c => c[1])];
  const fe = upcoming.find(e => !e.end || (pd(e.end) - pd(e.date)) / 864e5 <= 3) || upcoming[0];
  return `<section class="hero grain" aria-label="${esc(COUNTY.name)}">
      <div class="slides">${H.map(([id, place, cap, o], i) => `<div class="slide${i === 0 ? ' on' : ''}" style="--o:${o}">${img(id, cap + ', ' + place, 2000, i === 0)}</div>`).join('')}</div>
      <div class="in"><div class="wrap">
        <div><span class="kick">${COUNTY.eyebrow}</span><h1>${COUNTY.h1}</h1><p class="lede">${esc(COUNTY.lede)}</p>
          <form class="hs" data-go role="search">${svg('search', 22)}<label class="sr" for="hq">Search the directory</label><input id="hq" name="q" type="search" placeholder="Try ${esc(COUNTY.sugg.slice(0, 3).join(', '))}" autocomplete="off"><button class="btn acc" type="submit">Search</button></form>
          <div class="qp">${COUNTY.sugg.map(s => `<a href="${url('directory')}${CFG.hashMode ? '#q=' : '?q='}${encodeURIComponent(s)}">${esc(s)}</a>`).join('')}</div></div>
        <div class="cap"><b data-capt>${esc(H[0][2])}</b><span data-capp>${esc(H[0][1])}</span><div class="dots">${H.map((_, i) => `<button type="button" class="${i === 0 ? 'on' : ''}" data-slide="${i}" aria-label="Show photo ${i + 1}"></button>`).join('')}<button type="button" class="hpause" data-hpause aria-pressed="false" aria-label="Pause slideshow"><svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg></button></div></div>
      </div></div><span class="scue" aria-hidden="true"></span></section>
    <div class="tick" aria-hidden="true"><div class="tr">${[...tick, ...tick].map(x => `<span>${esc(x)}</span>`).join('')}</div></div>

    <section class="sec"><div class="wrap split">
      <div data-rv><span class="kick">The local guide</span><h2>Every shop, cellar &amp; <em>Main Street</em> in one place</h2>${COUNTY.story.map(p => `<p>${esc(p)}</p>`).join('')}
        <div class="nums"><div><b data-count="${DATA.length}">${DATA.length}</b><span>Local listings</span></div><div><b data-count="${towns.length}">${towns.length}</b><span>Towns</span></div>${openNow > 5 ? `<div><b data-count="${openNow}">${openNow}</b><span>Open right now</span></div>` : `<div><b data-count="${upcoming.length}">${upcoming.length}</b><span>Upcoming events</span></div>`}</div>
        <div style="margin-top:34px;display:flex;gap:12px;flex-wrap:wrap"><a class="btn pri" href="${url('directory')}">Browse the directory ${svg('arrow', 18, 2)}</a><a class="btn" href="${url('events')}">This month's events</a></div></div>
      <div class="collage" data-rv style="--d:150ms"><figure class="a">${img(PH.intro[0], '')}</figure><figure class="b">${img(PH.intro[1], '')}</figure><div class="seal">${esc(COUNTY.short)}<b>${esc(COUNTY.seal)}</b></div></div>
    </div></section>

    <section class="sec night grain" style="padding-bottom:clamp(50px,7vw,100px)">${sparks()}<div class="wrap">
      <div class="sh2" data-rv><div><span class="kick">Town by town</span><h2>Wander the <em>towns</em></h2><p>${towns.length} towns, each with its own main street. Pick one to see everything that is there.</p></div><div class="rnav"><button type="button" data-rail="-1" aria-label="Previous towns">${svg('chevl', 20)}</button><button type="button" data-rail="1" aria-label="Next towns">${svg('chev', 20)}</button></div></div>
      <div class="pcs" data-pcs>${towns.map(([tn, n], i) => `<a class="pc" href="${url('town', tn)}">${img(townPhoto(tn), tn)}<span class="no">${String(i + 1).padStart(2, '0')}</span><div class="tx"><h3>${esc(tn)}</h3><div class="ct"><span>${n} listings</span>${svg('arrow', 18, 1.6)}</div></div></a>`).join('')}</div>
    </div></section>

    <section class="sec"><div class="wrap">
      <div class="sh2" data-rv><div><span class="kick">What are you after?</span><h2>Eat, drink, stay &amp; <em>explore</em></h2></div><a class="lk" href="${url('categories')}">All categories ${svg('arrow', 16, 2)}</a></div>
      <div class="mosaic">${pc.map((c, i) => `<a class="mt ph${i > 1 ? ' t' : ''}" href="${url('category', c[0])}" data-rv style="--d:${i * 80}ms">${img(catPhoto(c[0]), '')}<span class="ic">${svg(c[0], 22)}</span><span class="ct">${c[3]}</span><h3>${esc(c[1])}</h3><p>${esc(c[2])}</p></a>`).join('')}
        ${rest.map((c, i) => `<a class="mt ph sm" href="${url('category', c[0])}" data-rv style="--d:${i * 50}ms">${img(catPhoto(c[0]), '')}<span class="ic">${svg(c[0], 22)}</span><span class="ct">${c[3]}</span><h3>${esc(c[1])}</h3></a>`).join('')}</div>
    </div></section>

    ${fe ? `<section class="sec night grain">${sparks(18)}<div class="wrap">
      <div class="sh2" data-rv><div><span class="kick">${esc(pd(t).toLocaleString('en-US', {month: 'long', year: 'numeric'}))}</span><h2>What's on in <em>${esc(COUNTY.short)}</em></h2><p>${thisMonth} events this month, pulled from local calendars every morning.</p></div><a class="lk" href="${url('events')}" style="color:var(--acc2)">Full calendar ${svg('arrow', 16, 2)}</a></div>
      <div class="evg"><a class="evf" href="${evHref(fe)}" data-rv>${img(PH.events, '')}<div class="bd">${showDate(fe).getDate()}<small>${esc(showDate(fe).toLocaleString('en-US', {weekday: 'long'}) + ' · ' + showDate(fe).toLocaleString('en-US', {month: 'long'}))}</small></div><h3>${esc(fe.title)}</h3><p>${esc(fe.blurb || fe.venue + ', ' + fe.town)}</p></a>
        <div class="evl" data-rv style="--d:120ms">${upcoming.filter(e => e !== fe).slice(0, 6).map(e => { const d = showDate(e); return `<a class="evi" href="${evHref(e)}"><div class="d">${d.getDate()}<small>${esc(d.toLocaleString('en-US', {month: 'short'}))}</small></div><div><h3>${esc(e.title)}</h3><p>${esc([e.time, e.venue, e.town].filter(Boolean).join(' · '))}</p></div>${svg('arrow', 20, 1.6)}</a>`; }).join('')}</div></div>
    </div></section>` : ''}

    ${localSpotlight()}

    <section class="sec alt"><div class="wrap">
      <div class="sh2" data-rv><div><span class="kick">Start here</span><h2>Local <em>favorites</em></h2><p>A rotating handful of places to eat, drink, stay and explore. Refresh for more.</p></div><a class="lk" href="${url('directory')}">Browse all ${DATA.length} ${svg('arrow', 16, 2)}</a></div>
      <div class="rail">${feat.map(card).join('')}</div></div></section>

    <section class="sec night grain"><div class="wrap mapwrap">
      <div data-rv><span class="kick">Getting around</span><h2>${COUNTY.road}</h2><p>${esc(COUNTY.roadP)}</p><div style="margin-top:28px">${legend()}</div></div>
      <div data-rv style="--d:150ms">${lineMap()}</div></div></section>

    ${faqSection()}
    ${nextDoor()}
    <section class="cta grain" data-par>${img(PH.cta, '', 2000)}<div class="wrap" data-rv><span class="kick">For local businesses</span><h2>Own a business in <em>${esc(COUNTY.short)}</em>?</h2><p>Listings are always free. Add yours, fix your hours, or send us your logo in two minutes.</p><div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn acc" href="${url('about')}#add">Add or update a listing ${svg('arrow', 18, 2)}</a><a class="btn ghost" href="${url('about')}">How it works</a></div></div></section>`;
}

function directory(opts = {}) {
  const q0 = new URLSearchParams(location.search).get('q') || (location.hash.startsWith('#q=') ? decodeURIComponent(location.hash.slice(3)) : '');
  const st = Object.assign({q: q0, towns: [], cats: [], tys: [], open: false, web: false, logo: false, sort: 'rel', view: store.get('view', 'grid'), n: 24}, opts.state || {});
  const fixed = opts.fixed || {};
  const title = opts.title || 'Business directory';
  const sub = opts.sub || `Every listing in ${COUNTY.name}, searchable and filterable. ${DATA.length.toLocaleString()} businesses and organizations.`;
  const towns = townsList(); const cats = CATS.map(c => [c[0], c[1], catCount(c[0])]).filter(c => c[2]);
  const html = `${opts.head || pageHero({photo: PH.dir, short: true, crumbs: [[url('home'), 'Home'], ['', 'Directory']], kick: 'The directory', title: 'Every local <em>business</em>', sub: esc(sub)})}
    <div class="wrap dlay"><aside class="side" aria-label="Filters"><div class="sheetbar"><b>Filters</b><button class="ibtn" type="button" data-sheetclose aria-label="Close filters">${svg('x', 18)}</button></div>
      <div class="fg"><h2>Quick filters</h2><label class="tog">Open now<input type="checkbox" data-f="open"></label><label class="tog">Has a website<input type="checkbox" data-f="web"></label><label class="tog">Has a logo<input type="checkbox" data-f="logo"></label></div>
      ${fixed.town ? '' : `<div class="fg"><h2>Town</h2>${towns.map(([t, n]) => `<label class="ck"><input type="checkbox" data-town="${esc(t)}"><span>${esc(t)}</span><b>${n}</b></label>`).join('')}</div>`}
      ${fixed.cat ? '' : `<div class="fg"><h2>Category</h2>${cats.map(([k, n, c]) => `<label class="ck"><input type="checkbox" data-cat="${k}"><span>${esc(n)}</span><b>${c}</b></label>`).join('')}</div>`}
    </aside><div>
      <div class="tbar"><label class="sbox">${svg('search', 18)}<span class="sr">Search</span><input type="search" data-q placeholder="Search names, services, towns" value="${esc(st.q)}"></label>
        <select class="sel" data-sort aria-label="Sort"><option value="rel">Best match</option><option value="az">A to Z</option><option value="rich">Most complete</option><option value="town">By town</option></select>
        <div class="seg" role="group" aria-label="View"><button type="button" data-view="grid" aria-pressed="${st.view === 'grid'}" aria-label="Grid view">${svg('grid', 18)}</button><button type="button" data-view="list" aria-pressed="${st.view === 'list'}" aria-label="List view">${svg('list', 18)}</button></div>
        <button class="btn fbtn" type="button" data-sheet>${svg('filter', 18)} Filters</button></div>
      <div class="types" data-types role="group" aria-label="Filter by type"></div><div class="active" data-active></div><div data-results></div><div class="more" data-morewrap></div></div></div>`;
  const after = () => {
    const side = $('.side');
    let cur = [];
    const scope = () => fixed.cat || (st.cats.length === 1 ? st.cats[0] : '');
    const moreBtn = () => { $('[data-morewrap]').innerHTML = cur.length > st.n ? `<button class="btn" type="button" data-more>Show more (${(cur.length - st.n).toLocaleString()} left)</button>` : '';
      io && io.disconnect(); const m = $('[data-more]'); if (m) { io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) more(); }, {rootMargin: '600px'}); io.observe(m); } };
    /* Show more adds the next cards to the end of the list. It never redraws the cards already on screen, so nothing flickers or jumps while you scroll. */
    const more = () => { const g = $('[data-results] .grid'); if (!g || cur.length <= st.n) return; const from = st.n; st.n += 24;
      g.insertAdjacentHTML('beforeend', cur.slice(from, st.n).map((r, i) => card(r, i)).join('')); moreBtn(); };
    const sync = () => {
      const q = st.q.trim().toLowerCase(), w = q.split(/\s+/).filter(Boolean);
      const os = r => openState(r);
      const sc = scope(); if (!sc && st.tys.length) st.tys = [];
      let rs = DATA.filter(r => (!fixed.town || r.town === fixed.town) && (!fixed.cat || r.cat === fixed.cat) && (!st.towns.length || st.towns.includes(r.town)) && (!st.cats.length || st.cats.includes(r.cat)) && (!st.web || r.website) && (!st.logo || r.logo !== undefined) && (!st.open || os(r)?.open) && w.every(x => r._s.includes(x)));
      const tl = sc ? (META.types?.[sc] || []) : [];
      const tc = rs.reduce((a, r) => (a[r.ty || 'other'] = (a[r.ty || 'other'] || 0) + 1, a), {});
      const shown = [...tl.filter(([k]) => tc[k] || st.tys.includes(k)).sort((x, y) => (tc[y[0]] || 0) - (tc[x[0]] || 0)), ...(tc.other || st.tys.includes('other') ? [['other', 'Other']] : [])];
      const TOP = 10, cut = !st.tyAll && shown.length > TOP + 2 && !matchMedia('(max-width:760px)').matches;
      const vis = cut ? shown.filter(([k], i) => i < TOP || st.tys.includes(k)) : shown;
      $('[data-types]').innerHTML = sc && shown.length > 2 ? `<span class="tyl">Type</span><button class="chip" type="button" data-ty="" aria-pressed="${!st.tys.length}">All <b>${rs.length.toLocaleString()}</b></button>` + vis.map(([k, l]) => `<button class="chip" type="button" data-ty="${k}" aria-pressed="${st.tys.includes(k)}">${esc(l)} <b>${tc[k] || 0}</b></button>`).join('') + (cut ? `<button class="chip tym" type="button" data-tymore aria-expanded="false">+ ${shown.length - vis.length} more types</button>` : shown.length > TOP + 2 && st.tyAll ? `<button class="chip tym" type="button" data-tymore aria-expanded="true">Fewer types</button>` : '') : '';
      if (st.tys.length) rs = rs.filter(r => st.tys.includes(r.ty || 'other'));
      const score = r => (r.logo !== undefined ? 2 : 0) + (r.hours ? 2 : 0) + (r.website ? 1 : 0) + (r.phone ? 1 : 0) + (r.email ? 1 : 0) + (r.address ? 1 : 0);
      const rel = r => (q && r.name.toLowerCase().startsWith(q) ? 20 : 0) + (q && r.name.toLowerCase().includes(q) ? 10 : 0) + score(r);
      const S = {rel: (a, b) => rel(b) - rel(a) || a.name.localeCompare(b.name), az: (a, b) => a.name.localeCompare(b.name), rich: (a, b) => score(b) - score(a) || a.name.localeCompare(b.name), town: (a, b) => a.town.localeCompare(b.town) || a.name.localeCompare(b.name)}[st.sort];
      rs.sort(S); cur = rs;
      const tyName = k => k === 'other' ? 'Other' : (TYL[sc]?.[k] || k);
      const chips = [...st.towns.map(t => ['town', t, t]), ...st.cats.map(c => ['cat', c, CATMAP[c][1]]), ...st.tys.map(k => ['ty', k, tyName(k)]), ...(st.open ? [['f', 'open', 'Open now']] : []), ...(st.web ? [['f', 'web', 'Has a website']] : []), ...(st.logo ? [['f', 'logo', 'Has a logo']] : [])];
      $('[data-active]').innerHTML = chips.map(([k, v, l]) => `<button class="chip" type="button" aria-pressed="true" data-rm="${k}" data-v="${esc(v)}">${esc(l)} ${svg('x', 14, 2.2)}</button>`).join('') + (chips.length ? `<button class="chip" type="button" data-clear>Clear all</button>` : '') + `<span class="count" aria-live="polite">${rs.length.toLocaleString()} result${rs.length === 1 ? '' : 's'}</span>`;
      $('[data-results]').innerHTML = rs.length ? `<div class="grid${st.view === 'list' ? ' list' : ''}">${rs.slice(0, st.n).map(card).join('')}</div>` : `<div class="empty"><h3>No matches yet</h3><p>Try a shorter word, a different town, or clear the filters.</p></div>`;
      moreBtn();
      if (!opts.noURL) { const p = new URLSearchParams(location.search); st.q ? p.set('q', st.q) : p.delete('q'); if (!CFG.hashMode) history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') ); }
    };
    let io = null, tm;
    $('[data-sort]').value = st.sort;
    $('[data-q]').addEventListener('input', e => { clearTimeout(tm); tm = setTimeout(() => { st.q = e.target.value; st.n = 24; sync(); }, 140); });
    $('[data-sort]').addEventListener('change', e => { st.sort = e.target.value; sync(); });
    side.addEventListener('change', e => { const t = e.target; if (t.dataset.town !== undefined) { st.towns = $$('[data-town]').filter(x => x.checked).map(x => x.dataset.town); } else if (t.dataset.cat !== undefined) { st.cats = $$('[data-cat]').filter(x => x.checked).map(x => x.dataset.cat); } else if (t.dataset.f) { st[t.dataset.f] = t.checked; } st.n = 24; sync(); });
    root.addEventListener('click', e => {
      const v = e.target.closest('[data-view]'); if (v) { st.view = v.dataset.view; store.set('view', st.view); $$('[data-view]').forEach(b => b.setAttribute('aria-pressed', b === v)); sync(); }
      const rm = e.target.closest('[data-rm]'); if (rm) { const k = rm.dataset.rm, val = rm.dataset.v; if (k === 'town') st.towns = st.towns.filter(x => x !== val); if (k === 'cat') st.cats = st.cats.filter(x => x !== val); if (k === 'ty') st.tys = st.tys.filter(x => x !== val); if (k === 'f') st[val] = false; reflect(); sync(); }
      if (e.target.closest('[data-clear]')) { st.towns = []; st.cats = []; st.tys = []; st.open = st.web = st.logo = false; reflect(); sync(); }
      if (e.target.closest('[data-more]')) more();
      if (e.target.closest('[data-tymore]')) { st.tyAll = !st.tyAll; sync(); const t = $('[data-tymore]'); t && t.focus({preventScroll: true}); }
      const ty = e.target.closest('[data-ty]'); if (ty) { const k = ty.dataset.ty; st.tys = !k ? [] : st.tys.includes(k) ? st.tys.filter(x => x !== k) : [...st.tys, k]; st.n = 24; sync(); }
      if (e.target.closest('[data-sheet]')) side.classList.add('sheet');
      if (e.target.closest('[data-sheetclose]')) side.classList.remove('sheet');
    });
    const reflect = () => { $$('[data-town]').forEach(x => x.checked = st.towns.includes(x.dataset.town)); $$('[data-cat]').forEach(x => x.checked = st.cats.includes(x.dataset.cat)); $$('[data-f]').forEach(x => x.checked = !!st[x.dataset.f]); };
    reflect(); sync();
  };
  return {html, after};
}

function business() {
  const r = byId(param());
  if (!r) return {nf: true, html: `<div class="wrap"><div class="empty" style="margin:60px 0"><h3>We could not find that listing</h3><p>It may have moved or closed. <a class="lk" href="${url('directory')}">Search the directory</a></p></div></div>`};
  document.title = `${r.name} | ${r.town} | ${COUNTY.brand}`;
  const cat = CATMAP[r.cat]; const tel = r.phone ? r.phone.replace(/\D/g, '') : '';
  const map = r.address ? 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(r.name + ', ' + r.address + ', CA') : '';
  const host = r.website ? r.website.replace(/^https?:\/\/(www\.)?/, '').replace(/\/.*$/, '') : '';
  const o = openState(r); const {d} = nowPT();
  const DN = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  const hrs = r.hz ? `<table class="hrs">${[1,2,3,4,5,6,0].map(i => `<tr class="${i === d ? 'today' : ''}"><td>${DN[i]}</td><td>${r.hz[i] && r.hz[i].length ? r.hz[i].map(([a, b]) => fmtMin(a) + ' to ' + fmtMin(b)).join(', ') : 'Closed'}</td></tr>`).join('')}</table>` : r.hours ? `<p>${esc(r.hours)}</p>` : `<p class="muted">Hours are not published yet. Call ahead to confirm.</p>`;
  const near = DATA.filter(x => x.id !== r.id && x.town === r.town && r.town !== 'Countywide').sort((a, b) => (b.cat === r.cat) - (a.cat === r.cat) || (b.logo !== undefined) - (a.logo !== undefined)).slice(0, 8);
  const sim = DATA.filter(x => x.id !== r.id && x.cat === r.cat && x.town !== r.town).sort((a, b) => (b.logo !== undefined) - (a.logo !== undefined)).slice(0, 8);
  const about = (r.about || r.intro || '').replace(/([a-z])\.(?=[A-Z])/g, '$1. ').split(/(?<=[.!?])\s+(?=[A-Z])/).reduce((a, s) => { const l = a[a.length - 1]; if (l && l.length < 220) a[a.length - 1] = l + ' ' + s; else a.push(s); return a; }, []);
  const html = `${pageHero({photo: townPhoto(r.town), room: true, crumbs: [[url('home'), 'Home'], [url('category', r.cat), cat[1]], [url('town', r.town), r.town]], kick: esc(cat[1]), title: esc(r.name), sub: esc(r.intro), meta: `<span>${svg('pin', 15)} ${esc(r.town === 'Countywide' ? 'Serving all of ' + COUNTY.name : r.town)}</span>${o ? openBadge(r) : ''}`})}
    <div class="wrap bwrap"><div class="bcard">${logo(r, 'xl')}<div class="acts">${tel ? `<a class="btn pri" href="tel:+1${tel}">${svg('phone', 18)} Call ${esc(r.phone)}</a>` : ''}${r.website ? `<a class="btn" href="${esc(r.website)}" target="_blank" rel="noopener">${svg('web', 18)} Website</a>` : ''}${map ? `<a class="btn" href="${esc(map)}" target="_blank" rel="noopener">${svg('pin', 18)} Directions</a>` : ''}
        <button class="btn" type="button" data-share>${svg('share', 18)} Share</button><button class="btn" type="button" data-save="${esc(r.id)}" aria-pressed="${saved().includes(r.id)}">${svg('heart', 18)} <span data-savelabel>${saved().includes(r.id) ? 'Saved' : 'Save'}</span></button></div></div></div>
    <div class="wrap blay"><div>
      ${r.tc ? `<section class="panel tcp" role="note"><h2>Call before you go</h2><p>Some online listings show ${esc(r.name)} as temporarily closed. That information is often out of date and may not be accurate, so please call the business directly to check before you visit.</p></section>` : ''}
      <section class="panel about"><h2>About <em>${esc(r.name.split(/\s+/).slice(0, 3).join(' '))}</em></h2>${about.map(p => `<p>${esc(p)}</p>`).join('')}</section>
      <section class="panel"><h2>Hours${o ? ' &middot; <span class="muted" style="font:500 15px Inter,sans-serif">' + esc(o.label) + '</span>' : ''}</h2>${hrs}<p class="note">Hours change with the seasons. Please call ahead to confirm.</p></section>
    </div><aside class="sticky"><section class="panel"><h2>Contact</h2><dl class="kv">
        ${r.address ? `<dt>${svg('pin', 20)}</dt><dd><span class="lb">Address</span><a href="${esc(map)}" target="_blank" rel="noopener">${esc(r.address)}</a></dd>` : `<dt>${svg('pin', 20)}</dt><dd><span class="lb">Area</span>${esc(r.town === 'Countywide' ? 'Serves all of ' + COUNTY.name : r.town)}</dd>`}
        ${r.phone ? `<dt>${svg('phone', 20)}</dt><dd><span class="lb">Phone</span><a href="tel:+1${tel}">${esc(r.phone)}</a></dd>` : ''}
        ${r.email ? `<dt>${svg('mail', 20)}</dt><dd><span class="lb">Email</span><a href="mailto:${esc(r.email)}">${esc(r.email)}</a></dd>` : ''}
        ${r.website ? `<dt>${svg('web', 20)}</dt><dd><span class="lb">Website</span><a href="${esc(r.website)}" target="_blank" rel="noopener">${esc(host)}</a></dd>` : ''}
        ${r.facebook ? `<dt>${svg('fb', 20)}</dt><dd><span class="lb">Facebook</span><a href="${esc(r.facebook)}" target="_blank" rel="noopener">@${esc(r.facebook.replace(/^https?:\/\/(www\.)?facebook\.com\//, '').replace(/\/$/, ''))}</a></dd>` : ''}
        ${r.instagram ? `<dt>${svg('ig', 20)}</dt><dd><span class="lb">Instagram</span><a href="${esc(r.instagram)}" target="_blank" rel="noopener">@${esc(r.instagram.replace(/^https?:\/\/(www\.)?instagram\.com\//, '').replace(/\/$/, ''))}</a></dd>` : ''}
      </dl></section>
      ${r.town !== 'Countywide' && MAPS[CFG.county].st[r.town] ? `<section class="panel"><h2>Where it is</h2>${lineMap(r.town, true)}</section>` : ''}
      <section class="panel"><h2>Is this your business?</h2><p class="muted">Update hours, add photos or a logo, or fix details. Listings are free.</p><a class="btn sm" style="margin-top:12px" href="${url('about')}#add">Update this listing</a></section>
    </aside></div>
    ${near.length ? `<section class="sec alt"><div class="wrap"><div class="sh2"><h2>More in <em>${esc(r.town)}</em></h2><a class="lk" href="${url('town', r.town)}">All of ${esc(r.town)} ${svg('arrow', 16, 2)}</a></div><div class="rail">${near.map(card).join('')}</div></div></section>` : ''}
    ${sim.length ? `<section class="sec"><div class="wrap"><div class="sh2"><h2>Similar <em>${esc(cat[1].toLowerCase())}</em></h2><a class="lk" href="${url('category', r.cat)}">See all ${svg('arrow', 16, 2)}</a></div><div class="rail">${sim.map(card).join('')}</div></div></section>` : ''}`;
  return {html, biz: r};
}

function towns() {
  const ts = townsList();
  return `${pageHero({photo: PH.towns_, crumbs: [[url('home'), 'Home'], ['', 'Towns']], kick: 'Town by town', title: `The towns of <em>${esc(COUNTY.short)}</em>`, sub: 'From Gold Rush main streets to high-country crossroads. Pick a town to see everything that is there.'})}
   <section class="sec tight"><div class="wrap"><div class="tgrid">${ts.map(([t, n], i) => `<a class="pc" href="${url('town', t)}" data-rv style="--d:${(i % 4) * 70}ms">${img(townPhoto(t), t)}<span class="no">${String(i + 1).padStart(2, '0')}</span><div class="tx"><h3>${esc(t)}</h3><div class="ct"><span>${n} listings</span>${svg('arrow', 18, 1.6)}</div></div></a>`).join('')}</div></div></section>
   <section class="sec night grain"><div class="wrap mapwrap"><div data-rv><span class="kick">Getting around</span><h2>${COUNTY.road}</h2><p>${esc(COUNTY.roadP)}</p><div style="margin-top:28px">${legend()}</div></div><div data-rv>${lineMap()}</div></div></section>${nextDoor('Towns next door')}`;
}
function town() {
  const t = param(); const ts = Object.fromEntries(townsList());
  const real = Object.keys(ts).find(x => slug(x) === slug(t)) || t;
  if (!ts[real]) return {nf: true, html: `<div class="wrap"><div class="empty" style="margin:60px 0"><h3>Town not found</h3><p><a class="lk" href="${url('towns')}">See all towns</a></p></div></div>`};
  document.title = `${real} businesses | ${COUNTY.brand}`;
  const ev = upcomingEvents().filter(e => e.town === real).slice(0, 6);
  const cs = CATS.map(c => [c, DATA.filter(r => r.town === real && r.cat === c[0]).length]).filter(x => x[1]).sort((a, b) => b[1] - a[1]).slice(0, 3);
  const head = `${pageHero({photo: townPhoto(real), crumbs: [[url('home'), 'Home'], [url('towns'), 'Towns'], ['', real]], kick: real === 'Countywide' ? 'Serving the whole county' : esc(COUNTY.name), title: real === 'Countywide' ? 'County<em>wide</em>' : esc(real), sub: real === 'Countywide' ? 'Businesses that serve all of ' + esc(COUNTY.name) + ' or travel to their customers.' : '',
      meta: `<span><b>${ts[real]}</b>listings</span>${cs.map(([c, n]) => `<span><b>${n}</b>${esc(c[1].split(/[,&]/)[0].trim().toLowerCase())}</span>`).join('')}${ev.length ? `<span><b>${ev.length}</b>upcoming events</span>` : ''}`})}
    ${ev.length ? `<section class="sec tight alt"><div class="wrap"><div class="sh2" style="margin-bottom:24px"><div><span class="kick">Coming up</span><h2 style="font-size:clamp(32px,3.6vw,52px)">Events in <em>${esc(real)}</em></h2></div><a class="lk" href="${url('events')}">Full calendar ${svg('arrow', 16, 2)}</a></div><div class="rail">${ev.map(eventCard).join('')}</div></div></section>` : ''}`;
  return directory({fixed: {town: real}, head, noURL: true});
}
function categories() {
  const cs = CATS.map(c => [...c, catCount(c[0])]).filter(c => c[3]).sort((a, b) => b[3] - a[3]);
  return `${pageHero({photo: PH.cats_, crumbs: [[url('home'), 'Home'], ['', 'Categories']], kick: 'Browse by category', title: 'Eat, drink, stay &amp; <em>explore</em>', sub: 'Every listing sits in one plain-language category, from tasting rooms to tree service.'})}
   <section class="sec tight"><div class="wrap"><div class="mosaic">${cs.map((c, i) => `<a class="mt ph${i % 3 ? ' t' : ''}" href="${url('category', c[0])}" data-rv style="--d:${(i % 3) * 70}ms">${img(catPhoto(c[0]), '')}<span class="ic">${svg(c[0], 22)}</span><span class="ct">${c[3]}</span><h3>${esc(c[1])}</h3><p>${esc(c[2])}</p></a>`).join('')}</div></div></section>`;
}
function category() {
  const k = param(); const c = CATMAP[k];
  if (!c) return {nf: true, html: `<div class="wrap"><div class="empty" style="margin:60px 0"><h3>Category not found</h3><p><a class="lk" href="${url('categories')}">See all categories</a></p></div></div>`};
  document.title = `${c[1]} in ${COUNTY.name} | ${COUNTY.brand}`;
  const parts = c[1].split(' & '); const tt = parts.length > 1 ? esc(parts[0]) + ' &amp; <em>' + esc(parts.slice(1).join(' & ')) + '</em>' : '<em>' + esc(c[1]) + '</em>';
  const head = pageHero({photo: catPhoto(k), crumbs: [[url('home'), 'Home'], [url('categories'), 'Categories'], ['', c[1]]], kick: esc(COUNTY.name), title: tt, sub: esc(c[2]) + ' across ' + esc(COUNTY.name) + '.', meta: `<span><b>${catCount(k)}</b>listings</span><span><b>${new Set(DATA.filter(r => r.cat === k).map(r => r.town)).size}</b>towns</span>`});
  return directory({fixed: {cat: k}, head, noURL: true});
}

/* events */
const pd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
function upcomingEvents() { const t = todayPT(); return EVENTS.filter(e => (e.end || e.date) >= t).sort((a, b) => a.date.localeCompare(b.date)); }
function gcal(e) {
  const d = e.date.replace(/-/g, ''); const end = e.end ? pd(e.end) : pd(e.date); end.setDate(end.getDate() + 1);
  const ed = end.toISOString().slice(0, 10).replace(/-/g, '');
  return 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(e.title) + '&dates=' + d + '/' + ed + '&details=' + encodeURIComponent((e.time ? e.time + '. ' : '') + (e.blurb || '') + ' ' + (e.url || '')) + '&location=' + encodeURIComponent(e.venue + ', ' + e.town + ', CA');
}
const evHref = e => `${url('events')}${CFG.hashMode ? '#' : '?id='}${encodeURIComponent(e.date + '-' + slug(e.title))}`;
const showDate = e => { const t = todayPT(); return e.date < t ? pd(t) : pd(e.date); };
function eventCard(e) { const d = pd(e.date); const t = todayPT(); const show = e.date < t ? pd(t) : d;
  return `<a class="ecard" href="${url('events')}${CFG.hashMode ? '#' : '?id='}${encodeURIComponent(e.date + '-' + slug(e.title))}"><span class="dt"><b>${show.getDate()}</b>${show.toLocaleString('en-US', {month: 'short'})}${e.end && e.end > e.date ? ' <span class="muted" style="font-weight:500">to ' + pd(e.end).toLocaleString('en-US', {month: 'short', day: 'numeric'}) + '</span>' : ''}</span><h3>${esc(e.title)}</h3><span class="muted" style="font-size:14px">${esc(e.time || '')}</span><p>${svg('pin', 14)} ${esc(e.venue)}, ${esc(e.town)}</p></a>`; }
function events() {
  const t = todayPT(); const [ty, tm] = t.split('-').map(Number);
  let cur = new Date(ty, tm - 1, 1); let townF = ''; const openDays = new Set();
  const towns = [...new Set(EVENTS.map(e => e.town))].sort();
  const html = `${pageHero({photo: PH.ev_, crumbs: [[url('home'), 'Home'], ['', 'Events']], kick: 'Updated every morning', title: `What's on in <em>${esc(COUNTY.short)}</em>`, sub: 'Concerts, winery dinners, theater, markets and holiday traditions, pulled daily from local event calendars.', meta: `<span><b>${upcomingEvents().length}</b>upcoming events</span>`})}
    <div class="wrap" style="padding-top:clamp(40px,5vw,70px);padding-bottom:100px"><div class="calbar"><h2 data-mt></h2><select class="sel" data-et aria-label="Filter by town"><option value="">All towns</option>${towns.map(x => `<option>${esc(x)}</option>`).join('')}</select><button class="ibtn" type="button" data-pm aria-label="Previous month">${svg('chevl', 18)}</button><button class="btn sm" type="button" data-tm>Today</button><button class="ibtn" type="button" data-nm aria-label="Next month">${svg('chev', 18)}</button><button class="btn sm pri" type="button" data-goadd>${svg('plus', 16, 2.2)} Add your event</button></div>
    <div class="cal" data-cal></div><p class="nbev">Also happening next door: ${NET.filter(n => n[0] !== CFG.county).map(([k, n]) => `<a class="lk" href="${CFG.net[k]}${CFG.hashMode ? '' : 'events'}">${n} events ${svg('arrow', 14, 2)}</a>`).join(' ')}</p><h2 style="font-size:26px;margin-top:40px" data-agh>Agenda</h2><div class="agenda" data-ag></div><p class="note">Dates and times come from each organizer's public listing. Please confirm with the venue before you go.</p></div>
    <section class="sec alt" id="addevent" aria-labelledby="aeh"><div class="wrap alay" style="padding-top:0;padding-bottom:0">
      <div class="prose"><span class="kick">Free, always</span><h2 id="aeh" style="font-size:clamp(36px,4.4vw,60px);margin:14px 0 20px">Hosting something in <em>${esc(COUNTY.short)}</em>?</h2>
        <p>Put it on the calendar. Concerts, fundraisers, markets, classes, church dinners, club meetings that welcome the public: if it is happening in ${esc(COUNTY.name)} and anyone can come, we want it here.</p>
        <ol class="aesteps"><li><span><b>Tell us about it.</b> The form takes about two minutes. Recurring events only need to be sent once.</span></li><li><span><b>We check it.</b> A real person looks at every submission before it goes live.</span></li><li><span><b>It goes on the calendar.</b> Usually within a day, and the best ones land in the Monday ${esc(COUNTY.brand)} Weekly too.</span></li></ol>
        <p class="muted" style="font-size:15px">Already posted it on Facebook? Paste that link in the form and we will take it from there.</p></div>
      <section class="panel" aria-label="Add your event"><h2>Add your <em>event</em></h2><form class="form" data-evform novalidate>
        <fieldset class="seg"><legend>How often does it happen?</legend>${['One time', 'Weekly', 'Monthly', 'Several dates'].map((o, i) => `<label><input type="radio" name="repeat" value="${o}"${i ? '' : ' checked'}> ${o}</label>`).join('')}</fieldset>
        <label>Event name<input name="event_title" required maxlength="120"></label>
        <div class="row2"><label>Date<input name="event_date" type="date" required min="${t}"></label><label>End date (multi-day)<input name="event_end" type="date" min="${t}"></label></div>
        <div class="row2"><label>Time<input name="event_time" placeholder="7:00 pm to 9:00 pm"></label><label>Cost<input name="cost" placeholder="Free, $20, $10 kids"></label></div>
        <div class="row2"><label>Venue<input name="venue" placeholder="Hall, park, winery..."></label><label>Town<input name="event_town" list="gcdevtowns"></label></div>
        <datalist id="gcdevtowns">${townsList().map(x => `<option value="${esc(x[0])}">`).join('')}</datalist>
        <label>Street address<input name="address" autocomplete="off"></label>
        <label>Link<input name="event_link" type="url" placeholder="Tickets, website or Facebook event (https://...)"></label>
        <label>What should people know?<textarea name="details" rows="4" placeholder="What it is, who it's for, anything to bring. For several dates, list them here."></textarea></label>
        <h3 class="fsub">Who should we contact with questions?</h3>
        <div class="row2"><label>Your name<input name="first_name" required autocomplete="name"></label><label>Your email<input name="email" type="email" required autocomplete="email"></label></div>
        <label>Your phone<input name="phone" type="tel" autocomplete="tel" placeholder="Optional"></label>
        <button class="btn pri" type="submit">Send my event ${svg('arrow', 16, 2)}</button>
        <p class="note" data-evok role="status" aria-live="polite">Your contact details are only used to ask about the event. They are never published.</p></form></section>
    </div></section>`;
  const after = () => {
    const ef = $('[data-evform]'), eok = $('[data-evok]');
    $('[data-goadd]').onclick = () => { $('#addevent').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); setTimeout(() => ef.elements.event_title.focus({preventScroll: true}), 450); };
    ef.addEventListener('submit', async e => { e.preventDefault();
      const need = ['event_title', 'event_date', 'first_name', 'email'].map(n => ef.elements[n]);
      need.forEach(x => x.toggleAttribute('aria-invalid', !x.value.trim() || !x.checkValidity()));
      const bad = need.find(x => x.hasAttribute('aria-invalid'));
      if (bad) { eok.textContent = 'Please add the event name, its date, your name and a valid email.'; eok.classList.add('err'); bad.focus(); return; }
      const d = Object.fromEntries(new FormData(ef).entries());
      if (d.event_end && d.event_end < d.event_date) d.event_end = '';
      const btn = ef.querySelector('button[type=submit]'); btn.disabled = true; const res = await sendLead('event', d).catch(() => 'err'); btn.disabled = false;
      eok.classList.toggle('err', res === 'err');
      eok.textContent = res === 'err' ? 'Something went wrong. Please email the details to ' + CFG.contact + '.' : res === 'mail' ? 'Opening your email app with the details filled in.' : 'Thank you! ' + d.event_title + ' is on its way. We check every event and usually post it within a day.' + (res === 'preview' ? ' (Preview mode)' : '');
      if (res !== 'err' && res !== 'mail') { ef.reset(); eok.setAttribute('tabindex', '-1'); eok.focus(); } });
    const draw = () => {
      const y = cur.getFullYear(), m = cur.getMonth(); const ev = EVENTS.filter(e => !townF || e.town === townF);
      $('[data-mt]').textContent = cur.toLocaleString('en-US', {month: 'long', year: 'numeric'});
      const first = new Date(y, m, 1); const start = new Date(y, m, 1 - first.getDay());
      let h = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].map(d => `<div class="dh">${d}</div>`).join('');
      for (let i = 0; i < 42; i++) { const d = new Date(start); d.setDate(start.getDate() + i); const ds = d.toLocaleDateString('en-CA');
        if (i >= 35 && d.getMonth() !== m) break;
        const span = e => (pd(e.end || e.date) - pd(e.date)) / 864e5;
        const firstVis = start.toLocaleDateString('en-CA');
        const es = ev.filter(e => e.date <= ds && (e.end || e.date) >= ds && (span(e) <= 3 || e.date === ds || (ds === firstVis && e.date < ds) || d.getDate() === 1 && e.date < ds)).sort((a, b) => span(a) - span(b));
        h += `<div class="d${d.getMonth() !== m ? ' out' : ''}${ds === t ? ' td' : ''}"><span class="num">${d.getDate()}</span>${es.slice(0, openDays.has(ds) ? es.length : 3).map(e => `<button class="ev${(e.end || e.date) < t ? ' past' : ''}${span(e) > 3 ? ' run' : ''}" type="button" data-jump="${esc(e.date + '-' + slug(e.title))}" title="${esc(e.title)}${span(e) > 3 ? ' (runs through ' + pd(e.end).toLocaleString('en-US', {month: 'short', day: 'numeric'}) + ')' : ''}">${esc(e.title)}${span(e) > 3 ? ' &rarr;' : ''}</button>`).join('')}${es.length > 3 ? `<button class="more" type="button" data-more="${ds}" aria-expanded="${openDays.has(ds)}">${openDays.has(ds) ? 'Show less' : `+${es.length - 3} more`}</button>` : ''}</div>`; }
      $('[data-cal]').innerHTML = h;
      const ms = `${y}-${String(m + 1).padStart(2, '0')}`;
      const list = ev.filter(e => e.date.slice(0, 7) <= ms && (e.end || e.date).slice(0, 7) >= ms).sort((a, b) => a.date.localeCompare(b.date));
      $('[data-agh]').textContent = `${cur.toLocaleString('en-US', {month: 'long'})} agenda`;
      $('[data-ag]').innerHTML = list.map(e => { const d = pd(e.date); const past = (e.end || e.date) < t;
        return `<article class="ag${past ? ' past' : ''}" id="ev-${esc(e.date + '-' + slug(e.title))}"><div class="dt"><b>${d.getDate()}</b><span>${d.toLocaleString('en-US', {month: 'short'})}</span></div><div><h3>${esc(e.title)}</h3><div class="wh">${esc(e.time || '')}${e.end && e.end > e.date ? ' &middot; through ' + pd(e.end).toLocaleString('en-US', {month: 'short', day: 'numeric'}) : ''} &middot; ${esc(e.venue)}, ${esc(e.town)}</div>${e.blurb ? `<p>${esc(e.blurb)}</p>` : ''}</div>
          <div class="ea">${!past ? `<a class="btn sm" href="${esc(gcal(e))}" target="_blank" rel="noopener">${svg('cal', 16)} Add to calendar</a>` : ''}${e.url ? `<a class="btn sm" href="${esc(e.url)}" target="_blank" rel="noopener">Details</a>` : ''}</div></article>`; }).join('') || `<div class="empty"><h3>Nothing listed for this month yet</h3><p>New events are added daily.</p></div>`;
    };
    $('[data-pm]').onclick = () => { cur = new Date(cur.getFullYear(), cur.getMonth() - 1, 1); draw(); };
    $('[data-nm]').onclick = () => { cur = new Date(cur.getFullYear(), cur.getMonth() + 1, 1); draw(); };
    $('[data-tm]').onclick = () => { cur = new Date(ty, tm - 1, 1); draw(); };
    $('[data-et]').onchange = e => { townF = e.target.value; draw(); };
    root.addEventListener('click', e => { const mo = e.target.closest('[data-more]'); if (mo) { const k = mo.dataset.more; openDays.has(k) ? openDays.delete(k) : openDays.add(k); draw(); const b = $(`[data-more="${k}"]`); b && b.focus(); return; } const j = e.target.closest('[data-jump]'); if (j) { const el = document.getElementById('ev-' + j.dataset.jump); el && el.scrollIntoView({behavior: 'smooth', block: 'center'}); } });
    const p = param(); if (p && /^\d{4}-\d{2}/.test(p)) cur = new Date(+p.slice(0, 4), +p.slice(5, 7) - 1, 1);
    draw();
    if (p) setTimeout(() => { const el = document.getElementById('ev-' + p); el && el.scrollIntoView({block: 'center'}); }, 50);
  };
  return {html, after};
}

/* newsletter + advertising */
const NLNAME = () => `${COUNTY.brand} Weekly`;
function signupForm(src, big) {
  const done = store.get('subscribed', false);
  return `<form class="nlf${big ? ' big' : ''}" data-signup="${esc(src)}"${done ? ' data-done' : ''}><label class="sr" for="nf-${esc(src)}">First name</label><input id="nf-${esc(src)}" name="first_name" autocomplete="given-name" placeholder="First name"><label class="sr" for="ne-${esc(src)}">Email address</label><input id="ne-${esc(src)}" name="email" type="email" required autocomplete="email" placeholder="Email address"><button class="btn acc" type="submit">Subscribe ${svg('arrow', 16, 2)}</button>
    <p class="nlok" role="status">${svg('mail', 18)} <span>You're on the list. Watch for the ${esc(NLNAME())} on Monday morning.</span></p></form>`;
}
function signupBand() {
  return `<section class="nlb" aria-label="Newsletter sign-up"><div class="wrap"><div class="nlt"><span class="nlic">${svg('mail', 22)}</span><div><span class="kick">Free every Monday</span><h2>The <em>${esc(COUNTY.short)} Local</em> Weekly</h2><p>One local business in the spotlight plus every event happening this week.</p></div></div>${signupForm(CFG.page)}</div></section>`;
}
async function sendLead(kind, data) {
  const ep = kind === 'advertise' ? (CFG.inquiry || CFG.signup) : CFG.signup;
  const body = {...data, county: COUNTY.name, site: COUNTY.brand, page: CFG.page, type: kind, tags: kind === 'advertise' ? `advertiser,advertiser-${CFG.county}` : kind === 'listing' ? `listing-request,listing-${CFG.county}` : kind === 'spotlight' ? `spotlight-nomination,spotlight-${CFG.county}` : kind === 'event' ? `event-submission,event-${CFG.county}` : `newsletter,newsletter-${CFG.county}`, submitted: new Date().toISOString()};
  if (ep) { await fetch(ep, {method: 'POST', mode: 'no-cors', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body: new URLSearchParams(body).toString()}); return 'sent'; }
  if (CFG.hashMode) return 'preview';
  location.href = `mailto:${CFG.contact}?subject=${encodeURIComponent((kind === 'advertise' ? 'Advertising: ' : kind === 'listing' ? 'Listing request: ' : kind === 'spotlight' ? 'Local of the month nomination: ' : kind === 'event' ? 'Event submission: ' : 'Newsletter sign-up: ') + (data.business || data.event_title || data.email || '') + ' (' + COUNTY.short + ')')}&body=${encodeURIComponent(Object.entries(body).map(([k, v]) => k + ': ' + v).join('\n'))}`;
  return 'mail';
}
function thisWeek() {
  const t = pd(todayPT()); const dow = (t.getDay() + 6) % 7; const mon = new Date(t); mon.setDate(t.getDate() - dow + (dow >= 5 ? 7 : 0));
  const sun = new Date(mon); sun.setDate(mon.getDate() + 6); const iso = d => d.toLocaleDateString('en-CA');
  const s = iso(mon), en = iso(sun); const me = new Date(sun.getFullYear(), sun.getMonth() + 1 + (sun.getDate() > 24 ? 1 : 0), 0);
  const inR = (a, b) => EVENTS.filter(e => e.date <= b && (e.end || e.date) >= a).sort((x, y) => x.date.localeCompare(y.date) || x.title.localeCompare(y.title));
  return {mon, sun, wk: inR(s, en), later: inR(iso(new Date(sun.getTime() + 864e5)), iso(me)).filter(e => e.date > en).slice(0, 12)};
}
function newsletter() {
  const {mon, sun, wk, later} = thisWeek();
  const cur = SPOT.find(h => h.week === mon.toLocaleDateString('en-CA')) || SPOT[0];
  const r = cur && byId(cur.id); const past = SPOT.filter(h => h !== cur).map(h => byId(h.id)).filter(Boolean).slice(0, 8);
  const fd = d => d.toLocaleString('en-US', {month: 'long', day: 'numeric'});
  const evRow = e => { const d = pd(e.date) < mon ? mon : pd(e.date); return `<a class="evi" href="${evHref(e)}"><div class="d">${d.getDate()}<small>${esc(d.toLocaleString('en-US', {weekday: 'short'}))}</small></div><div><h3>${esc(e.title)}</h3><p>${esc([e.time, e.venue !== 'See details' ? e.venue : '', e.town].filter(Boolean).join(' · '))}</p></div>${svg('arrow', 20, 1.6)}</a>`; };
  const html = `${pageHero({photo: PH.events, crumbs: [[url('home'), 'Home'], ['', 'Newsletter']], kick: 'Free every Monday morning', title: `The <em>${esc(COUNTY.short)} Local</em> Weekly`, sub: `One local business in the spotlight, plus every event happening in ${esc(COUNTY.name)} this week and the rest of the month. Free, and one click to unsubscribe.`})}
    <section class="sec tight"><div class="wrap"><div class="nlcard" data-rv><div><span class="kick">Join your neighbors</span><h2>Get it in your <em>inbox</em></h2><p>Short, local and useful. No spam, ever. We never share your address.</p></div>${signupForm('newsletter', true)}</div></div></section>
    ${r ? `<section class="sec night grain">${sparks(16)}<div class="wrap"><div class="sh2" data-rv><div><span class="kick">This week's issue &middot; ${esc(fd(mon))} to ${esc(fd(sun))}</span><h2>Business <em>Spotlight</em></h2></div></div>
      <div class="spot" data-rv>${img(townPhoto(r.town), r.town)}<div class="sb">${logo(r, 'xl')}<span class="cattag">${esc(CATMAP[r.cat][1])} &middot; ${esc(r.town)}</span><h3>${esc(r.name)}</h3>${cur.note ? `<p class="qt">${esc(cur.note)}</p>` : ''}<p>${esc((r.about || r.intro || '').replace(/([a-z])\.(?=[A-Z])/g, '$1. ').slice(0, 420))}${(r.about || '').length > 420 ? '...' : ''}</p>
        <div class="acts"><a class="btn acc" href="${url('business', r.id)}">See the listing ${svg('arrow', 16, 2)}</a>${r.phone ? `<a class="btn ghost" href="tel:+1${r.phone.replace(/\D/g, '')}">${svg('phone', 16)} ${esc(r.phone)}</a>` : ''}</div></div></div></div></section>` : ''}
    <section class="sec"><div class="wrap"><div class="nlev">
      <div data-rv><span class="kick">In this issue</span><h2>This week: <em>${wk.length}</em> things to do</h2><div class="evl lt">${wk.map(evRow).join('') || '<p class="muted">A quiet week. The calendar has what is coming up.</p>'}</div></div>
      <div data-rv style="--d:120ms"><span class="kick">Also in this issue</span><h2>Later this <em>month</em></h2><div class="evl lt">${later.map(evRow).join('') || '<p class="muted">More events are added every morning.</p>'}</div><a class="lk" style="margin-top:26px" href="${url('events')}">Full events calendar ${svg('arrow', 16, 2)}</a></div></div></div></section>
    ${past.length ? `<section class="sec alt"><div class="wrap"><div class="sh2" data-rv><div><span class="kick">The archive</span><h2>Past <em>spotlights</em></h2></div></div><div class="rail">${past.map(card).join('')}</div></div></section>` : ''}
    <section class="cta grain" data-par>${img(PH.cta, '', 2000)}<div class="wrap" data-rv><span class="kick">For local businesses</span><h2>Want to be <em>next</em>?</h2><p>Spotlights are free while the newsletter grows. Tell us about your business and we will add you to the line-up.</p><a class="btn acc" href="${url('advertise')}">Get featured ${svg('arrow', 18, 2)}</a></div></section>`;
  return {html};
}
function advertise() {
  const t = todayPT(); const nEv = upcomingEvents().length; const towns = townsList().filter(x => x[0] !== 'Countywide').length;
  const offers = [
    ['mail', 'Business Spotlight', 'Free during launch', 'Your business leads the weekly newsletter: a written feature, your photo or logo, contact details and a link to your listing, sent to every subscriber.', ['Featured in the Monday email', 'Highlighted on the Newsletter page', 'Kept in the spotlight archive'], true],
    ['grid', 'Featured Listing', 'Coming soon', 'Appear first in your category and town, with a highlighted card and a photo gallery on your listing page.', ['Top of your category', 'Photo gallery', 'Priority in search'], false],
    ['cal', 'Event Promotion', 'Coming soon', 'Put your event at the top of the calendar and in the newsletter for the week it happens.', ['Pinned on the events page', 'Included in the newsletter', 'Shown on your town page'], false],
    ['heart', 'Newsletter Sponsor', 'Coming soon', 'Present an entire issue with your logo, a short message and a link at the top of the email.', ['Logo at the top of the issue', 'Short sponsor message', 'Link to your site'], false]];
  const html = `${pageHero({photo: PH.cta, crumbs: [[url('home'), 'Home'], ['', 'Advertise']], kick: 'For local businesses', title: `Get your business <em>seen</em>`, sub: `${esc(COUNTY.brand)} is where locals and visitors look for what to do in ${esc(COUNTY.name)}. Every listing is free. Spotlights in the weekly newsletter are free while we grow.`,
      meta: `<span><b>${DATA.length}</b>listings</span><span><b>${towns}</b>towns</span><span><b>${nEv}</b>upcoming events</span>`})}
    <section class="sec"><div class="wrap"><div class="sh2" data-rv><div><span class="kick">Ways to be featured</span><h2>Start free. <em>Grow</em> with us.</h2><p>We are building the audience first, so the Business Spotlight costs nothing right now. Paid options will come later, and early partners hear about them first.</p></div></div>
      <div class="offers">${offers.map(([ic, h, tag, p, li, on], i) => `<article class="offer${on ? ' on' : ''}" data-rv style="--d:${i * 80}ms"><span class="ic">${svg(ic, 22)}</span><span class="tag">${tag}</span><h3>${h}</h3><p>${p}</p><ul>${li.map(x => `<li>${svg('arrow', 14, 2)}${x}</li>`).join('')}</ul>${on ? `<a class="btn acc" href="#apply">Apply for a spotlight</a>` : `<a class="btn" href="#apply">Ask to be notified</a>`}</article>`).join('')}</div></div></section>
    <section class="sec night grain">${sparks(14)}<div class="wrap"><div class="sh2" data-rv><div><span class="kick">How the spotlight works</span><h2>Three steps to the <em>inbox</em></h2></div></div>
      <div class="steps">${[['Tell us about you', 'Send the form below with what makes your business worth a visit. Photos are welcome.'], ['We write it up', 'We draft a short, friendly feature and check the details with you before it runs.'], ['Monday morning', 'Your spotlight goes out to every subscriber and stays on the site in the spotlight archive.']].map(([h, p], i) => `<div data-rv style="--d:${i * 100}ms"><b>0${i + 1}</b><h3>${h}</h3><p>${p}</p></div>`).join('')}</div></div></section>
    <section class="sec" id="apply"><div class="wrap alay" style="padding-top:0;padding-bottom:0">
      <div class="prose" data-rv><p>Tell us about your business and what you would like to be featured for. We will reply within a few days.</p><p>Every listing on ${esc(COUNTY.brand)} stays free. Advertising never changes the order of search results unless it is clearly marked as featured.</p>
        <h2>Questions</h2><details class="faq"><summary>Is the spotlight really free?</summary><p>Yes. While the newsletter is growing, Business Spotlights cost nothing. If that changes, we will tell you well before, and there is never any obligation.</p></details>
        <details class="faq"><summary>Who reads the newsletter?</summary><p>Locals and visitors who signed up on this site to hear about businesses and events in ${esc(COUNTY.name)}.</p></details>
        <details class="faq"><summary>Do I need to be listed already?</summary><p>No. If you are not in the directory yet, we will add your listing at the same time.</p></details></div>
      <section class="panel" data-rv><h2>Apply for a <em>spotlight</em></h2><form class="form" data-inquiry>
        <label>Business name<input name="business" required autocomplete="organization"></label>
        <div class="row2"><label>Your name<input name="first_name" required autocomplete="name"></label><label>Town<input name="town" list="gcdtowns2"></label></div>
        <datalist id="gcdtowns2">${townsList().map(x => `<option value="${esc(x[0])}">`).join('')}</datalist>
        <div class="row2"><label>Email<input name="email" type="email" required autocomplete="email"></label><label>Phone<input name="phone" type="tel" autocomplete="tel"></label></div>
        <label>Website<input name="website" type="url" placeholder="https://"></label>
        <fieldset class="ckg"><legend>Interested in</legend>${offers.map(o => `<label class="ck"><input type="checkbox" name="interest" value="${o[1]}"${o[5] ? ' checked' : ''}><span>${o[1]}</span></label>`).join('')}</fieldset>
        <label>What should people know about your business?<textarea name="message"></textarea></label>
        <button class="btn pri" type="submit">Send application ${svg('arrow', 16, 2)}</button><p class="note" data-inqok hidden></p></form></section></div></section>`;
  const after = () => { const f = $('[data-inquiry]'); f.addEventListener('submit', async e => { e.preventDefault(); const fd = new FormData(f); const d = Object.fromEntries(fd.entries()); d.interest = fd.getAll('interest').join(', ');
    const b = f.querySelector('button[type=submit]'); b.disabled = true; const res = await sendLead('advertise', d).catch(() => 'err'); b.disabled = false;
    const ok = $('[data-inqok]'); ok.hidden = false; ok.textContent = res === 'err' ? 'Something went wrong. Please email ' + CFG.contact + '.' : res === 'mail' ? 'Opening your email app with the details filled in.' : 'Thank you. We will be in touch within a few days.' + (res === 'preview' ? ' (Preview: connect the GHL webhook to collect these.)' : ''); if (res !== 'err') f.reset(); }); };
  return {html, after};
}

function about() {
  const html = `${pageHero({photo: PH.about, short: true, crumbs: [[url('home'), 'Home'], ['', 'About']], kick: 'About the guide', title: `Made for <em>${esc(COUNTY.short)}</em>`, sub: 'A free, independent guide to the businesses and events of ' + esc(COUNTY.name) + ', California.'})}
   <div class="wrap alay"><div class="prose">
     <p>${esc(COUNTY.brand)} brings every local business we can find into one place: wineries and tasting rooms, restaurants, inns and campgrounds, shops, trades, professionals, clubs and nonprofits. Each listing shows what the business has published: hours, phone, email, website and address.</p>
     <p>Listings are compiled from public sources: local chambers of commerce and business associations, the county visitor bureau, California ABC liquor licenses, California Contractors State License Board records, business information from Google, and map data &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors. Everything is cleaned, merged and sorted by town and category. Events are pulled from local event calendars every day, and the full directory is refreshed every month.</p>
     <h2>Questions</h2>
     <details class="faq"><summary>Is it free to be listed?</summary><p>Yes. Every listing is free. Send corrections or a new listing with the form on this page.</p></details>
     <details class="faq"><summary>How current is the information?</summary><p>Events are checked daily and the full directory is refreshed monthly${META.updated ? ', most recently on ' + esc(fmtDate(META.updated)) : ''}. Hours change with the seasons, so call ahead when it matters.</p></details>
     <details class="faq"><summary>Why is my business under Countywide?</summary><p>Businesses that travel to customers or do not publish a storefront address are filed under Countywide. Send your town or address and we will move it.</p></details>
     <details class="faq"><summary>Can I add my logo?</summary><p>Yes. Email a square logo (PNG or JPG) with your business name and we will add it.</p></details>
     <h2 id="photos">Photo <em>credits</em></h2><p style="font-size:15px">Area photographs come from Wikimedia Commons and are used under their Creative Commons or public domain licenses.</p><ul class="credits" data-credits></ul>
   </div>
   <section class="panel sticky" id="add"><h2>Add or update a <em>listing</em></h2><form class="form" data-addform novalidate>
     <fieldset class="seg"><legend>Is this a new listing or a change?</legend><label><input type="radio" name="request" value="New listing" checked> New listing</label><label><input type="radio" name="request" value="Update an existing listing"> Update a listing</label></fieldset>
     <label>Business name<input name="business" required autocomplete="organization"></label>
     <div class="row2"><label>Town<input name="town" list="gcdtowns"></label><label>Category<select name="category">${CATS.map(c => `<option>${esc(c[1])}</option>`).join('')}</select></label></div>
     <datalist id="gcdtowns">${townsList().map(t => `<option value="${esc(t[0])}">`).join('')}</datalist>
     <label>Street address<input name="address" autocomplete="street-address" placeholder="Leave blank if you come to customers"></label>
     <div class="row2"><label>Business phone<input name="business_phone" type="tel"></label><label>Website<input name="website" type="url" placeholder="https://"></label></div>
     <div class="row2"><label>Facebook<input name="facebook" placeholder="@yourpage or link"></label><label>Instagram<input name="instagram" placeholder="@yourhandle"></label></div>
     <label>Hours<input name="hours" placeholder="Mon to Fri 9am to 5pm"></label>
     <label>Tell us about the business, or what should change<textarea name="details" rows="4"></textarea></label>
     <h3 class="fsub">Who should we contact?</h3>
     <div class="row2"><label>Your name<input name="first_name" required autocomplete="name"></label><label>Your email<input name="email" type="email" required autocomplete="email"></label></div>
     <label>Your phone<input name="phone" type="tel" autocomplete="tel" placeholder="Optional"></label>
     <button class="btn pri" type="submit">Send to the directory</button>
     <p class="note" data-addok role="status" aria-live="polite">Listings are always free. We review every request and usually update the site within a few days.</p></form></section></div>`;
  const after = () => { const cl = $('[data-credits]'); if (cl) cl.innerHTML = Object.entries(CREDITS).map(([, c]) => `<li><a href="${esc(c.source)}" target="_blank" rel="noopener">${esc(c.title.replace(/\.(jpe?g|tif|png)$/i, ''))}</a> by ${esc(c.artist)}, ${esc(c.license)}</li>`).join('');
    const af = $('[data-addform]'), aok = $('[data-addok]');
    af.addEventListener('submit', async e => { e.preventDefault();
      const need = ['business', 'first_name', 'email'].map(n => af.elements[n]); need.forEach(x => x.toggleAttribute('aria-invalid', !x.value.trim() || (x.type === 'email' && !x.checkValidity())));
      const bad = need.find(x => x.hasAttribute('aria-invalid'));
      if (bad) { aok.textContent = 'Please add the business name, your name and a valid email so we can follow up.'; aok.classList.add('err'); bad.focus(); return; }
      const d = Object.fromEntries(new FormData(af).entries()); d.listing_town = d.town; delete d.town;
      const btn = af.querySelector('button[type=submit]'); btn.disabled = true; const res = await sendLead('listing', d).catch(() => 'err'); btn.disabled = false;
      aok.classList.toggle('err', res === 'err');
      aok.textContent = res === 'err' ? 'Something went wrong. Please email ' + CFG.contact + '.' : res === 'mail' ? 'Opening your email app with the details filled in.' : 'Thank you! We got it. We review every request and will email you once ' + (d.business || 'the listing') + ' is updated.' + (res === 'preview' ? ' (Preview mode)' : '');
      if (res !== 'err' && res !== 'mail') { af.reset(); aok.focus && aok.setAttribute('tabindex', '-1'); aok.focus(); } });
    if (location.hash === '#add') setTimeout(() => $('#add')?.scrollIntoView(), 50); };
  return {html, after};
}

/* global behaviours */
function bindGlobal() {
  $$('.pal,.drawer').forEach(el => { const sync = () => { const on = el.classList.contains('on'); el.inert = !on; el.toggleAttribute('aria-hidden', !on); }; sync(); new MutationObserver(sync).observe(el, {attributes: true, attributeFilter: ['class']}); });
  const hdr = $('.hdr'); if (hdr) { const f = () => hdr.classList.toggle('sc', scrollY > 40); addEventListener('scroll', f, {passive: true}); f(); }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* hero slideshow */
  const slides = $$('.slide');
  if (slides.length > 1) {
    let i = 0, tm, paused = false;
    const go = n => { const prev = slides[i]; prev.classList.add('was'); prev.classList.remove('on'); clearTimeout(prev._was); prev._was = setTimeout(() => prev.classList.remove('was'), 2200); i = (n + slides.length) % slides.length; slides[i].classList.remove('was'); slides[i].classList.add('on');
      const s = slides[i].querySelector('img'); if (s && s.loading === 'lazy') s.loading = 'eager';
      $('[data-capt]').textContent = PH.hero[i][2]; $('[data-capp]').textContent = PH.hero[i][1];
      $$('[data-slide]').forEach((d, k) => { d.classList.remove('on'); if (k === i) { void d.offsetWidth; d.classList.add('on'); } });
      clearTimeout(tm); if (!still && !paused) tm = setTimeout(() => go(i + 1), 7000); };
    root.addEventListener('click', e => { const d = e.target.closest('[data-slide]'); if (d) go(+d.dataset.slide);
      const pb = e.target.closest('[data-hpause]'); if (pb) { paused = !paused; root.classList.toggle('paused', paused); pb.setAttribute('aria-pressed', paused); pb.setAttribute('aria-label', paused ? 'Play slideshow' : 'Pause slideshow');
        pb.innerHTML = paused ? '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg>' : '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>';
        clearTimeout(tm); if (!paused && !still) tm = setTimeout(() => go(i + 1), 7000); } });
    slides.slice(1, 3).forEach(s => { const im = s.querySelector('img'); if (im) im.loading = 'eager'; });
    if (!still) tm = setTimeout(() => go(1), 7000);
  }
  /* local of the month: slow crossfade */
  const lxs = $$('.lxs');
  if (lxs.length > 1 && !still) { let j = 0; setInterval(() => { if (document.hidden || root.classList.contains('paused')) return; lxs[j].classList.remove('on'); j = (j + 1) % lxs.length; lxs[j].classList.add('on');
    const n = lxs[(j + 1) % lxs.length].querySelector('img'); if (n) n.loading = 'eager'; }, 6500); }
  const nf = $('[data-nominate]');
  if (nf) nf.addEventListener('submit', async e => { e.preventDefault();
    const ok = $('[data-lxok]'); const name = nf.elements.first_name, ph = nf.elements.phone;
    [name, ph].forEach(x => x.toggleAttribute('aria-invalid', !x.value.trim()));
    if (!name.value.trim() || ph.value.replace(/\D/g, '').length < 10) { ok.hidden = false; ok.textContent = 'Please add your name and a phone number so we can reach you.'; (name.value.trim() ? ph : name).focus(); return; }
    const d = Object.fromEntries(new FormData(nf).entries());
    const b = nf.querySelector('button[type=submit]'); b.disabled = true; const res = await sendLead('spotlight', d).catch(() => 'err'); b.disabled = false;
    ok.hidden = false; ok.textContent = res === 'err' ? 'Something went wrong. Please email ' + CFG.contact + '.' : res === 'mail' ? 'Opening your email app with the details filled in.' : 'Thank you! We will be in touch soon to hear the whole story.' + (res === 'preview' ? ' (Preview: connect the GHL webhook to collect these.)' : '');
    if (res !== 'err') nf.reset(); });
  /* reveal on scroll + counters */
  if ('IntersectionObserver' in window && !still) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target);
      e.target.querySelectorAll('[data-count]').forEach(el => { const to = +el.dataset.count; const t0 = performance.now();
        const step = t => { const p = Math.min(1, (t - t0) / 1400); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString(); if (p < 1) requestAnimationFrame(step); }; requestAnimationFrame(step); }); } }), {rootMargin: '0px 0px -8% 0px', threshold: .08});
    $$('[data-rv]').forEach(el => io.observe(el));
  } else root.classList.add('norv');
  /* gentle parallax on photo heroes */
  const par = $$('[data-par]>img');
  if (par.length && !still) { let tk = false; const pf = () => { par.forEach(im => { const r = im.parentElement.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) im.style.transform = `translate3d(0,${(-r.top * .18).toFixed(1)}px,0)`; }); tk = false; };
    addEventListener('scroll', () => { if (!tk) { tk = true; requestAnimationFrame(pf); } }, {passive: true}); pf(); }
  /* town carousel arrows */
  root.addEventListener('click', e => { const b = e.target.closest('[data-rail]'); if (b) { const r = $('[data-pcs]'); r && r.scrollBy({left: +b.dataset.rail * r.clientWidth * .8, behavior: 'smooth'}); } });
  const pal = $('.pal'); const pin = pal.querySelector('input'); const res = pal.querySelector('.res'); let items = [], sel = 0;
  const openPal = () => { pal.classList.add('on'); pin.value = ''; renderPal(); setTimeout(() => pin.focus(), 20); };
  const closePal = () => pal.classList.remove('on');
  const renderPal = () => {
    const q = pin.value.trim().toLowerCase(); const w = q.split(/\s+/).filter(Boolean);
    const bs = (q ? DATA.filter(r => w.every(x => r._s.includes(x))).sort((a, b) => (b.name.toLowerCase().startsWith(q)) - (a.name.toLowerCase().startsWith(q))) : DATA.filter(r => r.logo !== undefined).slice(0, 0)).slice(0, 7);
    const ts = townsList().filter(([t]) => !q || t.toLowerCase().includes(q)).slice(0, q ? 4 : 6);
    const cs = CATS.filter(c => !q || c[1].toLowerCase().includes(q)).slice(0, q ? 4 : 6);
    items = [...bs.map(r => ({h: url('business', r.id), html: `${logo(r, 'sm')}<span><b>${esc(r.name)}</b><small>${esc(CATMAP[r.cat][1])} &middot; ${esc(r.town)}</small></span>`, g: 'Businesses'})),
      ...ts.map(([t, n]) => ({h: url('town', t), html: `<span class="lg" style="background:var(--domsoft);color:var(--dom);border:0">${svg('pin', 18)}</span><span><b>${esc(t)}</b><small>${n} listings</small></span>`, g: 'Towns'})),
      ...cs.map(c => ({h: url('category', c[0]), html: `<span class="lg" style="background:var(--domsoft);color:var(--dom);border:0">${svg(c[0], 18)}</span><span><b>${esc(c[1])}</b><small>${catCount(c[0])} listings</small></span>`, g: 'Categories'}))];
    if (q) items.push({h: url('directory') + (CFG.hashMode ? '#q=' : '?q=') + encodeURIComponent(pin.value.trim()), html: `<span class="lg" style="background:var(--dom);color:#fff;border:0">${svg('search', 18)}</span><span><b>Search all for "${esc(pin.value.trim())}"</b><small>Open the directory</small></span>`, g: 'More'});
    sel = 0; let g = '';
    res.innerHTML = items.map((it, i) => { const head = it.g !== g ? `<div class="gh">${it.g}</div>` : ''; g = it.g; return head + `<a class="it" role="option" href="${it.h}" aria-selected="${i === 0}" data-i="${i}">${it.html}</a>`; }).join('') || '<p class="muted" style="padding:16px">No matches</p>';
  };
  const mv = d => { const els = $$('.it', res); if (!els.length) return; sel = (sel + d + els.length) % els.length; els.forEach((e, i) => e.setAttribute('aria-selected', i === sel)); els[sel].scrollIntoView({block: 'nearest'}); };
  pin.addEventListener('input', renderPal);
  pin.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); mv(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); mv(-1); } else if (e.key === 'Enter') { e.preventDefault(); const it = items[sel]; if (it) location.href = it.h; } });
  addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); pal.classList.contains('on') ? closePal() : openPal(); } else if (e.key === 'Escape') { closePal(); $$('.drawer').forEach(d => d.classList.remove('on')); $('.side')?.classList.remove('sheet'); } else if (e.key === '/' && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); openPal(); } });
  root.addEventListener('click', e => {
    if (e.target.closest('[data-pal]')) openPal();
    const cs = e.target.closest('[data-csw]'); const pop = $('.csw');
    if (cs) { const on = !pop.classList.contains('on'); pop.classList.toggle('on', on); cs.setAttribute('aria-expanded', on); } else if (pop && !e.target.closest('.cswp')) { pop.classList.remove('on'); $('[data-csw]')?.setAttribute('aria-expanded', 'false'); }
    if (e.target.closest('[data-close]')) { closePal(); $$('.drawer').forEach(d => d.classList.remove('on')); }
    if (e.target.closest('[data-menu]')) $('[data-dr=menu]').classList.add('on');
    if (e.target.closest('[data-savedopen]')) { renderSaved(); $('[data-dr=saved]').classList.add('on'); }
    const sv = e.target.closest('[data-save]'); if (sv) { e.preventDefault(); const id = sv.dataset.save; let s = saved(); const on = !s.includes(id); s = on ? [...s, id] : s.filter(x => x !== id); store.set('saved', s);
      $$(`[data-save="${CSS.escape(id)}"]`).forEach(b => b.setAttribute('aria-pressed', on)); const lb = $('[data-savelabel]'); if (lb && sv.contains(lb)) lb.textContent = on ? 'Saved' : 'Save';
      const bd = $('[data-savedopen]'); if (bd) bd.innerHTML = svg('heart', 19) + (s.length ? `<span class="bd">${s.length}</span>` : ''); toast(on ? 'Saved' : 'Removed from saved'); }
    if (e.target.closest('[data-share]')) { const data = {title: document.title, url: location.href}; if (navigator.share) navigator.share(data).catch(() => {}); else navigator.clipboard?.writeText(location.href).then(() => toast('Link copied'), () => toast('Copy the address bar to share')); }
  });
  root.addEventListener('submit', async e => { const f = e.target.closest('[data-signup]'); if (!f) return; e.preventDefault();
    const d = Object.fromEntries(new FormData(f).entries()); const b = f.querySelector('button'); b.disabled = true;
    const res = await sendLead('newsletter', d).catch(() => 'err'); b.disabled = false;
    if (res === 'err') { toast('Could not subscribe. Please try again.'); return; }
    store.set('subscribed', true); $$('[data-signup]').forEach(x => x.setAttribute('data-done', '')); if (res === 'preview') toast('Preview: connect the GHL webhook to collect sign-ups'); });
  root.addEventListener('submit', e => { const f = e.target.closest('[data-go]'); if (f) { e.preventDefault(); const q = f.querySelector('input').value.trim(); location.href = url('directory') + (q ? (CFG.hashMode ? '#q=' : '?q=') + encodeURIComponent(q) : ''); } });
}
function renderSaved() {
  const s = saved().map(byId).filter(Boolean); const el = $('[data-savedlist]');
  el.innerHTML = s.length ? `<div class="grid list">${s.map(card).join('')}</div>` : `<p class="muted">Tap the heart on any business to save it here. Saved places stay on this device.</p>`;
}

/* answers people (and answer engines) look for: shown on the home page and published as FAQPage data */
function faqs() {
  const ts = townsList().filter(t => t[0] !== 'Countywide');
  const list = a => a.length > 1 ? a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1] : a.join('');
  const top = CATS.map(c => [c, catCount(c[0])]).filter(x => x[1]).sort((a, b) => b[1] - a[1]).slice(0, 4);
  const n = upcomingEvents().length;
  return [
    [`Where is ${COUNTY.name}?`, `${COUNTY.name} is in California's Gold Country, in the Sierra Nevada foothills ${COUNTY.near}. The county seat is ${COUNTY.seat}.`],
    [`What towns are in ${COUNTY.name}?`, `The towns with the most local businesses are ${list(ts.slice(0, 7).map(t => t[0]))}. ${COUNTY.brand} covers ${ts.length} towns in all, and you can browse each one on the <a href="${url('towns')}">Towns</a> page.`],
    [`What is ${COUNTY.name} known for?`, `${COUNTY.name} is known for ${COUNTY.known}.`],
    [`How many local businesses are in ${COUNTY.brand}?`, `${DATA.length.toLocaleString()} listings, including ${list(top.map(([c, k]) => k.toLocaleString() + ' ' + c[1].toLowerCase()))}. Search them all in the <a href="${url('directory')}">directory</a>.`],
    [`What is happening in ${COUNTY.name} this month?`, n ? `There are ${n} upcoming events on the <a href="${url('events')}">events calendar</a>, from concerts and winery dinners to markets and holiday traditions. The calendar refreshes every morning.` : `See the <a href="${url('events')}">events calendar</a>, which refreshes every morning from local event calendars.`],
    ['How do I add or update my business?', `Listings are always free. Use the form on the <a href="${url('about')}#add">About page</a> to add a business, fix details, or send hours, photos and a logo.`],
    ['Where does the information come from?', `Listings are gathered from public sources such as business websites, California ABC and CSLB license records, Google and OpenStreetMap, then checked against each other. The full directory refreshes monthly.`]
  ];
}
function faqSection() {
  return `<section class="sec faqsec" aria-labelledby="faq-h"><div class="wrap faqw"><div data-rv><span class="kick">Good to know</span><h2 id="faq-h">${esc(COUNTY.short)} <em>questions</em>, answered</h2><p>The quick facts locals get asked most.</p></div>
    <div class="faq" data-rv style="--d:120ms">${faqs().map(([q, a], i) => `<details${i === 0 ? ' open' : ''}><summary>${esc(q)}${svg('chev', 18, 2)}</summary><p>${a}</p></details>`).join('')}</div></div></section>`;
}

/* search, social and answer-engine metadata for every route */
const SCHEMA_TYPE = {wine: 'Winery', dining: 'Restaurant', lodging: 'LodgingBusiness', shopping: 'Store', attractions: 'TouristAttraction', drinks: 'BarOrPub', food: 'GroceryStore', wellness: 'HealthAndBeautyBusiness', home: 'HomeAndConstructionBusiness', pro: 'ProfessionalService', realestate: 'RealEstateAgent', auto: 'AutomotiveBusiness', events: 'LocalBusiness', pets: 'LocalBusiness', community: 'LocalBusiness'};
function seo(res) {
  const origin = (CFG.net[CFG.county] || location.origin + '/').replace(/\/$/, '');
  const p = CFG.page, id = param(), N = DATA.length.toLocaleString(), C = COUNTY.name;
  const abs = (pg, v) => origin + ROOT_ROUTES[pg] + (v ? '?id=' + encodeURIComponent(v) : '');
  const canon = ['business', 'town', 'category'].includes(p) && id ? abs(p, id) : abs(p);
  const clip = (t, n = 158) => { t = String(t).replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n - 1).replace(/[\s,;.]+\S*$/, '') + '.' : t; };
  const ts = townsList().filter(t => t[0] !== 'Countywide');
  let title = document.title, desc = '', crumbs = [['Home', origin + '/']], photo = PH.hero[0][0], graph = [], wpType = 'WebPage';
  const items = rs => ({'@type': 'ItemList', numberOfItems: rs.length, itemListElement: rs.slice(0, 30).map((r, i) => ({'@type': 'ListItem', position: i + 1, url: abs('business', r.id), name: r.name}))});
  if (p === 'home') { title = `${COUNTY.brand} | Local businesses and events in ${C}, CA`; desc = `The free local guide to ${C}, California: ${N} businesses in ${ts.length} towns, from wineries and restaurants to lodging, shops and trades, plus this month's events.`;
    graph.push({'@type': 'FAQPage', '@id': origin + '/#faq', mainEntity: faqs().map(([q, a]) => ({'@type': 'Question', name: q, acceptedAnswer: {'@type': 'Answer', text: a.replace(/<[^>]+>/g, '')}}))}); }
  else if (p === 'directory') { title = `${C} business directory | ${COUNTY.brand}`; desc = `Search all ${N} local businesses in ${C}, California by name, town or category, with hours, phone numbers, websites and addresses.`; wpType = 'CollectionPage'; crumbs.push(['Directory', abs('directory')]); photo = PH.dir; }
  else if (p === 'towns') { title = `Towns of ${C}, California | ${COUNTY.brand}`; desc = `Explore the ${ts.length} towns of ${C}, from ${ts.slice(0, 4).map(t => t[0]).join(', ')} and more. See every local business and event, town by town.`; wpType = 'CollectionPage'; crumbs.push(['Towns', abs('towns')]); photo = PH.towns_; }
  else if (p === 'categories') { title = `${C} businesses by category | ${COUNTY.brand}`; desc = `Browse ${N} ${C} businesses by category: wineries, restaurants, lodging, shopping, attractions, home services, professionals and more.`; wpType = 'CollectionPage'; crumbs.push(['Categories', abs('categories')]); photo = PH.cats_; }
  else if (p === 'events') { const ev = upcomingEvents(); title = `Events in ${C}, CA this month | ${COUNTY.brand}`; desc = `${ev.length} upcoming events in ${C}, California: concerts, winery dinners, theater, markets, festivals and holiday traditions. Updated every morning.`; wpType = 'CollectionPage'; crumbs.push(['Events', abs('events')]); photo = PH.ev_;
    ev.slice(0, 40).forEach(e => graph.push({'@type': 'Event', name: e.title, startDate: e.date, endDate: e.end || undefined, description: e.blurb ? clip(e.blurb, 300) : undefined, url: e.url || undefined, eventStatus: 'https://schema.org/EventScheduled', eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
      location: {'@type': 'Place', name: e.venue || e.town, address: {'@type': 'PostalAddress', streetAddress: e.venue || undefined, addressLocality: e.town, addressRegion: 'CA', addressCountry: 'US'}}})); }
  else if (p === 'about') { title = `About ${COUNTY.brand} | Add or update a listing`; desc = `${COUNTY.brand} is a free, independent guide to the businesses and events of ${C}, California. Add or update your business listing for free.`; wpType = 'AboutPage'; crumbs.push(['About', abs('about')]); photo = PH.about; }
  else if (p === 'newsletter') { title = `The ${COUNTY.short} Local Weekly newsletter | ${COUNTY.brand}`; desc = `One local business in the spotlight plus every event happening this week in ${C}. Free in your inbox every Monday.`; crumbs.push(['Newsletter', abs('newsletter')]); }
  else if (p === 'advertise') { title = `Advertise in ${C} | ${COUNTY.brand}`; desc = `Reach locals and visitors in ${C}, California with featured listings, spotlights and newsletter sponsorships on ${COUNTY.brand}.`; crumbs.push(['Advertise', abs('advertise')]); photo = PH.cta; }
  else if (p === 'business' && res.biz) { const r = res.biz, cat = CATMAP[r.cat], where = r.town === 'Countywide' ? C : r.town + ', ' + C;
    title = `${r.name}, ${r.town === 'Countywide' ? C : r.town} | ${COUNTY.brand}`; desc = clip(`${r.name} in ${where}, California, listed under ${cat[1].toLowerCase()}.${r.phone ? ' Call ' + r.phone + '.' : ''} ${r.intro || ''}`);
    crumbs.push([cat[1], abs('category', r.cat)]); if (r.town !== 'Countywide') crumbs.push([r.town, abs('town', r.town)]); crumbs.push([r.name, canon]); photo = townPhoto(r.town);
    const DN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], hm = m => String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
    graph.push({'@type': SCHEMA_TYPE[r.cat] || 'LocalBusiness', '@id': canon + '#business', name: r.name, description: r.about || r.intro || undefined, telephone: r.phone || undefined, email: r.email || undefined, url: r.website || canon, mainEntityOfPage: canon, sameAs: [r.facebook, r.instagram].filter(Boolean).length ? [r.facebook, r.instagram].filter(Boolean) : undefined,
      address: {'@type': 'PostalAddress', streetAddress: r.address ? r.address.replace(new RegExp(',\\s*' + r.town + '$'), '') : undefined, addressLocality: r.town === 'Countywide' ? undefined : r.town, addressRegion: 'CA', addressCountry: 'US'},
      areaServed: {'@id': origin + '/#county'},
      openingHoursSpecification: r.hz ? r.hz.flatMap((d, i) => (d || []).map(([a, b]) => ({'@type': 'OpeningHoursSpecification', dayOfWeek: 'https://schema.org/' + DN[i], opens: hm(a), closes: hm(Math.min(b, 1439))}))) : undefined}); }
  else if (p === 'town' && !res.nf) { const real = (ts.find(t => slug(t[0]) === slug(id)) || [id])[0], rs = DATA.filter(r => r.town === real);
    title = `${real}, CA: local businesses and events | ${COUNTY.brand}`; desc = clip(`${rs.length} local businesses in ${real}, ${C}, California: ${[...new Set(rs.map(r => CATMAP[r.cat][1].split(/ &|,/)[0].toLowerCase()))].slice(0, 5).join(', ')} and more, with hours, phones and upcoming events.`);
    wpType = 'CollectionPage'; crumbs.push(['Towns', abs('towns')], [real, canon]); photo = townPhoto(real); graph.push(Object.assign(items(rs), {'@id': canon + '#list', name: 'Businesses in ' + real})); }
  else if (p === 'category' && !res.nf) { const c = CATMAP[id], rs = DATA.filter(r => r.cat === id);
    title = `${c[1]} in ${C}, CA | ${COUNTY.brand}`; desc = clip(`${rs.length} ${c[1].toLowerCase()} across ${new Set(rs.map(r => r.town)).size} towns in ${C}, California. ${c[2]}.`);
    wpType = 'CollectionPage'; crumbs.push(['Categories', abs('categories')], [c[1], canon]); photo = catPhoto(id); graph.push(Object.assign(items(rs), {'@id': canon + '#list', name: c[1] + ' in ' + C})); }
  document.title = title;
  const head = document.head, meta = (k, v, attr = /^(og|article):/.test(k) ? 'property' : 'name') => { if (!v) return; let m = head.querySelector(`meta[${attr}="${k}"]`); if (!m) { m = document.createElement('meta'); m.setAttribute(attr, k); head.appendChild(m); } m.setAttribute('content', v); };
  let cl = head.querySelector('link[rel="canonical"]'); if (!cl) { cl = document.createElement('link'); cl.rel = 'canonical'; head.appendChild(cl); } cl.href = canon;
  const img = pimg(photo, 2000), card = GCD_BASE + 'site/og/' + CFG.county + '.jpg';
  [['description', desc], ['robots', res.nf ? 'noindex, follow' : 'index, follow, max-image-preview:large'], ['og:title', title], ['og:description', desc], ['og:url', canon], ['og:site_name', COUNTY.brand], ['og:locale', 'en_US'], ['og:image', card], ['og:image:type', 'image/jpeg'], ['og:image:width', '1200'], ['og:image:height', '630'], ['og:image:alt', COUNTY.brand + ': local businesses and events in ' + C + ', California'],
    ['og:type', p === 'business' ? 'business.business' : 'website'], ['twitter:card', 'summary_large_image'], ['twitter:title', title], ['twitter:description', desc], ['twitter:image', card], ['geo.region', 'US-CA'], ['geo.placename', C + ', California']].forEach(([k, v]) => meta(k, v));
  const ld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'Organization', '@id': 'https://goldcountrylocal.com/#org', name: 'Gold Country Local', url: 'https://goldcountrylocal.com/', logo: GCD_BASE + 'site/favicons/' + CFG.county + '-512.png', parentOrganization: {'@type': 'Organization', name: 'CoreMap Builds, Inc.', url: 'https://www.coremapbuilds.com/'}},
    {'@type': 'WebSite', '@id': origin + '/#website', name: COUNTY.brand, url: origin + '/', inLanguage: 'en-US', publisher: {'@id': 'https://goldcountrylocal.com/#org'}, about: {'@id': origin + '/#county'},
      potentialAction: {'@type': 'SearchAction', target: {'@type': 'EntryPoint', urlTemplate: origin + '/directory?q={search_term_string}'}, 'query-input': 'required name=search_term_string'}},
    {'@type': 'AdministrativeArea', '@id': origin + '/#county', name: C, sameAs: COUNTY.wiki, containedInPlace: {'@type': 'State', name: 'California'}},
    {'@type': wpType, '@id': canon + '#webpage', url: canon, name: title, description: desc, isPartOf: {'@id': origin + '/#website'}, about: {'@id': origin + '/#county'}, inLanguage: 'en-US', primaryImageOfPage: {'@type': 'ImageObject', url: img},
      breadcrumb: crumbs.length > 1 ? {'@id': canon + '#crumbs'} : undefined, dateModified: META.updated || undefined},
    ...(crumbs.length > 1 ? [{'@type': 'BreadcrumbList', '@id': canon + '#crumbs', itemListElement: crumbs.map(([n, u], i) => ({'@type': 'ListItem', position: i + 1, name: n, item: u}))}] : []),
    ...graph]};
  let s = document.getElementById('gcd-ld'); if (!s) { s = document.createElement('script'); s.type = 'application/ld+json'; s.id = 'gcd-ld'; head.appendChild(s); }
  s.textContent = JSON.stringify(ld);
}

async function boot() {
  root.innerHTML = `<div class="loading">Loading ${esc(COUNTY.brand)}...</div>`;
  try { await load(); } catch (e) { root.innerHTML = `<div class="wrap"><div class="empty" style="margin:60px 0"><h3>The directory could not load</h3><p>Please refresh the page.</p></div></div>`; return; }
  const pages = {home, directory, business, towns, town, categories, category, events, about, newsletter, advertise};
  const out = (pages[CFG.page] || home)();
  const res = typeof out === 'string' ? {html: out} : out;
  root.innerHTML = frame(res.html);
  const hero = $('.hero, .phero'); if (hero && CFG.page !== 'newsletter') (CFG.page === 'home' ? $('.tick') || hero : CFG.page === 'business' ? $('.bwrap') || hero : hero).insertAdjacentHTML('afterend', signupBand());
  bindGlobal();
  res.after && res.after();
  try { seo(res); } catch (e) { console.warn('gcd seo', e); }
}
boot();
})();
