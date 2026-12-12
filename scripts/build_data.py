import json, re, collections, os, shutil
from process import *

def rec(**k):
    base = dict(name='', town='', cat='', phone='', hours='', email='', website='', address='', intro='', logo='',
                src=[], desc='', facebook='', instagram='')
    base.update(k)
    return base

def merge_into(store, r):
    key = norm_name(r['name'])
    if r.get('aka') and norm_name(r['aka']) in store and key not in store:
        key = norm_name(r['aka'])   # listings.csv rename: 'aka' is the name the sources still use
    ph = re.sub(r'\D', '', r['phone'])
    hit = store.get(key)
    if not hit and ph:
        for v in store.values():
            if ph and re.sub(r'\D', '', v['phone']) == ph and (norm_name(v['name'])[:5] == key[:5] or key[:6] in norm_name(v['name']) or norm_name(v['name'])[:6] in key):
                hit = v
                break
    if not hit:
        store[key] = r
        return
    if r.get('override'):
        # listings.csv rows are updates the business sent us: their details replace what the public sources say
        for f in ['name', 'town', 'phone', 'hours', 'email', 'website', 'address', 'facebook', 'instagram']:
            if r.get(f):
                hit[f] = r[f]
        if r['desc']:
            hit['desc'] = r['desc']
        hit['override'] = True
        if r.get('cat_hint'):
            hit['cat_hint'] = r['cat_hint']
            hit['cat_forced'] = True
    for f in ['town', 'phone', 'hours', 'email', 'website', 'address', 'logo', 'facebook', 'instagram']:
        if not hit.get(f) and r.get(f):
            hit[f] = r[f]
    if len(r['desc']) > len(hit['desc']) and not hit.get('override'):
        hit['desc'] = r['desc']
    hit['src'] = sorted(set(hit['src'] + r['src']))
    if r.get('cat_hint') and not hit.get('cat_hint'):
        hit['cat_hint'] = r['cat_hint']

# ======================================================== AMADOR
def build_amador():
    store = {}
    ch = json.load(open('raw/chamber.json'))
    logos = set(os.path.splitext(f)[0][3:] for f in os.listdir('logos/amador'))
    for x in ch:
        name = clean(x['n'])
        if not name or EXCLUDE_NAME.search(name):
            continue
        addr = clean(x.get('addr', ''))
        addr = re.sub(r'^Physical\s*', '', addr)
        if OUT_OF_AREA.search(addr):
            continue
        town = find_town(addr, 'amador')
        a = re.sub(r'\s+(Jackson|Sutter Creek|Ione|Plymouth|Amador City|Pine Grove|Pioneer|Volcano|Drytown|Fiddletown|Martell|Silver Lake)\s+CA\s+\d{5}.*$', '', addr)
        web = x.get('web', '')
        email = ''
        if web.startswith('mailto:'):
            email = web[7:]
            web = ''
        r = rec(name=name, town=town, phone=fmt_phone(x.get('ph', '')), website=fmt_web(web), email=email,
                address=tidy_addr(a, town) if re.search(r'\d', a) else '', desc=clean(x.get('desc', '')),
                logo=('ch-' + x['slug'] + '.webp') if x.get('slug') in logos else '', src=['Amador County Chamber'])
        r['cat_hint'] = []
        merge_into(store, r)
    va = json.load(open('raw/visitamador.json'))
    for x in va:
        name = clean(x.get('title') or x.get('nm', ''))
        name = re.sub(r'\s+of Transcript$', '', name)
        if not name or EXCLUDE_NAME.search(name) or re.search(r'chamber of commerce|visit amador|farmers market|wine on (49|main)|amador vintners', name, re.I):
            continue
        blob = ' '.join([x.get('bi', ''), x.get('loc', ''), x.get('body', ''), x.get('cat', '')])
        if OUT_OF_AREA.search(x.get('loc', '') + ' ' + x.get('bi', '')):
            continue
        cats = [c.strip() for c in re.split(r',|Explore|Eat|Stay', re.sub(r'Links.*$|Website.*$|Location\(s\).*$', '', x.get('cat', ''))) if c.strip()]
        cats += [c.strip() for c in re.findall(r'Category\(s\):\s*(?:Explore|Eat|Stay)?\s*([A-Za-z &/]+)', x.get('body', ''))]
        phone = ''
        m = re.search(r'Phone:?\s*(\(?\d{3}\)?[\s.\-]*\d{3}[\s.\-]*\d{4})', blob) or PHONE_RE.search(x.get('loc', '')) or PHONE_RE.search(blob)
        if m: phone = fmt_phone(m.group(1) if m.lastindex else m.group(0))
        em = EMAIL_RE.search(x.get('mail', '') + ' ' + blob)
        email = em.group(0) if em and 'visitamador' not in em.group(0).lower() else ''
        web = x.get('web', '')
        if not web:
            m = re.search(r'Website\s+(\S+)', x.get('bi', '') + ' ' + x.get('loc', '') + ' ' + x.get('cat', ''))
            web = m.group(1) if m else ''
        if not web:
            m = re.search(r'Links\s+(https?://\S+)', x.get('loc', '') + ' ' + x.get('cat', ''))
            web = m.group(1) if m else ''
        m = re.search(r'Address\s+(.+?)(?:\s+Be A Fan|\s+Website|$)', x.get('bi', '') + ' ' + x.get('loc', ''))
        addr, town = '', ''
        if m:
            addr = m.group(1)
            town = find_town(addr, 'amador')
            addr = re.sub(r',?\s*(Jackson|Sutter Creek|Ione|Plymouth|Amador City|Pine Grove|Pioneer|Volcano|Drytown|Fiddletown|Kirkwood),?\s*(CA|Ca)?,?\s*\d{0,5}.*$', '', addr)
        if not addr:
            addr, town2 = extract_address(x.get('loc', '') + ' ' + x.get('body', ''), 'amador')
            town = town or town2
        if not town:
            town = find_town(x.get('loc', '') + ' ' + x.get('body', '') + ' ' + x.get('bi', ''), 'amador')
        hours = extract_hours(x.get('bi', ''), x.get('loc', ''), x.get('body', ''))
        r = rec(name=name, town=town, phone=phone, email=email, website=fmt_web(web), hours=hours,
                address=tidy_addr(addr, town), desc=clean(x.get('body', '')), src=['Visit Amador'])
        r['cat_hint'] = cats
        merge_into(store, r)
    return finalize(store, 'amador', 'Amador County')

