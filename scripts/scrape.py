"""Scrapers for the Gold Country Directory. Run by GitHub Actions.

  python scripts/scrape.py events       daily: county tourism calendars + casinos + community calendars (extra_events.py) + events.csv -> build/events_<county>.json
  python scripts/scrape.py businesses   monthly: all four business sources -> raw/*.json, plus logos and site icons
  python scripts/scrape.py enrich       monthly: read business websites for missing storefront addresses -> raw/enrich.json

The raw formats match what the original browser extraction produced, so build_data.py works unchanged."""
import json, os, re, sys, time, hashlib, io, datetime, html as H
from urllib.parse import urljoin, quote
import requests
from bs4 import BeautifulSoup

UA = {'User-Agent': 'Mozilla/5.0 (compatible; GoldCountryDirectoryBot/1.0; +https://github.com/codeitwatson/gold-country-directory)'}
S = requests.Session(); S.headers.update(UA)

def get(url, tries=4, delay=0.4, **kw):
    for a in range(tries):
        try:
            r = S.get(url, **{'timeout': 30, **kw})
            if r.status_code == 429:
                time.sleep(6 * (a + 1)); continue
            time.sleep(delay)
            return r
        except requests.RequestException:
            time.sleep(3 * (a + 1))
    return None

def text_of(soup):
    for t in soup(['script', 'style', 'noscript']): t.decompose()
    return re.sub(r'\s+', ' ', soup.get_text(' ')).strip()

def locs(xml):
    return re.findall(r'<loc>([^<]+)</loc>', xml or '')

# ------------------------------------------------------------------ businesses
def amador_chamber():
    base = 'https://amadorcountychamber.growthzoneapp.com'
    r = get(base + '/directory/FindStartsWith?term=%21')
    soup = BeautifulSoup(r.text, 'html.parser')
    out = []
    for a in soup.select('a.mn-main-heading'):
        href = urljoin(base, a.get('href'))
        name = re.sub(r'\s+', ' ', a.get_text()).strip()
        d = get(href)
        if not d: continue
        ds = BeautifulSoup(d.text, 'html.parser')
        q = lambda sel: re.sub(r'\s+', ' ', ds.select_one(sel).get_text(' ')).strip() if ds.select_one(sel) else ''
        img = ds.select_one('.mn-image img, img.mn-img-responsive')
        out.append({'n': name, 'slug': href.split('/Details/')[-1], 'addr': q('.mn-address1') or q('.mn-address'), 'ph': q('.mn-phone'),
                    'web': q('.mn-website'), 'desc': q('.mn-details-description')[:400], 'logo': img.get('src') if img else ''})
    print('amador chamber', len(out))
    return out

def visit_amador():
    base = 'https://www.visitamador.com'
    sm = get(base + '/sitemap.xml').text
    urls = sorted(set(u for u in locs(sm) if '/business/' in u))
    out = []
    for u in urls:
        r = get(u, delay=0.3)
        if not r or r.status_code != 200: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        mails = [a['href'][7:].split('?')[0] for a in soup.select('a[href^="mailto:"]') if 'visitamador' not in a['href'].lower()]
        web = next((a.get('href', '') for a in soup.select('a') if re.fullmatch(r'\s*(Visit Website|Website)\s*', a.get_text() or '', re.I)), '')
        h1 = soup.select_one('h1, .entityTitle, h2')
        main = soup.select_one('main') or soup.body
        all_ = text_of(main)
        g = lambda rx: (re.search(rx, all_) or [None, ''])[1] or ''
        body = g(r'Fans!\s*(.*?)\s*(?:Links Visit Website|Links|1 of \d+ Upload|Update Business Details)') or g(r'Be A Fan\s*(.*?)\s*(?:Links|Upload|Update Business)')
        out.append({'slug': u.split('/business/')[-1], 'nm': g(r'Skip Navigation Links.*?>\s*([^>]*?)\s+Location\(s\)'),
                    'cat': g(r'Category\(s\):\s*(.*?)\s*Be A Fan'), 'bi': g(r'Business Info\s*(.*?)\s*(?:Description|Category|Be A Fan)')[:300],
                    'body': body[:700], 'web': web.split('?')[0], 'mail': mails[0] if mails else '',
                    'loc': g(r'Location\(s\):\s*(.*?)\s*Category\(s\)')[:200], 'title': re.sub(r'\s+', ' ', h1.get_text()).strip() if h1 else ''})
    print('visit amador', len(out))
    return out

def gocalaveras():
    base = 'https://www.gocalaveras.com'
    sm = get(base + '/business-sitemap.xml').text
    paths = [u.replace(base, '') for u in locs(sm)]
    paths = [p for p in paths if len([x for x in p.split('/') if x]) >= 3]
    out = []
    for p in paths:
        r = get(base + p, delay=0.8)
        if not r or r.status_code != 200: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        og = soup.select_one('meta[property="og:title"]')
        title = soup.title.get_text() if soup.title else ''
        for t in soup(['nav', 'header', 'footer']): t.decompose()
        main = soup.select_one('main, article, #content, .site-content') or soup.body
        hrefs = [a.get('href', '') for a in main.select('a[href]')]
        web = next((h for h in hrefs if re.match(r'https?:', h) and not re.search(r'facebook|yelp|swiftpic|instagram|twitter|tripadvisor|gocalaveras|calaveraswines\.org|google', h)), '')
        out.append({'p': p, 'h1': '', 'txt': text_of(main)[:950], 'web': web.split('?')[0],
                    'tel': next((h[4:] for h in hrefs if h.startswith('tel:')), ''), 'mail': next((h[7:].split('?')[0] for h in hrefs if h.startswith('mailto:')), ''),
                    'fb': next((h.split('?')[0] for h in hrefs if 'facebook.com' in h), ''), 'title': title, 'og': og.get('content', '') if og else ''})
    print('gocalaveras', len(out))
    return out

