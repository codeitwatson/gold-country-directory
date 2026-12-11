"""Events that don't come from the county tourism calendars:

  events.csv        hand-added events (one-offs and weekly repeats), edited in the repo
  casino_events()   the five casinos in the three counties, read from their own sites every morning

scrape.py events adds both to each county's list; apply_local() re-applies events.csv to the
current files without any network access (handy right after editing the CSV)."""
import csv, datetime, json, os, re, html as H
from urllib.parse import urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
MON = {m[:3]: i + 1 for i, m in enumerate(MONTHS)}
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def _d(s):
    return datetime.date.fromisoformat(s)


def _ev(title, date, time='', venue='', town='', blurb='', url='', end='', src='manual'):
    e = {'date': date, 'time': time, 'title': title.strip(), 'venue': venue, 'town': town, 'blurb': blurb, 'url': url, 'src': src}
    if end and end > date:
        e['end'] = end
    return e


def _infer_year(month, day, today):
    """Pages that list 'Friday, January 8' without a year: pick the next such date, allowing a week of lag."""
    t = _d(today)
    for y in (t.year, t.year + 1):
        try:
            d = datetime.date(y, month, day)
        except ValueError:
            continue
        if d >= t - datetime.timedelta(days=7):
            return d.isoformat()
    return None


def weekly(start, weekday, until):
    d = _d(start)
    d += datetime.timedelta(days=(weekday - d.weekday()) % 7)
    while d.isoformat() <= until:
        yield d.isoformat()
        d += datetime.timedelta(days=7)


# ------------------------------------------------------------------ hand-added
def manual_events(county, today, horizon):
    path = os.path.join(ROOT, 'events.csv')
    if not os.path.exists(path):
        return []
    out = []
    for r in csv.DictReader(l for l in open(path, encoding='utf-8') if not l.startswith('#')):
        if (r.get('county') or '').strip().lower() != county or not (r.get('title') or '').strip():
            continue
        base = {k: (r.get(k) or '').strip() for k in ('title', 'time', 'venue', 'town', 'blurb', 'url')}
        rep = (r.get('repeat') or '').strip().lower()
        start = (r.get('date') or '').strip() or today
        if rep.startswith('weekly'):
            until = min((r.get('until') or '').strip() or horizon, horizon)
            day = _d(start).weekday()
            for ds in weekly(max(start, today), day, until):
                out.append(_ev(date=ds, **base))
        else:
            end = (r.get('end') or '').strip()
            if (end or start) >= today:
                out.append(_ev(date=start, end=end, **base))
    return out


# ------------------------------------------------------------------ casinos
def _soup(get, url):
    from bs4 import BeautifulSoup
    r = get(url)
    if not r or r.status_code != 200:
        print('  casino page failed', url, r.status_code if r else 'no response')
        return None
    return BeautifulSoup(r.text, 'html.parser')


def _lines(soup):
    for t in soup(['script', 'style', 'noscript']):
        t.decompose()
    return [re.sub(r'\s+', ' ', l).strip() for l in soup.get_text('\n').split('\n') if l.strip()]


def jackson_rancheria(get, today):
    url = 'https://jacksoncasino.com/entertain/'
    s = _soup(get, url)
    if not s:
        return []
    L = _lines(s)
    try:
        a = next(i for i, l in enumerate(L) if l.upper().startswith('UPCOMING CONCERTS'))
    except StopIteration:
        return []
    out, buf = [], []
    for l in L[a + 1:]:
        if l.upper().startswith('EVENTS') or 'EVENT INFORMATION' in l.upper():
            break
        m = re.match(r'^(%s) (\d{1,2}), (\d{4})$' % '|'.join(m.title() for m in MONTHS), l)
        if m:
            title = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
            title = re.sub(r'\b(\w+) \1\b', r'\1', title)
            if title:
                out.append(_ev(title, f'{int(m.group(3)):04d}-{MONTHS.index(m.group(1).lower()) + 1:02d}-{int(m.group(2)):02d}', '7:00 PM (doors 5:30 PM)',
                               'Jackson Rancheria Casino Resort, Grand Oak Ballroom, 12222 New York Ranch Road', 'Jackson',
                               'Tribute concert series at Jackson Rancheria. Reserved seating, ages 18+, tickets from $35.', url, src='casino'))
            buf = []
        elif l.upper() == 'GET TICKETS' or len(l) > 90:
            buf = [] if len(l) > 90 else buf
        else:
            buf.append(l)
    return out