# ======================================================== CALAVERAS
def build_calaveras():
    store = {}
    gc = json.load(open('raw/gocalaveras.json'))
    for x in gc:
        path = x['p'].strip('/').split('/')
        pc = path[1] if len(path) > 2 else ''
        if pc in ('festivals-events',):
            continue
        name = clean(re.sub(r'\s*[-|].*$', '', html.unescape(x.get('og') or x.get('title') or '')))
        if re.search(r'too many requests|^429', name, re.I):
            name = ''
        name = re.split(r'\s*:\s', name)[0]
        if not name or len(name) < 3 or len(name) > 48 or re.search(r'\b(is|are|offers|has)\b', name):
            name = path[-1].replace('-', ' ').title()
        if EXCLUDE_NAME.search(name) or re.search(r'wineries map|business association|visitors? bureau|chamber of commerce', name, re.I):
            continue
        t = clean(x.get('txt', ''))
        if OUT_OF_AREA.search(t[:120]):
            continue
        # leading address: text up to website or phone
        lead = t[:160]
        m = re.match(r'(.+?)\s+(?:\S+\.(?:com|net|org|us|biz|info|wine)\S*|\(\d{3}\)|Hours|\d\.\d\s)', lead)
        addr = m.group(1) if m else ''
        if not re.search(r'\d', addr) or len(addr) > 90:
            addr = ''
        town = find_town(addr or t[:200], 'calaveras')
        if addr:
            addr = re.sub(r',?\s*(' + '|'.join(CAL_TOWNS) + r')\s*,?\s*(CA|California)?\s*(9\d{4})?\s*(,?\s*USA)?\s*$', '', addr, flags=re.I).strip(' ,')
        hours = ''
        desc = t
        hm = re.search(r'Hours Open:.*?Sunday:\s*(?:Closed|Open 24 hours|[\d:]+\s*(?:[AP]M)?\s*[-\u2013]\s*[\d:]+\s*[AP]M)', t)
        if hm:
            hours = hm.group(0)[len('Hours Open:'):]
            desc = t[hm.end():]
        else:
            hm2 = re.search(r'Hours Open:\s*(.{4,120}?(?:pm|PM|Closed)(?:\s*Closed [A-Za-z ,&]+?(?=\s[A-Z][a-z]+\s))?)', t)
            if hm2:
                hours = hm2.group(1)
                desc = t[hm2.end():]
            else:
                desc = re.sub(r'^.{0,140}?\(\d{3}\) \d{3}-\d{4}\s*(\d\.\d\s*)?', '', t)
        _pm = PHONE_RE.search(t[:260])
        r = rec(name=name, town=town, phone=fmt_phone(x.get('tel', '') or (_pm.group(0) if _pm else '')),
                email=x.get('mail', '') if '@' in x.get('mail', '') else '', website=fmt_web(x.get('web', '')),
                hours=compress_hours(hours), address=tidy_addr(addr, town), desc=desc, src=['GoCalaveras'])
        r['cat_hint'] = [pc]
        merge_into(store, r)
    kc = json.load(open('raw/calchamber.json'))
    for x in kc:
        L = [clean(s) for s in x['L']]
        name = L[0]
        if EXCLUDE_NAME.search(name) or re.search(r'^amador (plumbing|college)|jackson rancheria|main street theatre works|amador & calaveras|amador and calaveras', name, re.I):
            continue
        web = next((s for s in L[1:6] if re.match(r'^(https?://|www\.)', s, re.I) and 'contact' not in s.lower()), '')
        ph = next((s for s in L[1:7] if PHONE_RE.fullmatch(re.sub(r'^(Call or text:?)\s*', '', s).strip()) or re.match(r'^\(?\d{3}\)?[\s.\-]\d{3}[\s.\-]\d{4}', s)), '')
        em = next((s for s in L[1:7] if EMAIL_RE.fullmatch(s.strip())), '')
        addr_lines = [s for s in L[1:8] if re.search(r'\b(CA|California)\b\s*9\d{4}|\b9\d{4}\b', s) or re.match(r'^\d+ [A-Z]', s)]
        addr_full = ' '.join(addr_lines[:2])
        if OUT_OF_AREA.search(addr_full):
            continue
        town = find_town(addr_full + ' ' + ' '.join(L[1:9]), 'calaveras')
        street = ''
        if addr_lines and re.match(r'^\d', addr_lines[0]):
            street = re.sub(r',?\s*(' + '|'.join(CAL_TOWNS) + r')\s*,?\s*(CA|California)?\s*(9\d{4})?\s*(,?\s*USA)?\s*$', '', addr_lines[0], flags=re.I).strip(' ,')
        desc = ' '.join(s for s in L[1:] if len(s) > 40 and not s.startswith('http'))
        r = rec(name=name, town=town, phone=fmt_phone(ph), email=em, website=fmt_web(web), address=tidy_addr(street, town),
                desc=desc, src=['Calaveras County Chamber'])
        r['cat_hint'] = [x['c']]
        merge_into(store, r)
    return finalize(store, 'calaveras', 'Calaveras County')

