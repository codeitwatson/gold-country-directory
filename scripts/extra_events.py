"""Events that don't come from the county tourism calendars:

  events.csv        hand-added events (one-offs and weekly repeats), edited in the repo
  casino_events()   Jackson Rancheria, Acorn Ridge, Black Oak and Chicken Ranch, read from their own sites every morning.
                  Harrah's Northern California blocks automated reads, so its lineup is added to events.csv by hand.
  community_events() public calendars with machine-readable feeds: Amador Vintners, Sutter Creek Theatre and
                  the myMotherLode.com community calendar (see COMMUNITY). Visit Murphys answers automated reads with a
                  bot check, so it is not read; its bigger events reach us through GoCalaveras and myMotherLode.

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
    return BeautifulSoup(r.content, 'html.parser', from_encoding='utf-8')


def _lines(soup):
    for t in soup(['script', 'style', 'noscript']):
        t.decompose()
    return [re.sub(r'\s+', ' ', l).strip() for l in soup.get_text('\n').split('\n') if l.strip()]


def jackson_rancheria(get, today):
    url = 'https://jacksoncasino.com/entertain/'
    s = _soup(get, url)
    if not s:
        return []
    out = []
    for h in s.select('h3.c-block__title, .c-block__body h3'):
        for br in h.find_all('br'):
            br.replace_with('\n')
        parts = [re.sub(r'\s+', ' ', p).strip() for p in h.get_text().split('\n') if p.strip()]
        body = re.sub(r'\s+', ' ', h.find_parent(class_=re.compile('c-block__body')).get_text(' ') if h.find_parent(class_=re.compile('c-block__body')) else h.parent.get_text(' '))
        m = re.search(r'(%s) (\d{1,2}), (\d{4})' % '|'.join(m.title() for m in MONTHS), body)
        if not parts or not m:
            continue
        sub = ' '.join(parts[1:])
        out.append(_ev(parts[0], f'{int(m.group(3)):04d}-{MONTHS.index(m.group(1).lower()) + 1:02d}-{int(m.group(2)):02d}', '7:00 PM (doors 5:30 PM)',
                       'Jackson Rancheria Casino Resort, Grand Oak Ballroom, 12222 New York Ranch Road', 'Jackson',
                       ((sub + '. ') if sub else '') + 'Part of the tribute concert series at Jackson Rancheria. Reserved seating, ages 18+, tickets from $35.', url, src='casino'))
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
    """Not run: caesars.com blocks automated requests. Harrah's Louie's lineup goes in events.csv by hand."""
    url = 'https://www.caesars.com/harrahs-northern-california/things-to-do/nightlife/live-at-louies/entertainment-calendar'
    s = _soup(get, url)
    if not s:
        return []
    L = _lines(s)
    print("  harrah's page lines:", len(L), '|', ' / '.join(L[:6])[:200])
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
    out, links = [], set()
    if s:
        links |= set(re.findall(r'https://www\.eventbrite\.com/e/[a-z0-9-]+-tickets-\d+', str(s)))
        L = _lines(s)
        start = next((i for i, l in enumerate(L) if l.upper() == 'ENTERTAINMENT'), 0)
        for i in range(start + 2, len(L) - 1):
            l = L[i].upper()
            wd = re.match(r'^(%s)S$' % '|'.join(d.upper() for d in DAYS), l)
            md = re.match(r'^(%s) (\d{1,2})$' % '|'.join(m.upper() for m in MONTHS), l)
            if not (wd or md):
                continue
            fix = lambda x: re.sub(r'\b(Dj|Mma|Nye|Ufc)\b', lambda m: m.group(1).upper(), x.title())
            title, sub, time = fix(L[i - 2]), L[i - 1], L[i + 1]
            if re.search(r'BUY TICKETS|DETAILS', title, re.I):
                continue
            time = re.sub(r'(\d)(AM|PM)', r'\1 \2', time.upper()).replace(' - ', ' to ').replace('-', ' to ')
            time = time.replace('DOORS ', 'Doors ').replace(' | SHOW ', ', show ')
            venue = 'Chicken Ranch Casino Resort, 9100 People of the Mountain Road'
            blurb = fix(sub) + ' at Chicken Ranch Casino Resort. Ages 21+.'
            if sub.upper() in ('PROPER & PLUME', 'PROPER AND PLUME'):
                venue = 'Chicken Ranch Casino Resort, Proper & Plume, 9100 People of the Mountain Road'
                blurb = 'At Proper & Plume inside Chicken Ranch Casino Resort. Ages 21+.'
            if wd:
                until = min(horizon, (_d(today) + datetime.timedelta(days=56)).isoformat())
                for ds in weekly(today, DAYS.index(wd.group(1).lower()), until):
                    out.append(_ev(title, ds, time, venue, 'Jamestown', blurb, url, src='casino'))
            else:
                ds = _infer_year(MONTHS.index(md.group(1).lower()) + 1, int(md.group(2)), today)
                if ds:
                    out.append(_ev(title, ds, time, venue, 'Jamestown', blurb, url, src='casino'))
    home = get('https://chickenranchcasinoresort.com/')
    if home is not None and home.status_code == 200:
        links |= set(re.findall(r'https://www\.eventbrite\.com/e/[a-z0-9-]+-tickets-\d+', home.text))
    # bingo specials are sold on Eventbrite
    r = get('https://www.eventbrite.com/o/115112358211')
    if r is not None and r.status_code == 200:
        links |= set(re.findall(r'https://www\.eventbrite\.com/e/[a-z0-9-]+-tickets-\d+', r.text))
    print('  chicken ranch eventbrite links:', len(links))
    for u in sorted(links)[:20]:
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
    fns = {'amador': [jackson_rancheria, acorn_ridge], 'tuolumne': [black_oak, lambda g, t: chicken_ranch(g, t, horizon)], 'calaveras': []}[county]
    out = []
    for f in fns:
        try:
            got = [e for e in f(get, today) if e['date'] >= today and e['date'] <= horizon]
            print(f'  {getattr(f, "__name__", "chicken_ranch")}: {len(got)} events')
            out += got
        except Exception as ex:
            print('  casino scraper failed', getattr(f, '__name__', f), ex)
    return out


# ------------------------------------------------------------------ community calendars
# Public calendars that publish machine-readable events. The list lives in event_sources.csv (repo root):
#   type: tribe (The Events Calendar REST API), ics (iCal feed), jsonld (schema.org Event markup on a page),
#         squarespace (Squarespace events collection ?format=json), ledger (BLOX newspaper calendar page)
#   county/town/venue: used when an event gives no location (a single business's own calendar). Events whose
#         location is outside the three counties are dropped.
SKIP = re.compile(r'board of supervisors|planning commission|city council|council meeting|town hall meeting|committee meeting|board meeting|'
                  r'agenda|public hearing|memorial service|celebration of life|funeral|obituar|\bcanceled\b|\bcancelled\b|\bpostponed\b|'
                  r'wine club (?:party|pick-?up|release)|club members?\b|members only|member event|\bclosed\b|closes at|sponsorship|'
                  r'treatment center|staff meeting|early release|vacation|field trip|holiday office|wine club\b|\bmtg\b|al-anon|alcoholics anonymous|narcotics anonymous|\bAA meeting|grief support|support group', re.I)
OUTSIDE = re.compile(r'\b(?:CA|California)\b[ ,]*\d{5}|\b\d{5}\b|,\s*(?:CA|California)\b', re.I)

FAR = re.compile(r'\b(Sacramento|Stockton|Lodi|Modesto|Elk Grove|Folsom|Roseville|Placerville|Rancho Cordova|Galt|Manteca|Oakdale|Turlock|Merced|Fresno|San Jose|San Francisco|Oakland|Bay Area|Reno|Tahoe)\b')


def _clean(s):
    s = H.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
    return re.sub(r'\s+', ' ', s).strip()


def _blurb(s, n=200):
    t = _clean(s)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', t)
    out = ''
    for p in parts:
        if len(out) + len(p) > n and out:
            break
        out = (out + ' ' + p).strip()
    if len(out) > n:
        out = out[:n].rsplit(' ', 1)[0] + '...'
    return out.replace('\u2014', ', ')


def _time(hhmm):
    m = re.match(r'(\d\d):(\d\d)', hhmm or '')
    if not m or hhmm.startswith('00:00'):
        return ''
    h = int(m.group(1))
    return f'{(h - 1) % 12 + 1}:{m.group(2)} {"pm" if h >= 12 else "am"}'


def _where(text, default_county=None, city=''):
    """(county, town) for an event location; (None, '') when it is outside the three counties.
    city: an explicit locality from the feed. text: venue name and address. With neither, use default_county."""
    from process import find_town
    for probe in ([city] if city else []) + [text]:
        if not probe:
            continue
        for c in ('amador', 'calaveras', 'tuolumne'):
            t = find_town(probe, c)
            if t:
                return c, t
    if city or (text and OUTSIDE.search(text)):
        return None, ''
    return default_county, ''


def _keep(title):
    """False for titles we never list, and for titles that name a town outside the three counties ("Festival of Grapes, San Jose, CA")."""
    if not title or SKIP.search(title):
        return False
    if FAR.search(title):
        return False
    m = re.search(r'([A-Z][a-z]+(?: [A-Z][a-z]+)?),? (?:CA|California)\b', title)
    return not m or bool(_where(m.group(1) + ', CA', None)[0])


def _bucket():
    return {'amador': [], 'calaveras': [], 'tuolumne': []}


def tribe_calendar(get, base, src, today, horizon, default_county=None, default_town='', default_venue=''):
    """Sites running The Events Calendar (WordPress) expose /wp-json/tribe/events/v1/events."""
    out, page = _bucket(), 1
    base = base.rstrip('/')
    while page <= 20:
        r = get(f'{base}/wp-json/tribe/events/v1/events', params={'start_date': today, 'end_date': horizon, 'per_page': 50, 'page': page})
        if not r or r.status_code != 200:
            print(f'  {src}: page {page} failed', r.status_code if r else 'no response')
            break
        try:
            j = r.json()
        except ValueError:
            print(f'  {src}: not JSON')
            break
        for e in j.get('events', []):
            title = _clean(e.get('title'))
            if not _keep(title):
                continue
            v = e.get('venue') if isinstance(e.get('venue'), dict) else {}
            where = ' '.join(filter(None, [v.get('venue'), v.get('address'), v.get('city'), v.get('zip')]))
            county, town = _where(where, default_county, v.get('city', ''))
            if not county:
                continue
            out[county].append(_ev(title, e['start_date'][:10], '' if e.get('all_day') else _time(e['start_date'][11:16]),
                                   _clean(v.get('venue')) or default_venue or town or default_town, town or default_town,
                                   _blurb(e.get('description') or e.get('excerpt')), e.get('website') or e.get('url') or '', e.get('end_date', '')[:10], src=src))
        if not j.get('next_rest_url'):
            break
        page += 1
    return out


def ical_calendar(get, url, src, today, horizon, default_county=None, default_town='', default_venue=''):
    """A plain iCal feed. Recurring rules are not expanded (these feeds list each occurrence)."""
    out = _bucket()
    r = get(url, timeout=90)
    if r is not None:
        r.encoding = 'utf-8'
    if not r or r.status_code != 200 or 'BEGIN:VCALENDAR' not in r.text[:3000]:
        print(f'  {src}: feed failed', r.status_code if r else 'no response')
        return out
    text = re.sub(r'\r?\n[ \t]', '', r.text)  # unfold long lines
    unesc = lambda s: s.replace('\\n', ' ').replace('\\,', ',').replace('\\;', ';').replace('\\\\', '\\')
    for block in text.split('BEGIN:VEVENT')[1:]:
        f = {}
        for line in block.split('\n'):
            m = re.match(r'([A-Z-]+)(;[^:]*)?:(.*)', line.strip())
            if m and m.group(1) not in f:
                f[m.group(1)] = (m.group(2) or '', m.group(3))
        st = f.get('DTSTART', ('', ''))[1]
        if not re.match(r'\d{8}', st):
            continue
        date = f'{st[:4]}-{st[4:6]}-{st[6:8]}'
        en = f.get('DTEND', ('', ''))[1]
        end = f'{en[:4]}-{en[4:6]}-{en[6:8]}' if re.match(r'\d{8}', en) else ''
        if 'VALUE=DATE' in f.get('DTEND', ('', ''))[0] and end:  # all-day DTEND is exclusive
            end = (_d(end) - datetime.timedelta(days=1)).isoformat()
        if (end or date) < today or date > horizon:
            continue
        title = _clean(unesc(f.get('SUMMARY', ('', ''))[1]))
        if not _keep(title):
            continue
        loc = _clean(unesc(f.get('LOCATION', ('', ''))[1]))
        county, town = _where(loc, default_county)
        if not county:
            continue
        tm = _time(st[9:11] + ':' + st[11:13]) if 'T' in st and 'VALUE=DATE' not in f['DTSTART'][0] else ''
        venue = (loc.split(',')[0].strip() if loc else '') or default_venue or town or default_town
        out[county].append(_ev(title, date, tm, venue[:80], town or default_town, _blurb(unesc(f.get('DESCRIPTION', ('', ''))[1])),
                               f.get('URL', ('', ''))[1].strip(), end, src=src))
    return out


def jsonld_calendar(get, url, src, today, horizon, default_county=None, default_town='', default_venue=''):
    out = _bucket()
    r = get(url)
    if not r or r.status_code != 200:
        print(f'  {src}: page failed', r.status_code if r else 'no response')
        return out
    stack, page = [], r.content.decode('utf-8', 'replace')
    for blob in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, re.S):
        try:
            stack.append(json.loads(blob.strip()))
        except ValueError:
            pass
    seen = set()
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack += x
            continue
        if not isinstance(x, dict):
            continue
        stack += [v for v in x.values() if isinstance(v, (list, dict))]
        if 'Event' not in str(x.get('@type', '')) or not x.get('startDate'):
            continue
        title = _clean(x.get('name'))
        date = str(x['startDate'])[:10]
        if not _keep(title) or date < today or date > horizon or (title, date) in seen:
            continue
        seen.add((title, date))
        loc = x.get('location') or {}
        loc = loc[0] if isinstance(loc, list) and loc else loc
        lname, addr, city = '', '', ''
        if isinstance(loc, dict):
            lname = _clean(str(loc.get('name', '')))
            a = loc.get('address') or ''
            if isinstance(a, dict):
                city = str(a.get('addressLocality', ''))
                a = ' '.join(str(a.get(k, '')) for k in ('streetAddress', 'addressLocality', 'addressRegion', 'postalCode'))
            addr = _clean(str(a))
        county, town = _where(lname + ' ' + addr, default_county, city)
        if not county:
            continue
        out[county].append(_ev(title, date, _time(str(x['startDate'])[11:16]), lname or default_venue or town or default_town, town or default_town,
                               _blurb(x.get('description')), x.get('url') or url, str(x.get('endDate', ''))[:10], src=src))
    return out


def squarespace_calendar(get, url, src, today, horizon, default_county=None, default_town='', default_venue=''):
    """Squarespace event collections: <collection url>?format=json lists upcoming events."""
    out = _bucket()
    r = get(url)
    try:
        j = r.json() if r and r.status_code == 200 else None
    except ValueError:
        j = None
    if not j:
        print(f'  {src}: feed failed', r.status_code if r else 'no response')
        return out
    root = re.match(r'https?://[^/]+', url).group(0)
    tz = datetime.timezone(datetime.timedelta(hours=-8))
    for e in j.get('upcoming', []):
        title = _clean(e.get('title'))
        st = datetime.datetime.fromtimestamp(e.get('startDate', 0) / 1000, tz)
        en = datetime.datetime.fromtimestamp(e.get('endDate', 0) / 1000, tz) if e.get('endDate') else None
        date = st.date().isoformat()
        if not _keep(title) or date < today or date > horizon:
            continue
        loc = e.get('location') or {}
        where = ' '.join(str(loc.get(k, '')) for k in ('addressTitle', 'addressLine1', 'addressLine2'))
        county, town = _where(where, default_county)
        if not county:
            continue
        tm = st.strftime('%H:%M')
        out[county].append(_ev(title, date, _time(tm), _clean(loc.get('addressTitle', '')) or default_venue or town or default_town, town or default_town,
                               _blurb(e.get('excerpt') or e.get('body')), root + (e.get('fullUrl') or ''), en.date().isoformat() if en else '', src=src))
    return out


def ledger_calendar(get, url, src, today, horizon, default_county=None, default_town='', default_venue=''):
    """BLOX newspaper calendar page (ledger.news/calendar/): one page read per day, no detail pages
    (the site rate-limits rapid requests). Each card has a title, an ISO start time and a short lead."""
    out = _bucket()
    r = get(url)
    if not r or r.status_code != 200:
        print(f'  {src}: page failed', r.status_code if r else 'no response')
        return out
    page = r.content.decode('utf-8', 'replace')
    seen = set()
    for art in re.findall(r'<article[^>]*>(.*?)</article>', page, re.S):
        a = re.search(r'href="([^"]*/calendar/[^"]*event_[0-9a-f-]+\.html)"[^>]*aria-label="([^"]+)"', art)
        dt = re.search(r'datetime="(\d{4}-\d\d-\d\d)T(\d\d:\d\d)', art)
        if not a or not dt:
            continue
        title, date = _clean(a.group(2)), dt.group(1)
        if (title, date) in seen or not _keep(title) or date < today or date > horizon:
            continue
        seen.add((title, date))
        lead = re.search(r'class="card-lead"[^>]*>(.*?)</div>', art, re.S)
        lead = _clean(lead.group(1)) if lead else ''
        county, town = _where(title + ' ' + lead, default_county)
        if not county:
            continue
        out[county].append(_ev(title, date, _time(dt.group(2)), default_venue or town, town or default_town, _blurb(lead), urljoin(url, a.group(1)), src=src))
    return out


READERS = {'tribe': tribe_calendar, 'ics': ical_calendar, 'jsonld': jsonld_calendar, 'squarespace': squarespace_calendar, 'ledger': ledger_calendar}
_community_cache = {}


def sources():
    path = os.path.join(ROOT, 'event_sources.csv')
    return [r for r in csv.DictReader(l for l in open(path, encoding='utf-8') if not l.startswith('#')) if (r.get('type') or '').strip() in READERS]


def community_events(county, get, today, horizon):
    """Read every community calendar once per run (they can cover several counties) and return this county's events."""
    if not _community_cache:
        for s in sources():
            label = s.get('name') or s['url']
            src = re.sub(r'^(?:https?://)?(?:www\.)?', '', s['url']).split('/')[0]
            try:
                got = READERS[s['type'].strip()](get, s['url'].strip(), src, today, horizon, (s.get('county') or '').strip() or None,
                                                 (s.get('town') or '').strip(), (s.get('venue') or '').strip())
                print(f'  {label}: ' + ', '.join(f'{c} {len(v)}' for c, v in got.items() if v) or f'  {label}: none')
            except Exception as ex:
                print(f'  {label}: failed', ex)
                got = {}
            for c, v in got.items():
                _community_cache.setdefault(c, []).extend(v)
        _community_cache.setdefault('_done', [])
    return list(_community_cache.get(county, []))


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


