"""Turn build/<county>.json into the public files the website reads:
data/<county>/businesses.json, events.json, logos.webp, sprite.json, meta.json."""
import json, os, re, sys, datetime, unicodedata
from PIL import Image, ImageChops

sys.path.insert(0, os.path.dirname(__file__))
from process import clean, polish
import textfix
import subtypes

DAYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat']
DAYPAT = r'(sun|mon|tue|wed|thu|fri|sat)[a-z]*\.?'
SKIP_HOURS = re.compile(r'season|summer|winter|spring|fall|appointment|varies|vary|holiday|reservation|call|weather|tour|until sold|sunset|dusk|dawn|midnight.ish|\'ish|year-round|by chance', re.I)

SOCIAL = json.load(open('raw/socials.json')) if os.path.exists('raw/socials.json') else {}

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70]

def to_min(h, m, ap):
    h = int(h); m = int(m or 0)
    if ap:
        ap = ap.lower().replace('.', '')
        if ap.startswith('p') and h != 12: h += 12
        if ap.startswith('a') and h == 12: h = 0
    return h * 60 + m

TIME = r'(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?|noon)?'
RANGE = re.compile(TIME + r'\s*(?:-|to|until|–)\s*' + TIME, re.I)

def parse_range(t):
    t = re.sub(r'\bnoon\b', '12pm', t, flags=re.I)
    m = RANGE.search(t)
    if not m: return None
    h1, m1, a1, h2, m2, a2 = m.groups()
    if not a2 and not a1: return None
    a2 = a2 or ('pm' if int(h2) < int(h1) or int(h2) <= 7 else a1)
    if not a1:
        a1 = 'am' if (a2 and a2.lower().startswith('p') and 6 <= int(h1) <= 11) else a2
    s, e = to_min(h1, m1, a1), to_min(h2, m2, a2)
    if e <= s: e += 1440 if e < s and e <= 240 else 0
    if e <= s or e - s > 20 * 60: return None
    return [s, e]

def parse_days(t):
    t = t.lower()
    if re.search(r'daily|every ?day|7 days', t): return set(range(7))
    out = set()
    for a, b in re.findall(DAYPAT + r'\s*(?:-|thru|through|to|–)\s*' + DAYPAT, t):
        i, j = DAYS.index(a), DAYS.index(b)
        k = i
        while True:
            out.add(k)
            if k == j: break
            k = (k + 1) % 7
    t2 = re.sub(DAYPAT + r'\s*(?:-|thru|through|to|–)\s*' + DAYPAT, ' ', t)
    for a in re.findall(DAYPAT, t2):
        out.add(DAYS.index(a))
    return out

def parse_hours(h):
    """Return a 7-item list (Sun..Sat) of [[open,close],...] or None when the text is not clean enough."""
    if not h or SKIP_HOURS.search(h): return None
    h = clean(h).replace('–', '-')
    h = re.sub(r'(?i)\bopen\b|hours:?|more information', ' ', h)
    h = re.sub(r'(:\s*closed|[ap]\.?m\.?)\s*(?=(sun|mon|tue|wed|thu|fri|sat)[a-z]*\b)', r'\1; ', h, flags=re.I)
    segs = [s.strip(' .') for s in re.split(r';|,(?=\s*(?:sun|mon|tue|wed|thu|fri|sat|daily))|\s{2,}', h, flags=re.I) if s.strip(' .')]
    week = [None] * 7
    any_ok = False
    carry = set()
    for s in segs:
        days = parse_days(s)
        if days and not RANGE.search(s) and not re.search(r'closed', s, re.I):
            carry |= days
            continue
        days = days | carry
        carry = set()
        if not days:
            if re.fullmatch(r'[\s\d:apm.\-to]+', s, re.I) and len(segs) == 1:
                days = set(range(7))
            else:
                return None
        if re.search(r'closed', s, re.I) and not RANGE.search(s):
            for d in days: week[d] = []
            continue
        rng = parse_range(s)
        if not rng: return None
        for d in days: week[d] = (week[d] or []) + [rng]
        any_ok = True
    if not any_ok: return None
    return [w if w is not None else [] for w in week]

def about_text(desc, name, intro):
    d = clean(desc)
    d = re.sub(r'\b\d+ of \d+\b|Category\(s\):.*$|(Tags|Social Media|Custom Fields|Business Info|Be A Fan).*$|https?://\S+|www\.\S+|\.add \{[^}]*\}', ' ', d)
    d = clean(d)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', d)
    out = []
    for p in parts:
        p = p.strip()
        if len(re.sub(r'[^A-Za-z]', '', p)) < 20: continue
        if re.search(r'\b(Hours?|Phone|Email|Address|Mailing|Tel)\b\s*:|\b(blog|youtube|instagram|facebook|click here|reviews?)\b|@|\(\d{3}\)|\d{3}-\d{3}-\d{4}', p, re.I): continue
        if re.search(r'\b\d{3,6} [A-Z][a-z]+ (Road|Rd|St|Street|Hwy|Highway|Ave)\b', p): continue
        p = polish(p, name)
        letters = re.sub(r'[^A-Za-z]', '', p)
        if not letters or sum(c.isupper() for c in letters) / len(letters) > .35: continue
        out.append(p)
        if sum(len(x) for x in out) > 420: break
    txt = ' '.join(out).strip()
    if len(txt) > 600: txt = txt[:600].rsplit(' ', 1)[0].rstrip(',;:') + '...'
    if len(txt) < len(intro or ''): txt = intro
    return txt.replace('—', ', ')