# ======================================================== TUOLUMNE
def build_tuolumne():
    store = {}
    vt = json.load(open('raw/visittuolumne.json'))
    for x in vt:
        card = clean(x.get('card', '')).replace(' VIEW DETAILS', '').replace(' WEBSITE', '')
        m = re.search(r'\s(\d{1,6} [A-Z0-9][^,]*,|P\.?O\.? Box[^,]*,|(?:' + '|'.join(TUO_TOWNS + CAL_TOWNS + ['Oakdale', 'Modesto', 'Mariposa']) + r')\s*,\s*CA|\s[A-Z][a-z]+/[A-Z][a-z ]+,\s*CA)', card)
        name = clean(card[:m.start()] if m else re.split(r'\s-?\d{2,3}\.\d{3,}', x['t'])[0][:80]).strip(' ,')
        name = re.sub(r'\s+-?\d{2,3}\.\d{3,}.*$', '', name)
        name = re.sub(r'\s+(P\.?\s?O\.?\s?BOX\s*\d+|CA WEBSITE.*|[A-Z][a-z]+/[A-Z][a-z ]+, CA.*)$', '', name, flags=re.I)
        if not name or EXCLUDE_NAME.search(name): continue
        rest = card[m.start():] if m else ''
        zm = re.search(r'(.*?\b(?:CA|California)\s*(9\d{4})?)', rest)
        addr_full = zm.group(1).strip() if zm else rest[:80]
        if TUO_OUT.search(addr_full) or re.search(r'calaveras|murphys|big trees', name, re.I): continue
        town = find_town(addr_full, 'tuolumne') or find_town(x['t'][:300], 'tuolumne')
        if not town and not re.search(r'tuolumne', addr_full + name, re.I): continue
        street = re.match(r'\s*(\d{1,6} [^,]+)', addr_full)
        ph = PHONE_RE.search(rest)
        dm = re.search(r'DESCRIPTION (.*?)(?: AMENITIES| Events [A-Z]| Click to View Map|$)', x['t'])
        desc = re.sub(r'^[A-Z][A-Za-z &/]{2,30}:\s*', '', dm.group(1)) if dm else ''
        r = rec(name=name, town=town, phone=fmt_phone(x.get('tel') or (ph.group(0) if ph else '')), email=x.get('mail', '') if '@' in x.get('mail', '') else '',
                website=fmt_web(x.get('web', '')), address=tidy_addr(street.group(1) if street else '', town), desc=clean(desc), src=['Visit Tuolumne County'])
        r['cat_hint'] = ['vt' + c for c in x.get('cats', '').split(',') if c]
        merge_into(store, r)
    tc = json.load(open('raw/tcchamber.json'))
    for x in tc:
        name = clean(re.sub(r'\s*\|\s*Tuolumne Chamber.*$', '', x.get('title', '')))
        if not name or EXCLUDE_NAME.search(name) or re.search(r"^(mcdonald'?s\b|taco bell|carl.s jr|walmart|home depot|lowe.s|safeway|save mart|starbucks|jack in the box|burger king|subway$|chevron|shell( gas| station)?$|arco( am ?/?pm)?$|7-eleven|cvs|rite aid|o.reilly|autozone|verizon|at&t|comcast|wells fargo|bank of america|chase( bank)?$|us bank)", name, re.I): continue
        t = x['t'].replace(name, ' ', 1)
        am = re.search(r'Address:\s*(.*?)(?=Phone Number:|Website:|Email:|Directions|Previous Business|$)', t)
        addr_full = clean(am.group(1)) if am else ''
        if TUO_OUT.search(addr_full): continue
        pm = re.search(r'Phone Number:\s*([\d()\-. ]{10,16})', t)
        links = x.get('links', [])
        web = next((l for l in links if re.match(r'https?:', l) and not re.search(r'google\.com/maps|facebook|instagram|yelp|linkedin|twitter|tiktok|youtube', l)), '')
        em = next((l[7:].split('?')[0] for l in links if l.startswith('mailto:')), '')
        town = find_town(addr_full, 'tuolumne') or find_town(t[:400], 'tuolumne')
        street = re.match(r'\s*(\d{1,6} [^,]+)', addr_full)
        desc = clean(re.split(r'Address:|Phone Number:|Website:', t)[0])
        desc = re.sub(r'^(.{20,140}?)\1', r'\1', desc)
        r = rec(name=name, town=town, phone=fmt_phone(pm.group(1) if pm else ''), email=em, website=fmt_web(web),
                address=tidy_addr(street.group(1) if street else '', town), desc=desc, src=['Tuolumne County Chamber'])
        r['cat_hint'] = x.get('c', '').split(',')
        merge_into(store, r)
    return finalize(store, 'tuolumne', 'Tuolumne County')