CAL_CATS = ["agriculture","automotive","business-professional-services","churches","construction","family-child-care","insurance","medical-healthcare","real-estate","service-organizations","shopping","travel-lodging","venue-entertainment","animals-veterinary","banks-financial","business-associations","communications-phone","education","government","marketing-advertising","non-profits","restaurants-food-beverages","services","tourism-things-to-do","utilities","wine-distilleries"]
def calaveras_chamber():
    out = []
    for c in CAL_CATS:
        r = get('https://www.calaveras.org/business-categories-1/' + c, delay=1)
        if not r: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        for t in soup(['script', 'style']): t.decompose()
        for li in soup.select('[role="listitem"]'):
            if li.select_one('[role="listitem"]'): continue
            L = [re.sub(r'\s+', ' ', s).strip() for s in li.stripped_strings]
            L = [s for s in L if s and s != '​']
            if len(L) >= 2: out.append({'c': c, 'L': [s[:300] for s in L[:14]]})
    print('calaveras chamber', len(out))
    return out

def to_webp(content, M=160):
    from PIL import Image
    im = Image.open(io.BytesIO(content)).convert('RGBA')
    im.thumbnail((M, M), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=86); return b.getvalue(), im.size

def chamber_logos(ch):
    os.makedirs('logos/amador', exist_ok=True)
    n = 0
    for x in ch:
        if not x.get('logo'): continue
        fn = f"logos/amador/ch-{x['slug']}.webp"
        if os.path.exists(fn): continue
        r = get(x['logo'], delay=0.1)
        if r and r.ok:
            try:
                data, _ = to_webp(r.content); open(fn, 'wb').write(data); n += 1
            except Exception: pass
    print('new chamber logos', n)

def site_icons():
    """favicone.com site icons for listings with a website but no logo. Rejects the service's placeholder, duplicates and near-blank icons."""
    from PIL import Image
    sys.path.insert(0, os.path.dirname(__file__))
    reject = set(json.load(open('raw/icon_reject.json'))) if os.path.exists('raw/icon_reject.json') else set()
    have = set(json.load(open('raw/icons_final.json'))) if os.path.exists('raw/icons_final.json') else set()
    doms = set()
    for c in ['amador', 'calaveras', 'tuolumne']:
        if not os.path.exists(f'build/{c}.json'): continue
        for r in json.load(open(f'build/{c}.json')):
            if r.get('website') and not r.get('logo'):
                d = re.sub(r'^https?://(www\.)?', '', r['website']).split('/')[0].lower()
                if not re.search(r'facebook|instagram|google|wix|weebly|square|yelp|airbnb|vrbo|expedia|godaddy|business\.site', d): doms.add(d)
    fake = hashlib.sha1(get('https://favicone.com/zzqqnotarealsite99999.com?s=128').content).hexdigest()
    os.makedirs('logos/icons', exist_ok=True)
    added = 0
    for d in sorted(doms - have - reject):
        r = get(f'https://favicone.com/{d}?s=128', delay=0.3)
        if not r or not r.ok or hashlib.sha1(r.content).hexdigest() == fake: continue
        try:
            im = Image.open(io.BytesIO(r.content)).convert('RGBA')
            if im.width < 32: continue
            flat = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('L').resize((48, 48))
            ink = sum(1 for p in flat.getdata() if p < 240) / 2304
            if ink < .04: continue
            data, _ = to_webp(r.content, 112)
            open(f'logos/icons/{d}.webp', 'wb').write(data); have.add(d); added += 1
        except Exception: pass
    json.dump(sorted(have), open('raw/icons_final.json', 'w'))
    print('new site icons', added)

def visit_tuolumne():
    base = 'https://www.visittuolumne.com'
    h = get(base + '/list-of-our-partners').text
    sub = re.search(r'var SubCatPhrase = "([^"]*)"', h).group(1); seed = (re.search(r'var listingseed = "(\d+)"', h) or [0, '1'])[1]
    by = {}
    for sc in sub.split(','):
        r = get(base + '/accountlistajax.php', params={'s': 0, 'limit': 2000, 'SubCatPhrase': sc, 'city': '', 'regions': '', 'seasons': '', 'keyword': '', 'atts': '', 'seed': seed}, delay=0.3)
        if not r: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        for a in soup.select('a[href*="/account/"]'):
            u = a['href'].replace(base, '')
            e = by.setdefault(u, {'cats': set(), 'card': '', 'web': ''}); e['cats'].add(sc)
            if not e['card']:
                c = a
                for _ in range(8):
                    if c.parent is None or len(c.parent.select('a[href*="/account/"]')) > 2: break
                    c = c.parent
                e['card'] = re.sub(r'\s+', ' ', c.get_text(' ')).strip()[:200]
                e['web'] = next((x['href'] for x in c.select('a[href]') if re.match(r'https?:', x['href']) and 'visittuolumne' not in x['href']), '')
    out = []
    for u, e in by.items():
        r = get(base + u, delay=0.3)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        for x in soup(['script', 'style', 'noscript', 'nav', 'header', 'footer']): x.decompose()
        m = soup.select_one('#main-content') or soup.body
        links = [a.get('href', '') for a in m.select('a[href]')]
        photo = next((i.get('src', '') for i in m.select('img') if 'liquidweb' in i.get('src', '')), '')
        out.append({'u': u, 'cats': ','.join(sorted(e['cats'])), 'card': e['card'], 'web': e['web'] or next((l for l in links if re.match(r'https?:', l) and not re.search(r'facebook|instagram|youtube|twitter|tiktok|yelp|tripadvisor|google|pinterest|visittuolumne|liquidweb', l)), ''),
                    'mail': next((l[7:].split('?')[0] for l in links if l.startswith('mailto:')), ''), 'tel': next((l[4:] for l in links if l.startswith('tel:')), ''), 'photo': photo,
                    't': re.sub(r'\s+', ' ', m.get_text(' '))[:1300]})
    print('visit tuolumne', len(out))
    return out