def acorn_ridge(get, today):
    url = 'https://www.acornridgecasino.com/experiences/'
    s = _soup(get, url)
    if not s:
        return []
    out = []
    for l in _lines(s):
        m = re.match(r'^(%s), (%s) (\d{1,2}) \| (.+)$' % ('|'.join(d.title() for d in DAYS), '|'.join(m.title() for m in MONTHS)), l)
        if m:
            ds = _infer_year(MONTHS.index(m.group(2).lower()) + 1, int(m.group(3)), today)
            if ds:
                out.append(_ev(f'Live Music at The Yard: {m.group(4)}', ds, '6:00 PM to 9:00 PM', 'Acorn Ridge Casino, The Yard, 17674 Village Drive', 'Plymouth',
                               'Free live music outdoors at The Yard. Shows may be canceled in rain or bad weather.', url, src='casino'))
    return out


def harrahs_norcal(get, today):
    url = 'https://www.caesars.com/harrahs-northern-california/things-to-do/nightlife/live-at-louies/entertainment-calendar'
    s = _soup(get, url)
    if not s:
        return []
    L = _lines(s)
    out = []
    for i, l in enumerate(L[:-1]):
        m = re.match(r'^(%s), (%s) (\d{1,2})$' % ('|'.join(d.title() for d in DAYS), '|'.join(m.title() for m in MONTHS)), l)
        if not m:
            continue
        who = L[i + 1]
        if re.search(r'^(TBD|TBA)$|New Year', who, re.I) and i + 2 < len(L):
            who = L[i + 2] if not re.match(r'^(TBD|TBA)$', who, re.I) else ''
        if not who or re.match(r'^(TBD|TBA)$', who, re.I) or len(who) > 60 or re.match(r'^(%s),' % '|'.join(d.title() for d in DAYS), who):
            continue
        ds = _infer_year(MONTHS.index(m.group(2).lower()) + 1, int(m.group(3)), today)
        if ds:
            out.append(_ev(f'Live at Louie\'s: {who}', ds, '', "Harrah's Northern California, Louie's, 4640 Coal Mine Road", 'Ione',
                           "Live music at Louie's lounge inside Harrah's Northern California.", url, src='casino'))
    return out


def black_oak(get, today):
    url = 'https://www.blackoakcasino.com/show/entertainment'
    s = _soup(get, url)
    if not s:
        return []
    out = []
    for card in s.select('.card-event'):
        t = card.select_one('.title')
        b = card.select_one('[data-content]')
        if not t or not b:
            continue
        pop = s.find(id=b['data-content'])
        txt = re.sub(r'\s+', ' ', pop.get_text(' ')).strip() if pop else ''
        m = re.search(r'([A-Z][a-z]{2}) (\d{1,2}), (\d{4}) @', txt)
        if not m:
            continue
        ds = f'{int(m.group(3)):04d}-{MON[m.group(1).lower()]:02d}-{int(m.group(2)):02d}'
        tm = re.search(r'Show is from ([\d:]+ ?[ap]m) ?[-–] ?([\d:]+ ?[ap]m)', txt, re.I)
        time = f'{tm.group(1).upper()} to {tm.group(2).upper()}' if tm else ''
        blurb = re.sub(r'.*?@ [\d:]+ ?[ap]m\s*', '', txt, count=1)
        blurb = re.sub(r'(BUY TICKETS BELOW!|Show is from.*|buy tickets)', '', blurb, flags=re.I).strip()
        out.append(_ev(t.get_text(' ', strip=True) + ' at the Willow Creek Lounge', ds, time, 'Black Oak Casino Resort, Willow Creek Lounge, 19400 Tuolumne Road North', 'Tuolumne',
                       (blurb + ' Ages 21+.').strip(), url, src='casino'))
    return out