ROAD_TOWN = {'amador': [(r'Shenandoah (Rd|Road|School)|Steiner R|Bell R|Upton R|Fiddletown R|Plymouth', 'Plymouth'),
                        (r'Ridge R(oa)?d|Sutter Creek', 'Sutter Creek'), (r'Jackson Gate|Jackson', 'Jackson'),
                        (r'Volcano', 'Volcano'), (r'Ione|Camanche|Buena Vista R', 'Ione'), (r'Pine Grove', 'Pine Grove'),
                        (r'Pioneer|Bear River|Silver Lake|Highway 88 .*Pioneer', 'Pioneer'), (r'Amador City', 'Amador City'),
                        (r'Drytown', 'Drytown'), (r'Kirkwood', 'Kirkwood')],
             'calaveras': [(r'Murphys', 'Murphys'), (r'Angels Camp', 'Angels Camp'), (r'Arnold', 'Arnold'),
                           (r'Valley Springs|Lake Hogan|New Hogan', 'Valley Springs'), (r'Copperopolis|Lake Tulloch', 'Copperopolis'),
                           (r'San Andreas', 'San Andreas'), (r'Mokelumne Hill|Moke Hill', 'Mokelumne Hill'), (r'West Point', 'West Point')],
             'tuolumne': [(r'Mono Way|Washington St|Sonora|Greenley|Stockton St', 'Sonora'), (r'Columbia', 'Columbia'), (r'Jamestown|Main St.*Jamestown', 'Jamestown'),
                          (r'Twain Harte|Joaquin Gully', 'Twain Harte'), (r'Groveland|Highway 120|Hwy 120|Evergreen', 'Groveland'), (r'Pinecrest|Strawberry|Dodge Ridge', 'Pinecrest'),
                          (r'Tuolumne Rd|Tuolumne City', 'Tuolumne')]}