def tuolumne_chamber():
    base = 'https://www.tcchamber.com'
    home = get(base + '/directory').text
    cats = sorted(set(re.findall(r'href="https://www\.tcchamber\.com/([a-z-]+)"', home)) - {'directory', 'membership', 'about', 'announcements', 'events', 'workshops', 'news', 'donate', 'sponsorship', 'contact', 'ambassadors', 'committees', 'board', 'blog', 'award-nominations', 'projects', 'terms-of-use', 'privacy-policy', 'business-services-1'})
    seen = {}
    for c in cats:
        r = get(f'{base}/{c}', delay=0.5)
        if not r: continue
        for a in BeautifulSoup(r.text, 'html.parser').select('a[href]'):
            if re.search(r'Read More', a.get_text(), re.I): seen.setdefault(urljoin(base, a['href']), []).append(c)
    out = []
    for u, cs in seen.items():
        r = get(u, delay=0.4)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        og = soup.select_one('meta[property="og:title"]')
        for x in soup(['script', 'style']): x.decompose()
        main = soup.select_one('main') or soup.body
        links = [a.get('href', '') for a in main.select('a[href]') if re.match(r'(https?:|mailto:|tel:)', a.get('href', '')) and not re.search(r'tcchamber|wix', a.get('href', ''))]
        out.append({'u': u, 'c': ','.join(cs), 'title': og.get('content', '') if og else '', 'img': '', 'links': links[:10], 't': re.sub(r'\s+', ' ', main.get_text(' '))[:1500]})
    print('tuolumne chamber', len(out))
    return out

# ------------------------------------------------------------------ town chambers and business associations
# Each returns normalized rows: name, addr, phone, email, web, desc, cats (source-prefixed), img
PH = re.compile(r'\(?\b[2-9]\d{2}\)?[\s.\-]*\d{3}[\s.\-]*\d{4}\b')

def yosemite_chamber():
    base = 'https://www.yosemitechamber.org'
    sm = get(base + '/sitemap.xml')
    subs = locs(sm.text if sm else '')
    team = next((u for u in subs if 'dynamic-team' in u), None)
    orgs = next((u for u in subs if 'dynamic-member-organizations' in u), None)
    urls = [H.unescape(u) for u in locs(get(team).text)] if team else []
    cat_of = {}
    for cu in (locs(get(orgs).text) if orgs else []):
        r = get(cu, delay=0.4)
        if not r: continue
        c = 'yc:' + cu.rstrip('/').split('/')[-1]
        for a in BeautifulSoup(r.text, 'html.parser').select('a[href*="/team/"]'):
            cat_of.setdefault(a['href'].split('/team/')[-1], []).append(c)
    out = []
    for u in urls:
        r = get(u, delay=0.4)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        rt = []
        for e in soup.select('[data-testid=richTextElement]'):
            t = re.sub(r'[\s​]+', ' ', e.get_text(' ')).strip()
            if t and t not in rt: rt.append(t)
        cut = next((i for i, t in enumerate(rt) if t.startswith('Yosemite | Highway 120')), len(rt))
        rt = rt[:cut]
        if not rt: continue
        name = rt[0]
        main = soup.select_one('main') or soup.body
        links = [a.get('href', '') for a in main.select('a[href]')]
        web = next((l for l in links if l.startswith('http') and not re.search(r'yosemitechamber|wix|facebook|instagram|linkedin', l)), '')
        email = next((l[7:].split('?')[0] for l in links if l.startswith('mailto:')), '')
        phone = ''
        for t in rt[1:5]:
            t2 = re.sub(r'^(Call or Text|Phone:?)\s*', '', t).strip()
            if PH.fullmatch(t2): phone = t2; break
        desc = max([t for t in rt[1:] if len(t) > 60], key=len, default='')
        am = re.search(r'(\d{2,6} [A-Z0-9][\w .\-]{2,40}?(?:,|\s)\s*(?:Groveland|Big Oak Flat|Buck Meadows|Moccasin|Tuolumne|Sonora|Jamestown)\b(?:,? CA)?(?: 9\d{4})?)', desc, re.I)
        og = soup.select_one('meta[property="og:image"]')
        img = og.get('content', '') if og else ''
        if 'empty-state' in img: img = ''
        slug = u.split('/team/')[-1]
        out.append({'name': name, 'addr': am.group(1) if am else '', 'phone': phone, 'email': email, 'web': web, 'desc': desc,
                    'cats': sorted(set(cat_of.get(slug, []) + cat_of.get(quote(slug, safe="'&(),"), []))), 'img': img, 'u': u})
    print('yosemite chamber', len(out))
    return out

