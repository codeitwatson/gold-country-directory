"""Proofreading for every description and event the sites show.

Business and event text comes from many sources (chambers, Google, state lists, the businesses' own sites) and arrives
with glued sentences ("Sacramento.At the"), words cut off mid-way, typos and lists that lost their line breaks.
build_public.py runs everything through tidy() before it is published.

To fix a typo for good, add a line to typos.csv at the repo root:  wrong,right
(a word or a short phrase, matched as whole words; capitalization of the first letter is kept).
"""
import csv, gzip, html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = set(gzip.open(os.path.join(ROOT, 'scripts', 'words_en.txt.gz'), 'rt').read().split())
OKWORDS = set('chee shu foo mein isn doesn couldn wouldn didn wasn aren weren hasn haven ons cul sac hors pre agri multi boho reiki raku udon ahi momo feng shui pho bao kim poke acai tiki luau ole spa vino vin rose noir syrah sirah dba llc inc etc ok aka diy bbq tv tvs dvd pc rv rvs atv utv ada hoa cpa dds dvm md llp ltd mfg svc apt ste hwy blvd rd ave st ln ct dr pkwy cir hr hrs min mins sq ft lb lbs oz qt pt wifi'.split())
EXTRA = set()   # filled by learn(): words from business names, towns and venues count as spelled right


def learn(*texts):
    for t in texts:
        for w in re.findall(r"[A-Za-z]+", t or ''):
            EXTRA.add(w.lower())


def known(w):
    w = w.lower().strip("'’")
    return w in OKWORDS or w in WORDS or w in EXTRA or (w.endswith('s') and (w[:-1] in WORDS or w[:-1] in EXTRA))


# Brand and product names written in CamelCase on purpose; never split these.
CAMEL_OK = {'BonBon', 'ElderBerries', 'StartUp', 'QuickBooks', 'TripAdvisor', 'DoorDash', 'McDelivery', 'YouTube', 'iPhone', 'iPad', 'PayPal', 'WiFi', 'LinkedIn',
            'HomeServices', 'MeyerPink', 'JoMa', 'CalBRE', 'NTELogic', 'FedEx', 'eBay', 'PetSmart', 'HomeGoods', 'StoneRidge',
            'SunPower', 'GoPro', 'CrossFit', 'AirBnB', 'BnB', 'PowerPoint', 'WordPress', 'GreenWorks', 'TaskRabbit', 'OpenTable',
            'UPS', 'SmartStorage', 'ServiceMaster', 'RE/MAX', 'ReMax', 'DirecTV', 'StarLink', 'CarePlus', 'SafeHaven'}


def load_typos():
    out = []
    p = os.path.join(ROOT, 'typos.csv')
    if os.path.exists(p):
        for row in csv.reader(open(p, encoding='utf-8')):
            if len(row) >= 2 and row[0].strip() and not row[0].startswith('#'):
                out.append((row[0].strip(), row[1].strip()))
    out.sort(key=lambda x: -len(x[0]))
    return out


TYPOS = load_typos()


def fix_typos(t):
    for wrong, right in TYPOS:
        def rep(m):
            s = m.group(0)
            return right[0].upper() + right[1:] if s[0].isupper() and right[:1].islower() else right
        t = re.sub(r'(?<![A-Za-z])' + re.escape(wrong) + r'(?![A-Za-z])', rep, t, flags=re.I)
    return t


MOJI = {'â€™': '’', 'â€˜': '‘', 'â€œ': '“', 'â€\x9d': '”', 'â€"': '–', 'â€”': '—', 'â€¦': '…', 'Ã©': 'é', 'Ã¨': 'è', 'Ã±': 'ñ', 'Â ': ' ', 'Â': ''}


def split_glue(tok):
    """'generationsMy' -> 'generations My', 'pmClosed' -> 'pm Closed'; brand names stay whole."""
    if tok in CAMEL_OK or tok.lower() in EXTRA or any(b in tok for b in CAMEL_OK):
        return tok
    parts = re.split(r'(?<=[a-z])(?=[A-Z][a-z])|(?<=[A-Z]{2})(?=[A-Z][a-z]{2,})', tok)
    if len(parts) < 2:
        return tok
    left = parts[0]
    # Only split when the pieces read as real words (avoids names like "McKenzie", "DeVries", "LaGrange")
    if len(left) < 2 or left in ('Mc', 'Mac', 'De', 'La', 'Le', 'Di', 'Da', 'Van', 'Von', 'O'):
        return tok
    ok = [known(p) or (p.isupper() and len(p) > 1) for p in parts]
    if all(ok) or (len(parts) == 2 and ok[1] and left[0].islower()):
        return ' '.join(parts)
    return tok


SENT_END = re.compile(r'[.!?…]["”’)\]]*$')