ICONS = set(json.load(open('raw/icons_final.json')))
ENRICH = json.load(open('raw/enrich.json')) if os.path.exists('raw/enrich.json') else {}
OVERRIDE = [
 (r'savvy ninja|ledger dispatch|^sagebrook ledger', 'pro'), (r'barber', 'wellness'), (r'harrah', 'drinks'), (r'cinema|theat(er|re)\b', 'attractions'),
 (r'community center', 'community'), (r'mistress mine boutique|lava dog|gun vault', 'shopping'),
 (r'^acorn ridge|casino', 'drinks'), (r'aireserv|aire serv|brooks & done|tqi services', 'home'), (r'brizendine|o.connor woods|assistcare|body & mind|pilates', 'wellness'),
 (r'^plate 88|plymouth hotel kitchen|saluti', 'dining'), (r'house of mane', 'wellness'), (r'fast gas', 'auto'),
 (r'assembly of god|arts council|visitors center', 'community'), (r'blonde desperado|sophisticated picker|old hotel antiques|general stor', 'shopping'),
 (r'pet resort|canine clipper|bark busters', 'pets'), (r'sanders partnership|daneri mortuary|mother lode monument|cruise planners|above & beyond travel|escapades4you|magically wicked|travel consu', 'pro'),
 (r'^sequoia woods country club$|guitar gods|foothill funhouse|marina|whitewater|rafting|railtown|ski|snowplay|stable', 'attractions'), (r'^ironstone', 'wine'),
]
DROP = re.compile(r'(^arnold$|^airport day|turkey trot|lecture series|department of|dept\.? of|environmental health|board of supervisors|public works|^county of|^city of|^lake alpine|mosquito lakes|spicer reservoir|union reservoir|429 too many|business info|visit amador|tractor supply|comcast|t-mobile|us bank|calaveras ranger station)', re.I)
# ======================================================== town chambers and business associations
EXTRA = {'amador': [('raw/suttercreek.json', 'Sutter Creek Business & Professional Association')],
         'calaveras': [('raw/murphysba.json', 'Murphys Business Association'), ('raw/acba.json', 'Angels Camp Business Association')],
         'tuolumne': [('raw/yosemitechamber.json', 'Yosemite Chamber of Commerce'), ('raw/sonorachamber.json', 'Sonora Chamber of Commerce')]}
# Non-membership sources (scripts/opendata.py), merged after the chambers so member details win
OPEN = [('gnamed', 'Google'), ('google', 'Google'), ('osm', 'OpenStreetMap'), ('abc', 'California ABC liquor licenses'), ('cslb', 'California Contractors State License Board')]
for _c in EXTRA:
    EXTRA[_c] += [(f'raw/{k}_{_c}.json', label) for k, label in OPEN]
DEFAULT_TOWN = {'raw/suttercreek.json': 'Sutter Creek', 'raw/murphysba.json': 'Murphys', 'raw/acba.json': 'Angels Camp'}
CHAIN = re.compile(r"^(mcdonald'?s\b|round table|taco bell|carl.s jr|walmart|wal-mart|home depot|lowe.s|safeway|save mart|starbucks|jack in the box|burger king|subway$|chevron|shell( gas| station)?$|arco( am ?/?pm)?$|7-eleven|cvs|rite aid|o.reilly|autozone|verizon|at&t|comcast|wells fargo|bank of america|chase( bank)?$|us bank|aaa\b|dollar general|dollar tree|grocery outlet|raley|kfc|pizza hut|domino|little caesar|wendy'?s|arby|sonic drive|denny'?s|dutch bros|tractor supply|big 5|harbor freight|napa auto|the ups store|ups store|fedex|usps|united states postal|t-mobile|circle k|valero|76$|union 76|beacon$|speedway$|holiday station|ampm|am/pm|walgreens|mountain mike|panda express|jamba|baskin|dairy queen|a&w|el pollo loco|chipotle|petco|rent-a-center|aaron'?s|goodwill|h&r block|jackson hewitt|dmv\b|social security)", re.I)

CAT_WORDS = {k: k for k, _ in CATS} | {label.lower(): k for k, label in CATS}
def manual_logo(name, county):
    # A logo for a hand-added listing lives at logos/manual/<name-slug>.webp; it is copied into each county's logo folder
    import shutil
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    src = f'logos/manual/{slug}.webp'
    if not os.path.exists(src): return ''
    os.makedirs(f'logos/{county}', exist_ok=True)
    shutil.copy(src, f'logos/{county}/mn-{slug}.webp')
    return f'mn-{slug}.webp'