def sonora_chamber():
    r = get('https://api.membershipworks.com/v2/directory?_rf=Members&_st=',
            headers={'X-Org': '31050', 'Origin': 'https://sonorachamber.org', 'Referer': 'https://sonorachamber.org/'})
    try: users = r.json().get('usr', [])
    except Exception: users = []
    out = []
    for x in users:
        a = x.get('adr') or {}
        addr = ', '.join(p for p in [a.get('ad1', ''), a.get('cit', ''), ('CA ' + a.get('zip', '')).strip()] if p)
        desc = re.sub(r'\s+', ' ', BeautifulSoup(x.get('pfl') or '', 'html.parser').get_text(' ')).strip()
        out.append({'name': x.get('nam', ''), 'addr': addr, 'town': a.get('cit', ''), 'phone': (x.get('phn') or [''])[0], 'email': '',
                    'web': x.get('web', ''), 'desc': desc, 'cats': [], 'img': (x.get('lgo') or {}).get('s', '')})
    print('sonora chamber', len(out))
    return out

SC_PAGES = {'lodging-hotels-bed-and-breakfast-inns-vacation-rentals-sutter-creek-amador-county': 'lodging',
            'restaurants-sutter-creek-amador-county-dining': 'dining', 'sutter-creek-amador-county-shopping-antiques': 'shopping',
            'sutter-creek-amador-county-shop-art-galleries': 'attractions', 'sutter-creek-amador-county-shopping-clothing-stores': 'shopping',
            'sutter-creek-amador-county-shopping-gifts-home-decor': 'shopping', 'sutter-creek-amador-county-shopping': 'shopping',
            'wineries-sutter-creek-amador-county-wine-country-tasting-tours': 'wine', 'activities-entertainment-sutter-creek-amador-county': 'attractions',
            'activities-things-to-do-sutter-creek-amador-county': 'attractions', 'activities-things-to-do-sutter-creek-amador-county-year-round': 'attractions',
            'sutter-creek-services-beauty-and-health': 'wellness', 'sutter-creek-services-interior-design': 'home',
            'sutter-creek-services-professional-servies': 'pro', 'sutter-creek-services-real-estate': 'realestate',
            'sutter-creek-tours-transportation': 'attractions', 'sutter-creek-services-graphic-website-design': 'pro',
            'sutter-creek-amador-county-conferences-meetings-group-venues': 'events'}

def _sc_listing(p):
    st = p.find('strong')
    return bool(st and p.find('br') and len(st.get_text(strip=True)) < 70 and
                (PH.search(p.get_text()) or re.search(r'\n\s*\d{1,5} \w', p.get_text('\n'))))

def sutter_creek():
    out, seen = [], set()
    for slug, cat in SC_PAGES.items():
        r = get(f'https://suttercreek.org/{slug}/', delay=0.5)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        body = soup.select_one('.post-content') or soup.body
        for t in body(['script', 'style']): t.decompose()
        ps = body.find_all('p')
        for i, p in enumerate(ps):
            if not _sc_listing(p): continue
            name = p.find('strong').get_text(' ', strip=True).strip(' :')
            if re.match(r'(store |open )?hours|phone|email|address|contact', name, re.I): continue
            lines = [l.strip() for l in p.get_text('\n').split('\n') if l.strip()][1:]
            if name.lower() in seen: continue
            seen.add(name.lower())
            links = [a.get('href', '') for a in p.find_all('a')]
            web = next((l for l in links if l.startswith('http')), '')
            email = next((l[7:] for l in links if l.startswith('mailto:')), '')
            addr = ', '.join(l for l in lines[:2] if not PH.search(l) and '@' not in l and not l.startswith('http')
                             and not re.match(r'(Phone|Tel|Email|Fax|www\.)', l, re.I))
            ph = PH.search(p.get_text())
            desc = ''
            for el in ps[i + 1:]:
                if _sc_listing(el): break
                t = re.sub(r'\s+', ' ', el.get_text(' ')).strip()
                if len(t) > 40: desc = (desc + ' ' + t).strip()
                if len(desc) > 900: break
            out.append({'name': name, 'addr': addr, 'phone': ph.group(0) if ph else '', 'email': email, 'web': web,
                        'desc': desc[:1500], 'cats': ['sc:' + cat], 'img': ''})
    print('sutter creek', len(out))
    return out

BROWSER = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
           'Accept': 'application/json, text/html;q=0.9, */*;q=0.8'}