def spacing(t, glue=True):
    t = html.unescape(t or '')
    for a, b in MOJI.items():
        t = t.replace(a, b)
    t = t.replace(' ', ' ').replace('​', '')
    # bare web addresses glued into sentences ("Casino.airbnb.com/h/x"); the listing links the website on its own
    t = re.sub(r'(?:(?<=[\s(])|^|(?<=[a-z]\.))(?:https?://)?(?:www\.)?(?:[a-z0-9-]+\.)+(?:com|org|net|site|biz|us|io|co|info|gov)(?:/[^\s,)]*)?(?![\w@])', ' ', t)
    # contact details belong in their own fields, not mid-sentence
    t = re.sub(r'[\w.+-]+@[\w-]+(\.[\w-]+)+', ' ', t)
    t = re.sub(r'(?<!\d)(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]\d{4}(?!\d)', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'(?<!\.)\.\.(?!\.)', '.', t)
    t = re.sub(r'!{2,}', '!', t)
    # missing space after sentence punctuation: "Sacramento.At", "burnout!The", "pm.Open"
    t = re.sub(r'(?<=[a-z0-9)”"\'’])([.!?])(?=[A-Z][a-z])', r'\1 ', t)
    t = re.sub(r'(?<=[A-Z]{2})([.!?])(?=[A-Z][a-z])', r'\1 ', t)
    t = re.sub(r'(?<=[a-z])([.!?])(?=[A-Z]{2,}\b)', r'\1 ', t)
    t = re.sub(r'(?<=[a-z])([,;:])(?=[A-Za-z])', r'\1 ', t)
    t = re.sub(r'(\d\s?(?:am|pm|AM|PM))(?=[A-Z][a-z])', r'\1. ', t)
    t = re.sub(r'(?<=[a-z])(Hours|Open|Phone|Call|Email|Visit)(?=\s?:)', r'. \1', t)
    # glued words from lists that lost their line breaks
    if glue:
        t = re.sub(r"[A-Za-z][A-Za-z']*[a-z][A-Z][A-Za-z']+", lambda m: split_glue(m.group(0)), t)
    t = re.sub(r'\b(the|a|an|and|to|of|in|for|is|with|on|at|our|your)\s+\1\b', r'\1', t, flags=re.I)
    # space before punctuation, doubled punctuation
    t = re.sub(r'\s+([,.;:!?])', r'\1', t)
    t = re.sub(r'([,;:])\1+', r'\1', t)
    t = re.sub(r'\(\s+', '(', t)
    t = re.sub(r'\s+\)', ')', t)
    t = re.sub(r'(?<=[a-z0-9)”"\'’])([.!?])(?=[A-Z][a-z])', r'\1 ', t)
    t = re.sub(r'\s+', ' ', t).strip(' ,;')
    return t


def sentences(t):
    return [s for s in re.split(r'(?<=[.!?…])["”’)]?\s+(?=["“(]?[A-Z0-9])', t) if s.strip()]


PREFIXES = None


def is_prefix(w):
    global PREFIXES
    if PREFIXES is None:
        PREFIXES = {x[:i] for x in WORDS if len(x) > 3 for i in range(2, min(len(x), 11))}
    return w in PREFIXES


def broken(s):
    """Where a sentence was cut mid-word in the source ('the unique charm tha Each winding road...').
    Returns None if fine, else the index where the readable rest starts (len(s) if nothing is left)."""
    for m in re.finditer(r"(?<![A-Za-z'’-])([a-z]{2,10})(?=\s*$|\s*[,;:]|\s+[A-Za-z])(?!['’-])", s):
        w = m.group(1)
        rest = s[m.end():]
        if known(w) or not is_prefix(w):
            continue
        if len(w) < 3:
            continue
        if re.match(r'\s+[A-Z]', rest):
            return m.end()
        if re.match(r'\s*($|[,;:])', rest):
            return len(s)
    return None


def listy(s):
    """A run of Title Case words with no separators: a menu or list that lost its line breaks."""
    words = re.findall(r"[A-Za-z][A-Za-z'’]+", s)
    if len(words) < 8:
        return False
    caps = sum(1 for w in words if w[0].isupper())
    seps = len(re.findall(r'[,;&•|/-]', s))
    return caps / len(words) > .8 and seps < len(words) / 10


PLACES = set()   # town and county names, to fix 'city of sonora' -> 'city of Sonora'


def places(t):
    for p in PLACES:
        t = re.sub(r'(?<![\w.@/-])' + re.escape(p.lower()) + r'(?![\w.@/-])', p, t)
    return t


def tidy(t, keep_list=False, glue=True):
    """Clean one description or blurb. Returns '' if nothing readable is left."""
    t = places(fix_typos(spacing(t, glue)))
    out = []
    for s in sentences(t):
        s = s.strip()
        b = broken(s)
        while b is not None:
            s = s[b:].strip()
            b = broken(s) if s else None
        if not s or (not keep_list and listy(s)):
            continue
        out.append(s[0].upper() + s[1:] if s[0].islower() and not re.match(r'[a-z]+[A-Z.]', s) else s)
    out = [s for s in out if not re.match(r'(Hours|Business hours|Open hours)\s*:', s, re.I)]
    t = ' '.join(out)
    # source text that stops mid-sentence
    if t and not SENT_END.search(t):
        last = re.findall(r"[A-Za-z0-9']+", t)[-1:] or ['']
        tail = re.split(r'(?<=[.!?])\s+', t)[-1]
        if len(tail.split()) >= 4 and last[0].lower() not in STOP and (known(last[0]) or last[0][0].isupper() or last[0].isdigit()):
            t = t.rstrip(' ,;:-') + '.'          # a full thought that just lacks its period
        else:
            cut = max(t.rfind('. '), t.rfind('! '), t.rfind('? '))
            t = t[:cut + 1] if cut > 40 else t.rstrip(' ,;:-') + '...'
    return t.strip()