def manual_rows(county):
    # listings.csv: businesses added by hand (no public data source has them)
    import csv
    if not os.path.exists('listings.csv'): return []
    out = []
    for r in csv.DictReader(open('listings.csv', encoding='utf-8')):
        if not (r.get('name') or '').strip(): continue
        town = (r.get('town') or '').strip()
        also = [c.strip().lower() for c in re.split(r'[,;/ ]+', r.get('counties') or '') if c.strip()]
        addr = (r.get('address') or '').strip()
        if not find_town(town, county):
            if county not in also and 'all' not in also: continue
            town, addr = '', ''   # serves this county from elsewhere: list it countywide, without the street address
        cat = CAT_WORDS.get((r.get('category') or '').strip().lower(), '')
        fb = (r.get('facebook') or '').strip()
        if fb and not fb.startswith('http'):
            fb = 'https://www.facebook.com/' + fb.lstrip('@').strip('/')
        ig = (r.get('instagram') or '').strip()
        if ig and not ig.startswith('http'):
            ig = 'https://www.instagram.com/' + ig.lstrip('@').strip('/')
        out.append({'name': r['name'].strip(), 'aka': (r.get('aka') or '').strip(), 'town': town, 'addr': ', '.join(x for x in (addr, town) if x),
                    'phone': r.get('phone', ''), 'web': r.get('website', ''), 'email': (r.get('email') or '').strip().lower(), 'facebook': fb, 'instagram': ig,
                    'desc': (r.get('description') or '').strip(), 'cats': ['gcd:' + cat] if cat else [], 'countywide': not town, 'logo': manual_logo(r['name'], county)})
    return out

def merge_extra(store, county):
    for f, src in [('listings.csv', 'Added by Gold Country Local')] + EXTRA[county]:
        if f != 'listings.csv' and not os.path.exists(f): continue
        for x in (manual_rows(county) if f == 'listings.csv' else json.load(open(f))):
            name = clean(x.get('name', ''))
            if not name or EXCLUDE_NAME.search(name) or CHAIN.search(name) or re.search(r'chamber of commerce|visitors? bureau|^visit [a-z]+', name, re.I): continue
            addr = clean(x.get('addr', ''))
            town = find_town(x.get('town', '') + ' ' + addr, county)
            if not town:
                if addr and re.search(r'\b(CA|California)\b|\d{5}|[A-Z][a-z]+$', addr) and not DEFAULT_TOWN.get(f):
                    continue  # has an address, and it is outside the county
                town = find_town(x.get('desc', '')[:500], county) or DEFAULT_TOWN.get(f, '')
                if not town and county == 'tuolumne' and f.endswith('yosemitechamber.json'): continue
            street = re.match(r'\s*(\d{1,6} [^,]+)', addr)
            logo = x.get('logo', '') if x.get('logo') and os.path.exists(f'logos/{county}/{x["logo"]}') else ''
            r = rec(name=name, town=town, phone=fmt_phone(x.get('phone', '')), email=x.get('email', ''), website=fmt_web(x.get('web', '')),
                    address=tidy_addr(street.group(1) if street else '', town), desc=clean(x.get('desc', '')), logo=logo, src=[src],
                    hours=clean(x.get('hours', '')), facebook=x.get('facebook', ''), instagram=x.get('instagram', ''))
            if f == 'listings.csv':
                r['override'] = True
                r['aka'] = (x.get('aka') or '').strip()
                if x.get('countywide'): r['town'] = ''
            r['cat_hint'] = x.get('cats', [])
            merge_into(store, r)

def merge_domains(store):
    by = {}
    for k, v in list(store.items()):
        if not v['website']:
            continue
        dom = re.sub(r'^https?://(www\.)?', '', v['website']).split('/')[0].lower()
        if re.search(r'facebook|instagram|wix|weebly|google|yelp|square', dom):
            continue
        fw = re.sub(r'[^a-z]', '', v['name'].lower().split()[0]) if v['name'].split() else ''
        key = (dom, fw)
        if key in by:
            keep = store[by[key]]
            for f in ['town', 'phone', 'hours', 'email', 'address', 'logo']:
                if not keep[f] and v[f]:
                    keep[f] = v[f]
            if len(v['desc']) > len(keep['desc']):
                keep['desc'] = v['desc']
            if len(v['name']) > len(keep['name']) and len(v['name']) < 40:
                keep['name'] = v['name']
            keep['src'] = sorted(set(keep['src'] + v['src']))
            del store[k]
        else:
            by[key] = k