def murphys_ba():
    base = 'https://visitmurphys.com'
    g = lambda u, **k: get(u, headers=BROWSER, **k)
    cats = []
    for pg in range(1, 5):
        r = g(f'{base}/wp-json/wp/v2/categories?per_page=100&page={pg}')
        if not r or not r.ok: break
        try: j = r.json()
        except ValueError: print('murphys non-json', r.status_code, r.text[:120].replace(chr(10), ' ')); break
        if not j: break
        cats += j
    by = {c['id']: c for c in cats}
    root = next((c['id'] for c in cats if c['slug'] == 'directory'), None)
    def top(cid):
        path = []
        while cid in by and cid != root:
            path.append(by[cid]['slug']); cid = by[cid]['parent']
        return path if (cid == root and path) else None
    dirs = [c['id'] for c in cats if top(c['id'])]
    posts, seen = [], set()
    for pg in range(1, 15):
        r = g(f'{base}/wp-json/wp/v2/posts?per_page=100&page={pg}&categories=' + ','.join(map(str, dirs + [root])))
        if not r or not r.ok: break
        try: j = r.json()
        except ValueError: print('murphys non-json', r.status_code, r.text[:120].replace(chr(10), ' ')); break
        if not j: break
        for x in j:
            if x['id'] not in seen: seen.add(x['id']); posts.append(x)
    out = []
    for x in posts:
        name = H.unescape(BeautifulSoup(x['title']['rendered'], 'html.parser').get_text()).strip()
        name = re.sub(r'\s*[-–]\s*(Open Now|Coming Soon|Now Open).*$', '', name, flags=re.I)
        desc = re.sub(r'\s+', ' ', BeautifulSoup(x['content']['rendered'], 'html.parser').get_text(' ')).strip()
        r = g(x['link'], delay=0.3)
        addr = phone = web = ''
        if r and r.ok:
            soup = BeautifulSoup(r.text, 'html.parser')
            art = soup.select_one('article') or soup.body
            for t in art(['script', 'style']): t.decompose()
            txt = re.sub(r'\s+', ' ', art.get_text(' '))
            head = txt.split(desc[:40])[0] if desc[:40] and desc[:40] in txt else txt[:400]
            head = head[-400:]
            am = re.search(r'(\d{1,6} [^,]{3,60}?)\s*,?\s*([A-Z][a-z]+(?: [A-Z][a-z]+)?), CA\s*(9\d{4})?', head)
            if am: addr = f'{am.group(1).strip()}, {am.group(2)}, CA {am.group(3) or ""}'.strip()
            pm = PH.search(head); phone = pm.group(0) if pm else ''
            web = next((a['href'] for a in art.select('a[href]') if a['href'].startswith('http') and 'visitmurphys' not in a['href']
                        and not re.search(r'facebook|twitter|x\.com|whatsapp|tumblr|pinterest|instagram|google|mailto', a['href'])), '')
        cs = sorted({'mba:' + top(cid)[-1] for cid in x.get('categories', []) if top(cid)} |
                    {'mba:' + top(cid)[0] for cid in x.get('categories', []) if top(cid)})
        out.append({'name': name, 'addr': addr, 'phone': phone, 'email': '', 'web': web, 'desc': desc[:1500], 'cats': cs, 'img': ''})
    print('murphys business association', len(out))
    return out

ACBA_PAGES = {'eat': 'dining', 'copy-of-eat': 'drinks', 'copy-of-drink-1': 'pets', 'copy-of-stay': 'shopping', 'copy-of-health-wellness': 'attractions',
              'copy-of-drink': 'lodging', 'copy-of-eat-1': 'events', 'copy-of-event-resources': 'realestate', 'copy-of-construction-real-estate': 'home',
              'copy-of-home-services': 'pro', 'copy-of-shop': 'wellness', 'copy-of-play': 'attractions', 'copy-of-arts-entertainment': 'community',
              'copy-of-stay-1': 'food'}

def angels_camp_ba():
    base = 'https://www.angelscampbusinessassociation.com'
    out, seen = [], set()
    for slug, cat in ACBA_PAGES.items():
        r = get(f'{base}/{slug}', delay=0.5)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        els = soup.select('[data-testid=richTextElement]')
        for i in range(len(els) - 1):
            a, b = els[i], els[i + 1]
            bt = re.sub(r'[​\s]+', ' ', b.get_text(' ')).strip()
            nm = re.sub(r'[​\s]+', ' ', a.get_text(' ')).strip()
            ph = PH.search(bt)
            if not ph or PH.search(nm) or len(nm) > 70 or 'Business Association' in nm or nm.lower() in seen: continue
            seen.add(nm.lower())
            lk = a.find('a', href=True) or b.find('a', href=True)
            web = lk['href'] if lk and lk['href'].startswith('http') and 'angelscampbusiness' not in lk['href'] else ''
            out.append({'name': nm, 'addr': bt[:ph.start()].strip(' ,'), 'phone': ph.group(0), 'email': '', 'web': web, 'desc': '',
                        'cats': ['acba:' + cat], 'img': ''})
    print('angels camp business association', len(out))
    return out

def row_logos(rows, county, prefix):
    os.makedirs(f'logos/{county}', exist_ok=True)
    n = 0
    for x in rows:
        if not x.get('img'): continue
        fn = f"{prefix}-{hashlib.md5(x['name'].encode()).hexdigest()[:10]}.webp"
        if not os.path.exists(f'logos/{county}/{fn}'):
            r = get(x['img'].replace('/v1/fill/', '/v1/fit/'), delay=0.1)
            if not (r and r.ok): continue
            try:
                data, size = to_webp(r.content)
                if min(size) < 40: continue
                open(f'logos/{county}/{fn}', 'wb').write(data); n += 1
            except Exception: continue
        x['logo'] = fn
    print('new logos', prefix, n)

CHAMBER_SOURCES = [('yosemite_chamber', 'raw/yosemitechamber.json', 60, 'tuolumne', 'yc'), ('sonora_chamber', 'raw/sonorachamber.json', 50, 'tuolumne', 'sn'),
                   ('sutter_creek', 'raw/suttercreek.json', 30, 'amador', 'sc'), ('murphys_ba', 'raw/murphysba.json', 60, 'calaveras', 'mb'),
                   ('angels_camp_ba', 'raw/acba.json', 30, 'calaveras', 'ac')]

def chambers():
    for fn, f, n, county, pre in CHAMBER_SOURCES:
        try:
            rows = globals()[fn]()
            row_logos(rows, county, pre)
        except Exception as e:
            print('FAILED', fn, repr(e)); continue
        if len(rows) >= n: json.dump(rows, open(f, 'w'), ensure_ascii=False, indent=0)
        else: print('kept previous', f, len(rows))