STOP = set('the a an of and or for to with in on at by from as your you our their all its this that these those is are be we i my some any more most such than then very can will'.split())


def intro_from(about, fallback):
    """The one-line intro shown on cards: the first full sentence, never cut mid-sentence when it can be helped."""
    if about:
        ss = sentences(about)
        first = ss[0] if ss else ''
        if 30 <= len(first) <= 200:
            return first
        if len(first) > 200:
            cut = first[:190].rsplit(' ', 1)[0].rstrip(',;:')
            return cut + '...'
    return fallback


def misspelled(t):
    return sorted({w for w in re.findall(r"\b[A-Za-z][a-z]{2,}\b", t or '') if not known(w)})


def _close(a, b):
    """True when word a is a small slip of word b ('Ok'/'Oak', 'Vetical'/'Vertical', 'Sevices'/'Services')."""
    a, b = a.lower(), b.lower()
    if a == b or abs(len(a) - len(b)) > 2 or a[0] != b[0] or len(b) < 3:
        return False
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1] <= (1 if len(b) <= 4 else 2)


def name_fix(t, name):
    """Fix the business's own name when the text misspells it: 'At the Ok Ridge Inn' -> 'At the Oak Ridge Inn'."""
    if not t:
        return t
    nw = re.findall(r"[A-Za-z][A-Za-z'’&]*", re.sub(r'\s*\(.*?\)|,?\s+(LLC|Inc\.?|Co\.)$', '', name))
    if len(nw) < 2:
        return t
    toks = list(re.finditer(r"[A-Za-z][A-Za-z'’&]*", t))
    n = len(nw)
    edits = []
    for i in range(len(toks) - n + 1):
        win = toks[i:i + n]
        same = sum(1 for a, b in zip(win, nw) if a.group(0).lower() == b.lower())
        slips = [(a, b) for a, b in zip(win, nw) if a.group(0).lower() != b.lower()]
        if same >= max(1, n - 2) and slips and all(_close(a.group(0), b) and not known(a.group(0)) or (a.group(0).lower() in ('ok',) and b.lower() == 'oak') for a, b in slips):
            edits += [(a.start(), a.end(), b) for a, b in slips]
    for s, e, b in sorted(edits, reverse=True):
        t = t[:s] + b + t[e:]
    return t


def drop_shared(pub):
    """One business's description sometimes lands on others (a shared chamber page). Keep it only where it names that business."""
    seen = {}
    for r in pub:
        if r.get('about'):
            seen.setdefault(r['about'][:120], []).append(r)
    for key, rs in seen.items():
        brands = {re.sub(r'\W+', ' ', r['name']).lower().split()[0] for r in rs if r['name'].strip()}
        if len(rs) < 2 or len(brands) < 2:
            continue   # same company, several offices
        for r in rs:
            first = re.sub(r'\W+', ' ', r['name']).lower().split()[:2]
            if not first or ' '.join(first) not in re.sub(r'\W+', ' ', r['about']).lower():
                r.pop('about', None)
                if r['intro'][:60] == key[:60]:
                    r['intro'] = generic_intro(r)


CATWORD = {'wine': 'winery and tasting room', 'dining': 'place to eat', 'lodging': 'place to stay', 'shopping': 'shop',
           'attractions': 'attraction', 'drinks': 'place for a drink', 'wellness': 'health and wellness business',
           'home': 'home and trade services business', 'pro': 'professional services business', 'auto': 'auto and transportation business',
           'realestate': 'real estate business', 'food': 'food business', 'events': 'events business', 'pets': 'pet business',
           'community': 'community organization'}


def generic_intro(r):
    w = CATWORD.get(r.get('cat'), 'local business')
    art = 'An' if w[0] in 'aeiou' else 'A'
    town = r.get('town') or ''
    return f"{art} {w} in {town}." if town and town != 'Countywide' else f"{art} {w}."


def tidy_event(e):
    e = dict(e)
    for k in ('title', 'venue', 'town'):
        if e.get(k):
            e[k] = fix_typos(spacing(e[k], glue=False))
    if e.get('blurb'):
        b = spacing(e['blurb'], glue=False)
        # some calendars repeat the title (or part of it) at the start of the description
        t = e.get('title', '')
        for _ in range(2):
            for cut in (t, t.split(' at ')[0], ' '.join(t.split()[1:])):
                if cut and len(cut) > 8 and b.lower().startswith(cut.lower()):
                    b = b[len(cut):].lstrip(' :-–—!.,')
        e['blurb'] = tidy(b, keep_list=True, glue=False) if b else ''
    return e