OPEN_SRC = {label for _, label in OPEN}
GENERIC_WORDS = r'\b(the|and|inc|llc|co|company|corp|restaurant|cafe|café|winery|vineyards?|vintners?|wines?|cellars?|estate|tasting room|store|shop|market|deli|saloon|steakhouse|bar|grill|resort|inn|hotel|motel|rv|park|community|services?|construction|of)\b'
def fkey(n):
    return re.sub(r'[^a-z0-9]', '', re.sub(GENERIC_WORDS, ' ', n.lower().replace('&', ' ')))
def toks(n):
    return set(re.findall(r'[a-z0-9]+', n.lower().replace('&', ' '))) - {'the', 'and', 'inc', 'llc', 'co'}
PLACE_WORDS = {w.lower() for _c in COUNTY_TOWNS.values() for t in _c[0] for w in re.findall(r'[A-Za-z]+', t)} | {'amador', 'calaveras', 'tuolumne', 'county', 'yosemite'}
def sig(n):
    w = set(re.findall(r'[a-z0-9]+', re.sub(GENERIC_WORDS, ' ', n.lower().replace("'", '').replace('&', ' '))))
    return w - PLACE_WORDS - {'in', 'at', 'on', 'heart', 'suites', 'area', 'resort', 'rancheria', 'house'} if len(w - PLACE_WORDS) >= 2 else w - PLACE_WORDS

def dedupe_fuzzy(store):
    items = list(store.items())
    by_town = collections.defaultdict(list)
    for k, v in items:
        by_town[v['town'] or 'Countywide'].append(k)
    gone = set()
    def same(a, b):
        ka, kb = fkey(a['name']), fkey(b['name'])
        if len(ka) >= 5 and ka == kb: return True
        short, long_ = sorted((re.sub(r'[^a-z0-9]', '', a['name'].lower()), re.sub(r'[^a-z0-9]', '', b['name'].lower())), key=len)
        if len(short) >= 8 and long_.startswith(short): return True
        ta, tb = toks(a['name']), toks(b['name'])
        if len(ta) >= 2 and len(tb) >= 2 and len(ta & tb) / len(ta | tb) >= 0.8: return True
        sa, sb = sig(a['name']), sig(b['name'])
        small, big = sorted((sa, sb), key=len)
        if len(small) >= 2 and small <= big: return True
        return False
    for town, keys in by_town.items():
        pool = keys + (by_town['Countywide'] if town != 'Countywide' else [])
        for i, ka in enumerate(keys):
            if ka in gone: continue
            for kb in pool[i + 1:] if town == 'Countywide' else [x for x in pool if x != ka]:
                if kb in gone or kb == ka or kb not in store or ka not in store: continue
                a, b = store[ka], store[kb]
                a_new, b_new = set(a['src']) <= OPEN_SRC, set(b['src']) <= OPEN_SRC
                if not (a_new or b_new) or not same(a, b): continue
                keep, drop = (kb, ka) if a_new and not b_new else (ka, kb)
                K, D = store[keep], store[drop]
                for f in ['town', 'phone', 'hours', 'email', 'website', 'address', 'logo']:
                    if (not K[f] or (f == 'town' and K[f] == 'Countywide')) and D[f]: K[f] = D[f]
                if len(D['desc']) > len(K['desc']): K['desc'] = D['desc']
                K['src'] = sorted(set(K['src'] + D['src']))
                if D.get('cat_hint') and not K.get('cat_hint'): K['cat_hint'] = D['cat_hint']
                del store[drop]; gone.add(drop)
                if drop == ka: break