def businesses():
    ch = amador_chamber()
    if len(ch) > 200: json.dump(ch, open('raw/chamber.json', 'w'), ensure_ascii=False); chamber_logos(ch)
    va = visit_amador()
    if len(va) > 200: json.dump(va, open('raw/visitamador.json', 'w'), ensure_ascii=False)
    gc = gocalaveras()
    if len(gc) > 200: json.dump(gc, open('raw/gocalaveras.json', 'w'), ensure_ascii=False)
    kc = calaveras_chamber()
    if len(kc) > 100: json.dump(kc, open('raw/calchamber.json', 'w'), ensure_ascii=False)
    vt = visit_tuolumne()
    if len(vt) > 150: json.dump(vt, open('raw/visittuolumne.json', 'w'), ensure_ascii=False)
    tc = tuolumne_chamber()
    if len(tc) > 100: json.dump(tc, open('raw/tcchamber.json', 'w'), ensure_ascii=False)
    chambers()

# ------------------------------------------------------------------ address enrichment
STORE = {'dining', 'drinks', 'wine', 'lodging', 'shopping', 'food', 'attractions', 'wellness', 'pets', 'auto'}
SKIP = re.compile(r'cabin|cottage|farmhouse|getaway|vacation|bungalow|chalet|retreat|trail|river|byway|lake\b|reservoir|driver|tours?\b|taxi|cab\b|limo|truck|band\b|rescue|catering', re.I)
ADDR = re.compile(r'(\d{2,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z0-9][\w\'.]*\s+){0,4}?(?:(?:State |CA )?(?:Highway|Hwy)\.?\s*\d{1,3}|Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Lane|Ln|Way|Blvd|Court|Ct|Place|Pl)\.?(?:,?\s*(?:Suite|Ste|Unit|#)\s*[\w\-]{1,5})?)[,\s]+([A-Z][a-z]+(?: [A-Z][a-z]+)?),?\s+(?:CA|California)\.?\s+(95\d{3})')
def enrich():
    found = json.load(open('raw/enrich.json')) if os.path.exists('raw/enrich.json') else {}
    for c in ['amador', 'calaveras', 'tuolumne']:
        for r in json.load(open(f'build/{c}.json')):
            if r['cat'] not in STORE or r.get('address') or not r.get('website') or SKIP.search(r['name']) or r['name'] in found: continue
            hit = None
            for path in ['', 'contact', 'contact-us', 'visit', 'about']:
                rr = get(r['website'].rstrip('/') + '/' + path, tries=2, delay=0.2)
                if not rr or not rr.ok or 'html' not in rr.headers.get('content-type', ''): continue
                t = text_of(BeautifulSoup(rr.text, 'html.parser'))
                m = ADDR.search(t)
                if m:
                    hit = {'address': f'{m.group(1)}, {m.group(2)}', 'town': m.group(2), 'zip': m.group(3)}; break
            if hit: found[r['name']] = hit
    json.dump(found, open('raw/enrich.json', 'w'), ensure_ascii=False, indent=0)
    print('enriched addresses', len(found))

# ------------------------------------------------------------------ events
MON = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
def first_sentences(t, n=200):
    t = re.sub(r'\s+', ' ', H.unescape(t or '')).strip()
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', t)
    out = ''
    for p in parts:
        if len(out) + len(p) > n and out: break
        out = (out + ' ' + p).strip()
    if len(out) > n: out = out[:n].rsplit(' ', 1)[0] + '...'
    return out.replace('—', ', ')

def parse_mdY(s):
    m = re.match(r'([A-Za-z]{3})[a-z]*\.? (\d{1,2}),? (\d{4})', s.strip())
    return f'{int(m.group(3)):04d}-{MON[m.group(1).lower()]:02d}-{int(m.group(2)):02d}' if m else None

def amador_events(today):
    base = 'https://www.visitamador.com'
    urls = set(u.replace(base, '') for u in locs(get(base + '/sitemap.xml').text) if '/events/20' in u)
    ev = get(base + '/events')
    if ev: urls |= set(re.findall(r'href="(?:https://www\.visitamador\.com)?(/events/20\d\d/[a-z0-9-]+)', ev.text))
    out = []
    sys.path.insert(0, os.path.dirname(__file__))
    from process import find_town
    for u in sorted(urls):
        r = get(base + u, delay=0.3)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        og = soup.select_one('meta[property="og:title"]')
        t = text_of(soup.body)
        m = re.search(r'Date:\s*(.*?)\s*Time:\s*(.*?)\s*Location\(s\):\s*(.*?)\s*(?:Links|Category)', t) or re.search(r'Date:\s*(.*?)\s*(?:Time:|Location)', t)
        if not m: continue
        dates = m.group(1)
        dm = re.match(r'([A-Za-z]{3}\w* \d{1,2})(?:, (\d{4}))?\s*-\s*(?:([A-Za-z]{3}\w* )?(\d{1,2}),? )?(\d{4})?', dates)
        d1 = parse_mdY(dates) if re.match(r'[A-Za-z]{3}\w* \d{1,2}, \d{4}', dates) else None
        d2 = None
        rng = re.match(r'([A-Za-z]{3})\w* (\d{1,2})(?:, (\d{4}))? - ([A-Za-z]{3})\w* (\d{1,2}), (\d{4})', dates)
        if rng:
            y2 = int(rng.group(6)); y1 = int(rng.group(3) or y2)
            d1 = f'{y1:04d}-{MON[rng.group(1).lower()]:02d}-{int(rng.group(2)):02d}'; d2 = f'{y2:04d}-{MON[rng.group(4).lower()]:02d}-{int(rng.group(5)):02d}'
        if not d1: continue
        if (d2 or d1) < today: continue
        if d2 and (datetime.date.fromisoformat(d2) - datetime.date.fromisoformat(d1)).days > 120: continue
        loc = m.group(3) if m.lastindex and m.lastindex >= 3 else ''
        title = (og.get('content') if og else '') or (soup.title.get_text() if soup.title else '')
        title = re.sub(r'\s*[|\-]\s*Visit Amador.*$', '', H.unescape(title)).strip()
        if title.isupper(): title = title.title()
        desc = (re.search(r'Transcript\s*(.*?)\s*(?:Tags|Items|ADD TO|Facebook)', t) or [None, ''])[1]
        venue = re.sub(r'\s*-\s*\(?\d{3}.*$', '', loc).replace(' US', '').strip()
        out.append({'date': d1, **({'end': d2} if d2 and d2 != d1 else {}), 'time': m.group(2).replace(' - ', ' to ') if m.lastindex and m.lastindex >= 3 else '',
                    'title': title, 'venue': re.sub(r',?\s*CA\s*\d{5}.*$', '', venue)[:80] or 'See details', 'town': find_town(loc + ' ' + desc[:200], 'amador') or 'Amador County',
                    'blurb': first_sentences(desc), 'url': base + u})
    return out

