"""Scrapers for the Gold Country Directory. Run by GitHub Actions.

  python scripts/scrape.py events       daily: Visit Amador + GoCalaveras events -> build/events_<county>.json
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
            r = S.get(url, timeout=30, **kw)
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
    for c in ['amador', 'calaveras']:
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

def businesses():
    ch = amador_chamber()
    if len(ch) > 200: json.dump(ch, open('raw/chamber.json', 'w'), ensure_ascii=False); chamber_logos(ch)
    va = visit_amador()
    if len(va) > 200: json.dump(va, open('raw/visitamador.json', 'w'), ensure_ascii=False)
    gc = gocalaveras()
    if len(gc) > 200: json.dump(gc, open('raw/gocalaveras.json', 'w'), ensure_ascii=False)
    kc = calaveras_chamber()
    if len(kc) > 100: json.dump(kc, open('raw/calchamber.json', 'w'), ensure_ascii=False)

# ------------------------------------------------------------------ address enrichment
STORE = {'dining', 'drinks', 'wine', 'lodging', 'shopping', 'food', 'attractions', 'wellness', 'pets', 'auto'}
SKIP = re.compile(r'cabin|cottage|farmhouse|getaway|vacation|bungalow|chalet|retreat|trail|river|byway|lake\b|reservoir|driver|tours?\b|taxi|cab\b|limo|truck|band\b|rescue|catering', re.I)
ADDR = re.compile(r'(\d{2,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z0-9][\w\'.]*\s+){0,4}?(?:(?:State |CA )?(?:Highway|Hwy)\.?\s*\d{1,3}|Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Lane|Ln|Way|Blvd|Court|Ct|Place|Pl)\.?(?:,?\s*(?:Suite|Ste|Unit|#)\s*[\w\-]{1,5})?)[,\s]+([A-Z][a-z]+(?: [A-Z][a-z]+)?),?\s+(?:CA|California)\.?\s+(95\d{3})')
def enrich():
    found = json.load(open('raw/enrich.json')) if os.path.exists('raw/enrich.json') else {}
    for c in ['amador', 'calaveras']:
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
    for c, fn in [('amador', amador_events), ('calaveras', calaveras_events)]:
        try:
            ev = fn(today)
        except Exception as e:
            print(c, 'events failed', e); continue
        ev = [e for e in ev if e['date'] <= horizon and e['title']]
        seen, uniq = set(), []
        for e in sorted(ev, key=lambda e: (e['date'], e['title'])):
            k = (e['date'], e['title'].lower())
            if k in seen: continue
            seen.add(k); uniq.append(e)
        if len(uniq) >= 3:
            json.dump(uniq, open(f'build/events_{c}.json', 'w'), ensure_ascii=False, indent=0)
            json.dump(uniq, open(f'raw/events_{c}.json', 'w'), ensure_ascii=False, indent=0)
        print(c, 'events', len(uniq))

if __name__ == '__main__':
    {'events': events, 'businesses': businesses, 'icons': site_icons, 'enrich': enrich}[sys.argv[1]]()