def chicken_ranch(get, today, horizon):
    url = 'https://chickenranchcasinoresort.com/entertainment'
    s = _soup(get, url)
    out = []
    if s:
        for h in s.find_all(['h2', 'h3'], class_=re.compile('event_name')):
            card = h.find_parent(class_=re.compile('event_content|event_card|card')) or h.parent.parent
            g = lambda k: (card.find(class_=re.compile(k)) or {}).get_text(' ', strip=True) if card.find(class_=re.compile(k)) else ''
            title, venue, when, time = h.get_text(' ', strip=True).title(), g('_venue'), g('_date'), g('_time')
            loc = 'Chicken Ranch Casino Resort' + (', ' + venue.title() if venue else '') + ', 9100 People of the Mountain Road'
            wd = re.match(r'^(%s)S$' % '|'.join(d.upper() for d in DAYS), when.upper())
            md = re.search(r'(%s) (\d{1,2})' % '|'.join(m.upper() for m in MONTHS), when.upper())
            if wd:
                until = min(horizon, (_d(today) + datetime.timedelta(days=56)).isoformat())
                for ds in weekly(today, DAYS.index(wd.group(1).lower()), until):
                    out.append(_ev(title, ds, time.replace('PM', ' PM').replace('AM', ' AM').replace('  ', ' '), loc, 'Jamestown', 'Weekly at Chicken Ranch Casino Resort. Ages 21+.', url, src='casino'))
            elif md:
                ds = _infer_year(MONTHS.index(md.group(1).lower()) + 1, int(md.group(2)), today)
                if ds:
                    out.append(_ev(title, ds, time, loc, 'Jamestown', '', url, src='casino'))
    # bingo specials are sold on Eventbrite
    org = 'https://www.eventbrite.com/o/115112358211'
    from bs4 import BeautifulSoup
    r = get(org)
    links = sorted(set(re.findall(r'https://www\.eventbrite\.com/e/[a-z0-9-]+-tickets-\d+', r.text))) if r and r.status_code == 200 else []
    for u in links[:20]:
        e = get(u)
        if not e or e.status_code != 200:
            continue
        for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', e.text, re.S):
            try:
                d = json.loads(blob)
            except ValueError:
                continue
            for x in (d if isinstance(d, list) else [d]):
                if not isinstance(x, dict) or 'Event' not in str(x.get('@type', '')) or not x.get('startDate'):
                    continue
                st = x['startDate'][:10]
                tm = re.search(r'T(\d\d):(\d\d)', x['startDate'])
                time = ''
                if tm:
                    hh, mm = int(tm.group(1)), tm.group(2)
                    time = f'{(hh - 1) % 12 + 1}:{mm} {"PM" if hh >= 12 else "AM"}'
                place = (x.get('location') or {}).get('name', 'Chicken Ranch Casino')
                out.append(_ev(H.unescape(x.get('name', '')).replace(' at Chicken Ranch Casino Resort', '').replace(' at Chicken Ranch Casino', '').rstrip('!') + ' (Chicken Ranch)',
                               st, time, place + ', Jamestown', 'Jamestown', re.sub(r'\s+', ' ', H.unescape(x.get('description') or ''))[:200], u, src='casino'))
    return out


def casino_events(county, get, today, horizon):
    fns = {'amador': [jackson_rancheria, acorn_ridge, harrahs_norcal], 'tuolumne': [black_oak, lambda g, t: chicken_ranch(g, t, horizon)], 'calaveras': []}[county]
    out = []
    for f in fns:
        try:
            got = [e for e in f(get, today) if e['date'] >= today and e['date'] <= horizon]
            print(f'  {getattr(f, "__name__", "chicken_ranch")}: {len(got)} events')
            out += got
        except Exception as ex:
            print('  casino scraper failed', getattr(f, '__name__', f), ex)
    return out


# ------------------------------------------------------------------ local re-apply
def apply_local():
    """Swap the hand-added rows in raw/ and build/ events files for the current events.csv. No network."""
    today = datetime.date.today().isoformat()
    horizon = (datetime.date.today() + datetime.timedelta(days=200)).isoformat()
    for c in ('amador', 'calaveras', 'tuolumne'):
        for p in (f'raw/events_{c}.json', f'build/events_{c}.json'):
            fp = os.path.join(ROOT, p)
            if not os.path.exists(fp):
                continue
            ev = [e for e in json.load(open(fp)) if e.get('src') != 'manual'] + manual_events(c, today, horizon)
            json.dump(dedupe(ev), open(fp, 'w'), ensure_ascii=False, indent=0)
            print(p, len(ev))


def dedupe(ev):
    seen, uniq = set(), []
    for e in sorted(ev, key=lambda e: (e['date'], e['title'])):
        k = (e['date'], re.sub(r'[^a-z0-9]', '', e['title'].lower()))
        if k in seen or not e['title']:
            continue
        seen.add(k)
        uniq.append(e)
    return uniq


if __name__ == '__main__':
    apply_local()