def calaveras_events(today):
    base = 'https://www.gocalaveras.com'
    sys.path.insert(0, os.path.dirname(__file__))
    from process import find_town
    out = []
    for u in locs(get(base + '/ajde_events-sitemap.xml').text):
        if u.rstrip('/').endswith('/events'): continue
        r = get(u, delay=0.6)
        if not r or not r.ok: continue
        soup = BeautifulSoup(r.text, 'html.parser')
        og = soup.select_one('meta[property="og:title"]')
        for t in soup(['nav', 'header', 'footer']): t.decompose()
        main = soup.select_one('.evo_event_content, #evcal_single_event, main, article') or soup.body
        x = text_of(main)
        m = re.search(r'(january|february|march|april|may|june|july|august|september|october|november|december)\s*,\s*(\d{4})\s*(.*?)\s*(?<!\d)(\d{1,2})\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(?![a-z])\s*(\d{1,2}:\d{2}\s*[ap]m)?\s*(\d{1,2}:\d{2}\s*[ap]m)?', x, re.I)
        if not m: continue
        mon = MON[m.group(5).lower()]; y = int(m.group(2))
        if mon < MON[m.group(1)[:3].lower()]: y += 1
        d = f'{y:04d}-{mon:02d}-{int(m.group(4)):02d}'
        if d < today: continue
        venue_addr = re.sub(r'^This is a repeating event\s*', '', m.group(3), flags=re.I)
        venue_addr = re.sub(r'^(january|february|march|april|may|june|july|august|september|october|november|december)?\s*\d{0,2}\s*,?\s*\d{4}\s*', '', venue_addr, flags=re.I)
        if find_town(venue_addr, 'amador') and not find_town(venue_addr, 'calaveras'): continue
        title = H.unescape((og.get('content') if og else '') or '').split(' - ')[0].strip() or x.split(' ' + m.group(1))[0][:90]
        if title.isupper(): title = re.sub(r"\b(\w)(\w*)", lambda k: k.group(1) + k.group(2).lower(), title)
        tm = re.search(r'Time\s*\(\w+\)\s*([^L]*?)(?:\s+Location|$)', x)
        desc = (re.search(r'Event Details\s*(.*?)(?:Event Details|Time \(|$)', x) or [None, ''])[1]
        venue = re.split(r'\d', venue_addr, 1)[0].strip() or venue_addr[:60]
        out.append({'date': d, 'time': (tm.group(1).strip() if tm else (m.group(6) or '') + (' to ' + m.group(7) if m.group(7) else '')).replace(' - ', ' to '),
                    'title': title, 'venue': venue[:80], 'town': find_town(venue_addr, 'calaveras') or 'Calaveras County', 'blurb': first_sentences(desc), 'url': u})
    return out

def events():
    today = datetime.date.today().isoformat()
    horizon = (datetime.date.today() + datetime.timedelta(days=200)).isoformat()
    os.makedirs('build', exist_ok=True)
    for c, fn in [('amador', amador_events), ('calaveras', calaveras_events), ('tuolumne', tuolumne_events)]:
        try:
            ev = fn(today)
        except Exception as e:
            print(c, 'events failed', e); continue
        from extra_events import manual_events, casino_events, community_events, dedupe
        if len(ev) < 5 and os.path.exists(f'raw/events_{c}.json'):
            # the tourism calendar came back (nearly) empty: keep yesterday's listings instead of wiping them
            prev = [e for e in json.load(open(f'raw/events_{c}.json')) if not e.get('src') and (e.get('end') or e['date']) >= today]
            if len(prev) > len(ev):
                print(c, 'calendar returned', len(ev), 'events; keeping', len(prev), 'from the last good run')
                ev = prev
        ev += casino_events(c, get, today, horizon)
        ev += community_events(c, get, today, horizon)
        ev += manual_events(c, today, horizon)
        uniq = dedupe([e for e in ev if e['date'] <= horizon and e['title']])
        if len(uniq) >= 3:
            json.dump(uniq, open(f'build/events_{c}.json', 'w'), ensure_ascii=False, indent=0)
            json.dump(uniq, open(f'raw/events_{c}.json', 'w'), ensure_ascii=False, indent=0)
        print(c, 'events', len(uniq))