def trim_logo(im, C):
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    flat = Image.alpha_composite(bg, im).convert('RGB')
    diff = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda p: 255 if p > 18 else 0)
    box = diff.getbbox()
    if box and (box[2] - box[0]) * (box[3] - box[1]) < im.width * im.height * 0.9:
        im = im.crop((max(0, box[0] - 2), max(0, box[1] - 2), min(im.width, box[2] + 2), min(im.height, box[3] + 2)))
    if max(im.size) < C - 8:
        r = (C - 8) / max(im.size)
        im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    im.thumbnail((C - 8, C - 8), Image.LANCZOS)
    return im

def build(county):
    rows = json.load(open(f'build/{county}.json'))
    out_dir = f'data/{county}'
    os.makedirs(out_dir, exist_ok=True)
    seen = {}
    used = sorted({r['logo'] for r in rows if r.get('logo')})
    idx = {f: i for i, f in enumerate(used)}
    pub = []
    parsed = 0
    for r in rows:
        textfix.learn(r['name'], r['town'], r.get('address', ''))
        if r['town'] and r['town'] != 'Countywide': textfix.PLACES.add(r['town'])
    textfix.PLACES.update(['Amador', 'Calaveras', 'Tuolumne', 'Sacramento', 'Stockton', 'Modesto', 'Yosemite', 'Sierra Nevada', 'California'])
    for r in rows:
        sid = slugify(r['name']) or 'listing'
        if sid in seen: sid = f"{sid}-{slugify(r['town'])}"
        n = 2
        while sid in seen:
            sid = f"{sid}-{n}"; n += 1
        seen[sid] = 1
        hz = parse_hours(r.get('hours', ''))
        if hz: parsed += 1
        r['cat'] = subtypes.recat(r['cat'], r['name'])
        rec = {'id': sid, 'name': r['name'], 'town': r['town'], 'cat': r['cat'], 'intro': textfix.tidy(r['intro'].replace('—', ', ')) or r['intro']}
        soc = SOCIAL.get(re.sub(r'^https?://(www\.)?', '', (r.get('website') or '').lower()).rstrip('/'), {})
        if not r.get('facebook'):
            if re.search(r'facebook\.com/', r.get('website') or ''): r['facebook'], r['website'] = r['website'], ''
            elif soc.get('fb'): r['facebook'] = 'https://www.facebook.com/' + soc['fb']
        if not r.get('instagram'):
            if re.search(r'instagram\.com/', r.get('website') or ''): r['instagram'], r['website'] = r['website'], ''
            elif soc.get('ig'): r['instagram'] = 'https://www.instagram.com/' + soc['ig']
        for k in ['phone', 'hours', 'email', 'website', 'address', 'facebook', 'instagram']:
            if r.get(k): rec[k] = r[k].replace('—', ', ')
        if hz: rec['hz'] = hz
        ab = textfix.tidy(about_text(r.get('desc', ''), r['name'], r['intro']))
        ab = textfix.name_fix(ab, r['name'])
        if ab:
            rec['intro'] = textfix.intro_from(ab, rec['intro'])
        if ab and ab != rec['intro']: rec['about'] = ab
        # Google's "temporarily closed" flag is often stale: keep it out of the text and show a call-ahead note instead
        tc = re.compile(r'^\s*(temporarily closed|closed temporarily)\b[\s.,:;!-]*', re.I)
        if any(tc.search(rec.get(k) or '') for k in ('intro', 'about')):
            rec['tc'] = 1
            for k in ('intro', 'about'):
                if rec.get(k):
                    rec[k] = tc.sub('', rec[k]).strip()
                    if rec[k]: rec[k] = rec[k][0].upper() + rec[k][1:]
        if r.get('logo'): rec['logo'] = idx[r['logo']]
        ty = subtypes.subtype(r['cat'], r['name'], r.get('intro', ''), r.get('desc', ''))
        if ty: rec['ty'] = ty
        pub.append(rec)
    textfix.drop_shared(pub)
    json.dump(pub, open(f'{out_dir}/businesses.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    C, cols = 112, 20
    rows_n = max(1, (len(used) + cols - 1) // cols)
    atlas = Image.new('RGBA', (C * cols, C * rows_n), (255, 255, 255, 0))
    for f, i in idx.items():
        im = trim_logo(Image.open(f'logos/{county}/{f}').convert('RGBA'), C)
        atlas.alpha_composite(im, ((i % cols) * C + (C - im.width) // 2, (i // cols) * C + (C - im.height) // 2))
    atlas.save(f'{out_dir}/logos.webp', 'WEBP', quality=86, method=6)
    json.dump({'cols': cols, 'rows': rows_n, 'cell': C}, open(f'{out_dir}/sprite.json', 'w'))
    ev_src = f'build/events_{county}.json' if os.path.exists(f'build/events_{county}.json') else f'raw/events_{county}.json'
    events = [textfix.tidy_event(e) for e in json.load(open(ev_src))]
    json.dump(events, open(f'{out_dir}/events.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    meta = {'updated': datetime.date.today().isoformat(), 'businesses': len(pub), 'events': len(events), 'logos': len(used), 'hours_structured': parsed,
            'types': {c: [[k, subtypes.LABELS[c][k]] for k in ks] for c, ks in subtypes.ORDER.items()}}
    json.dump(meta, open(f'{out_dir}/meta.json', 'w'))
    print(county, {k: v for k, v in meta.items() if k != 'types'})

if __name__ == '__main__':
    for c in sys.argv[1:] or ['amador', 'calaveras', 'tuolumne']:
        build(c)