def finalize(store, county, cname):
    merge_extra(store, county)
    merge_domains(store)
    dedupe_fuzzy(store)
    out = []
    os.makedirs(f'logos/{county}', exist_ok=True)
    for v in store.values():
        if DROP.search(v['name']):
            continue
        cat = classify(v['name'], v['desc'][:400], v.get('cat_hint', []))
        for rx, k in OVERRIDE:
            if re.search(rx, v['name'], re.I):
                cat = k
                break
        hint = [h for h in v.get('cat_hint', []) if h.startswith('gcd:')]
        if 'Added by Gold Country Local' in v['src'] and hint:
            cat = hint[0][4:]  # a hand-added listing keeps the category it was given
        v['cat'] = cat
        intro = first_sentence(v['desc'], v['name'])
        v['intro'] = intro or fallback_intro(v['name'], cat, v['town'], cname)
        if not v['town']:
            v['town'] = find_town(v['desc'][:300], county)
        v['town'] = v['town'] or 'Countywide'
        v['email'] = v['email'].strip('.').lower() if v['email'] else ''
        if v['hours'] and len(v['hours']) < 6:
            v['hours'] = ''
        if v['email']:
            m = re.search(r'[A-Za-z][A-Za-z0-9._%+\-]*@[A-Za-z0-9.\-]+\.[a-z]{2,}', v['email'].replace('Ca209', ' '))
            v['email'] = m.group(0) if m else ''
            v['email'] = re.sub(r'^.*\d{3}[-.]?\d{3}[-.]?\d{4}', '', v['email'])
            v['email'] = re.sub(r'^(ca|com|net|org)(?=[a-z]{3,}@)', '', v['email'], flags=re.I) if re.match(r'^(ca|com)\d', v['email'], re.I) else v['email']
        if not v['town'] or v['town'] == 'Countywide':
            for rx, tw in ROAD_TOWN.get(county, []):
                if re.search(rx, v['address'] + ' ' + v['desc'][:400], re.I):
                    v['town'] = tw
                    if v['address'] and tw not in v['address']:
                        v['address'] = v['address'] + ', ' + tw
                    break
        e = ENRICH.get(v['name'])
        if e and not v['address'] and (e.get('county') in (None, county)):
            v['address'] = e['address']
            if v['town'] in ('', 'Countywide') and e.get('town'):
                v['town'] = e['town']
        if v['address']:
            v['address'] = re.sub(r'^(\d+[^,]*?\b(?:Road|Rd|Street|St|Hwy|Highway \d+|Avenue|Ave|Drive|Dr|Lane|Ln|Way|Blvd)\.?)\s+(?![,]|Suite|Ste|Unit|#)[A-Z][^,]*', r'\1', v['address'])
        if v['hours']:
            h = re.sub(r'\s*Note:.*$', '', v['hours'])
            h = re.sub(r'^Hours[;:\s]*', '', h)
            h = re.split(r'(?<=[a-zA-Z.)])\s*(?=\d{2,6} ?[A-Z][a-z]+ |\d{3}[-.]\d{3}[-.]\d{4}|\(\d{3}\)|[\w.]+@|\b1 of \d)', h)[0]
            h = re.split(r'(?<=pm|PM|am|AM)(?=\d{2,6}\s?[A-Z])', h)[0].strip(' ;,')
            h = re.sub(r'(?<=[ap]m)(?=[A-Z])', '; ', h, flags=re.I)
            h = re.sub(r'(?<=[apm.]m|m\.)\s*;\s*[A-Z][A-Za-z ]+$', '', h, flags=re.I) if not re.search(r'(closed|by appointment|tour|open)', h.split(';')[-1], re.I) else h
            h = re.sub(r'(?<=[a-z0-9)])(?=(Hours|Sun|Mon|Tue|Wed|Thu|Fri|Sat)[a-z]*\b)', '; ', h)
            h = re.sub(r'Hours:\s*', '', h)
            if len(h) > 130:
                h = h[:130].rsplit(' ', 1)[0].rstrip(',;:(') + '...'
            v['hours'] = h
        if not v['logo'] and v['website']:
            dom = re.sub(r'^https?://(www\.)?', '', v['website']).split('/')[0].lower()
            if dom in ICONS and os.path.exists(f'logos/icons/{dom}.webp'):
                v['logo'] = f'ic-{dom}.webp'
                shutil.copy(f'logos/icons/{dom}.webp', f'logos/{county}/ic-{dom}.webp')
        v.pop('cat_hint', None)
        out.append(v)
    out.sort(key=lambda r: r['name'].lower())
    for i, r in enumerate(out):
        r['id'] = f'{county[:2]}{i:04d}'
    return out

if __name__ == '__main__':
    os.makedirs('build', exist_ok=True)
    for county, fn in [('amador', build_amador), ('calaveras', build_calaveras), ('tuolumne', build_tuolumne)]:
        rows = fn()
        json.dump(rows, open(f'build/{county}.json', 'w'), ensure_ascii=False, indent=1)
        c = collections.Counter(r['cat'] for r in rows)
        t = collections.Counter(r['town'] for r in rows)
        f = {k: sum(1 for r in rows if r[k]) for k in ['phone', 'hours', 'email', 'website', 'address', 'logo']}
        print(county, len(rows), dict(c), '\n ', dict(t), '\n ', f)