PRIORITY = {'': 0, None: 0, 'casino': 1, 'manual': 2}  # tourism calendars win, community calendars last


def _key(title):
    t = re.sub(r'&#?\w+;', '', title.lower())
    t = re.sub(r'\b(the|a|an|at|in|of|and|presents?|live music|annual|\d+(st|nd|rd|th))\b', ' ', t)
    return re.sub(r'[^a-z0-9]', '', t)


STOP = set('the a an at in of and for with on to by from our your its is are presents present live music annual day days event events night'.split())


def _words(title):
    t = re.sub(r'&#?\w+;', ' ', title.lower())
    return [w for w in re.findall(r'[a-z0-9]+', t) if w not in STOP and not re.fullmatch(r'\d+(st|nd|rd|th)?', w)]


def _same(a, b, town_a='', town_b=''):
    """True when two titles on the same day are the same event.
    Either one simplified title contains the other's first 14 letters, or (same town) at least
    half of the shorter title's words appear in the other, counting an acronym such as TCCC as the words it stands for."""
    ka, kb = _key(a), _key(b)
    if ka == kb or (len(ka) >= 10 and len(kb) >= 10 and (ka[:14] in kb or kb[:14] in ka)):
        return True
    if not town_a or town_a != town_b:
        return False
    wa, wb = _words(a), _words(b)
    if not wa or not wb:
        return False
    if len(wa) > len(wb):
        wa, wb = wb, wa
    initials = ''.join(w[0] for w in wb)
    hit = sum(1 for w in wa if w in wb or (2 < len(w) < 6 and w.isalpha() and w in initials))
    return hit >= 2 and hit * 2 >= len(wa)


def dedupe(ev):
    """One row per event per day. The same event listed by two calendars ('Holiday Market at Vino Noceto' and
    'Vino Noceto - Holiday Market', 'TCCC Holiday Mixer' and 'Tuolumne County Chamber of Commerce Holiday Mixer')
    counts once; the tourism calendar's listing wins."""
    by_day = {}
    for e in sorted(ev, key=lambda e: (e['date'], PRIORITY.get(e.get('src'), 3), e['title'])):
        if not e['title']:
            continue
        day = by_day.setdefault(e['date'], [])
        if any(_same(e['title'], o['title'], e.get('town') or '', o.get('town') or '') for o in day):
            continue
        day.append(e)
    return [e for d in sorted(by_day) for e in by_day[d]]

if __name__ == '__main__':
    apply_local()