# ------------------------------------------------------------------ Tuolumne (Visit Tuolumne County events)
WD = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
def vt_event_rows(title, t, url, web, today, horizon):
    """Turn one Visit Tuolumne event page into calendar rows. Explicit date lists become one row per date,
    weekly patterns become one row per matching day inside the horizon, everything else becomes a date range."""
    import datetime as dt
    from process import find_town
    t = re.sub(r'([A-Za-z])(\d{3,})', r'\1 \2', t)
    t = re.sub(r'\s+:', ':', t)  # the page now renders labels as 'Starts :'
    g = lambda rx: (re.search(rx, t) or [None, ''])[1].strip()
    def d(s):
        try: return dt.datetime.strptime(s.strip(), '%B %d, %Y').date()
        except Exception: return None
    st, en = d(g(r'Starts:\s*([A-Za-z]+ \d{1,2}, \d{4})')), d(g(r'Ends:\s*([A-Za-z]+ \d{1,2}, \d{4})'))
    if not st: return []
    en = en or st
    occ = g(r'Occurs:\s*(.*?)\s*Time:')
    tm = g(r'Time:\s*(.*?)(?:Admission:|Location:)').replace(' - ', ' to ').replace('-', ' to ')
    loc = g(r'Location:\s*(.*?)(?:Event Type:|View Website|Produced By:|$)')
    desc = g(r'^Back to Events .*?\s(.*?)\s*Starts:')
    town = find_town(loc, 'tuolumne') or 'Tuolumne County'
    venue = re.sub(r'^(Sonora|Columbia|Jamestown|Tuolumne|Groveland|Twain Harte|Mi Wuk/Sugar Pine|Mi-Wuk Village|Pinecrest)', '', loc).strip(' ,') or loc
    base = {'title': title, 'time': '' if tm.lower() in ('varies', 'days & times vary') else tm, 'venue': venue[:80] or 'See details', 'town': town,
            'blurb': first_sentences(desc), 'url': web or ('https://www.visittuolumne.com' + url)}
    lo, hi = max(st, today), min(en, horizon)
    if hi < lo: return []
    dates = [dt.datetime.strptime(x, '%m/%d/%Y').date() for x in re.findall(r'\d{2}/\d{2}/\d{4}', occ)]
    if dates: return [{**base, 'date': x.isoformat()} for x in dates if lo <= x <= hi]
    days = [i for i, w in enumerate(WD) if re.search(w, occ, re.I)]
    if days and len(days) < 5:
        out, x = [], lo
        while x <= hi:
            if x.weekday() in days: out.append({**base, 'date': x.isoformat()})
            x += dt.timedelta(days=1)
        return out
    m2 = re.search(r'(First|Second|Third|Fourth) (\w+day) of every', occ, re.I)
    if m2:
        n = ['first', 'second', 'third', 'fourth'].index(m2.group(1).lower()); wd = WD.index(m2.group(2).lower()); out = []
        y, mo = lo.year, lo.month
        while dt.date(y, mo, 1) <= hi:
            first = dt.date(y, mo, 1); x = first + dt.timedelta(days=(wd - first.weekday()) % 7 + 7 * n)
            if lo <= x <= hi: out.append({**base, 'date': x.isoformat()})
            mo += 1
            if mo > 12: y, mo = y + 1, 1
        return out
    if (en - st).days > 120: return []
    if (en - st).days <= 1: return [{**base, 'date': st.isoformat(), **({'end': en.isoformat()} if en != st else {})}]
    return [{**base, 'date': st.isoformat(), 'end': en.isoformat()}]

def tuolumne_events(today):
    import datetime as dt
    base = 'https://www.visittuolumne.com'
    links = []
    for s in range(0, 400, 10):
        r = get(f'{base}/events?s={s}', delay=0.4)
        if not r: break
        new = [l for l in re.findall(r'href="((?:https://www\.visittuolumne\.com)?/eventdetail/[^"]+)"', r.text)]
        new = [l.replace(base, '') for l in new if l.replace(base, '') not in links]
        if not new and s > 40: break
        links += list(dict.fromkeys(new))
    r0 = get(f'{base}/events?s=0', delay=0.4)
    print('  visittuolumne listing:', r0.status_code if r0 is not None else 'no response', len(r0.text) if r0 is not None else 0, '| event links:', len(links))
    tdy = dt.date.fromisoformat(today); horizon = tdy + dt.timedelta(days=200); out = []
    stat = {'ok': 0, 'bad': 0}
    for u in dict.fromkeys(links):
        r = get(base + u, delay=0.4)
        if not r or not r.ok:
            stat['bad'] += 1; continue
        stat['ok'] += 1
        soup = BeautifulSoup(r.text, 'html.parser')
        for x in soup(['script', 'style', 'nav', 'header', 'footer']): x.decompose()
        main = soup.select_one('#main-content') or soup.body
        h = main.select_one('h1, h2'); t = re.sub(r'\s+', ' ', main.get_text(' '))
        t = t[t.find('Back to Events'):]
        web = next((a['href'] for a in main.select('a[href]') if re.match(r'https?:', a['href']) and not re.search(r'visittuolumne|facebook|google', a['href'])), '')
        rows = vt_event_rows(h.get_text(strip=True) if h else '', t, u, web, tdy, horizon)
        if not rows and stat.get('shown', 0) < 2:
            stat['shown'] = stat.get('shown', 0) + 1
            print('  no rows from', u)
        out += rows
    print('  visittuolumne detail pages ok/failed:', stat['ok'], stat['bad'], '| rows:', len(out))
    return out

if __name__ == '__main__':
    {'events': events, 'businesses': businesses, 'chambers': chambers, 'icons': site_icons, 'enrich': enrich}[sys.argv[1]]()
