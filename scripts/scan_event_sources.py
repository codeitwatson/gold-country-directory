"""One-off scan: which websites in the directory (plus civic and news sites) publish events we can read automatically?
Prints a JSON report between SCAN_JSON markers. Changes nothing."""
import concurrent.futures as cf, datetime, json, re, sys
from urllib.parse import urlparse, urljoin, unquote
import requests

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GoldCountryLocal-events-check (+https://goldcountrylocal.com)'}
TODAY = datetime.date.today().isoformat()
SKIP = re.compile(r'facebook|instagram|yelp|google\.|business\.site|linktr|tripadvisor|godaddysites|wixsite\.com/?$', re.I)
EVLINK = re.compile(r'href=["\']([^"\'#]*?/(?:events?|calendar|whats-?on|happenings|concerts?|live-music|shows?|schedule|entertainment)(?:/[^"\']*)?)["\']', re.I)
EXTRA = {  # civic, community and news sites to check like any other website (county: url)
 'amador': ['https://www.ci.jackson.ca.us', 'https://www.suttercreek.org', 'https://www.ione-ca.com', 'https://www.cityofplymouth.org', 'https://www.amadorcounty.gov',
            'https://directory.myione.com/calendar', 'https://myione.com', 'https://amadorchamber.com', 'https://www.amadorlibrary.org', 'https://www.amadorarts.org',
            'https://amadorcountyfair.com', 'https://www.ledger.news', 'https://prestoncastle.org', 'https://www.volcanotheatre.org', 'https://www.amadorcountymuseum.org',
            'https://visitamador.com', 'https://www.suttercreekbusiness.com', 'https://www.plymouthcalifornia.com', 'https://kennedygoldmine.com'],
 'calaveras': ['https://www.angelscamp.gov', 'https://calaverasgov.us', 'https://calaveraschamber.org', 'https://calaveraslibrary.org', 'https://www.frogtown.org',
               'https://www.calaverasenterprise.com', 'https://gocalaveras.com', 'https://www.ironstonevineyards.com', 'https://bearvalley.com', 'https://www.calaverasarts.org',
               'https://www.angelscampbusiness.com', 'https://www.calaveraswines.org', 'https://www.arnoldcalifornia.com'],
 'tuolumne': ['https://www.sonoraca.com', 'https://www.tuolumnecounty.ca.gov', 'https://tcchamber.com', 'https://www.sonorachamber.com', 'https://www.motherlodefair.org',
              'https://www.uniondemocrat.com', 'https://www.sierrarep.org', 'https://railtown1897.org', 'https://www.twainhartecc.com', 'https://www.tcarts.org',
              'https://www.visittuolumne.com', 'https://www.columbiacalifornia.com', 'https://www.groveland.org'],
}


def get(url, **kw):
    try:
        r = requests.get(url, headers=UA, timeout=kw.pop('timeout', 15), allow_redirects=True, **kw)
        if r.status_code == 200:
            r.encoding = r.encoding if r.encoding and r.encoding.lower() != 'iso-8859-1' else 'utf-8'
            return r
    except Exception:
        return None
    return None


def ld_events(text):
    out = []
    for blob in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', text, re.S):
        try:
            stack = [json.loads(blob.strip())]
        except ValueError:
            continue
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack += x
            elif isinstance(x, dict):
                if 'Event' in str(x.get('@type', '')) and str(x.get('startDate', ''))[:10] >= TODAY:
                    loc = x.get('location') or {}
                    if isinstance(loc, list):
                        loc = loc[0] if loc else {}
                    addr = loc.get('address', '') if isinstance(loc, dict) else ''
                    if isinstance(addr, dict):
                        addr = ' '.join(str(addr.get(k, '')) for k in ('streetAddress', 'addressLocality', 'postalCode'))
                    out.append({'d': str(x['startDate'])[:16], 't': str(x.get('name', ''))[:80], 'loc': (str(loc.get('name', '')) if isinstance(loc, dict) else '') + ' ' + str(addr)})
                stack += [v for v in x.values() if isinstance(v, (list, dict))]
    return out


def ics_count(url):
    r = get(url, timeout=25)
    if not r or 'BEGIN:VCALENDAR' not in r.text[:3000]:
        return None
    n, samples = 0, []
    for blk in r.text.split('BEGIN:VEVENT')[1:]:
        m = re.search(r'DTSTART[^:\n]*:(\d{8})', blk)
        rr = 'RRULE' in blk
        if m and (m.group(1) >= TODAY.replace('-', '') or rr):
            n += 1
            s = re.search(r'SUMMARY[^:\n]*:(.*)', blk)
            if s and len(samples) < 4:
                samples.append(m.group(1) + ' ' + s.group(1).strip()[:60])
    return {'upcoming': n, 'samples': samples}


def scan(site, county, names):
    url = site if site.startswith('http') else 'https://' + site
    r = get(url)
    if not r:
        return None
    html, base = r.text[:2_000_000], r.url
    res = {'site': site, 'county': county, 'names': names[:3], 'final': base, 'found': []}
    pages = [(base, html)]
    for href in list(dict.fromkeys(EVLINK.findall(html)))[:3]:
        u = urljoin(base, href)
        if urlparse(u).netloc.removeprefix('www.') != urlparse(base).netloc.removeprefix('www.'):
            continue
        p = get(u)
        if p:
            pages.append((p.url, p.text[:2_000_000]))
    alltext = '\n'.join(t for _, t in pages)
    # The Events Calendar (WordPress)
    if re.search(r'tribe-events|/wp-json/tribe|tribe_events', alltext):
        root = f'{urlparse(base).scheme}://{urlparse(base).netloc}'
        j = get(root + '/wp-json/tribe/events/v1/events', params={'per_page': 5, 'start_date': TODAY})
        try:
            d = j.json() if j else None
            if d is not None:
                res['found'].append({'type': 'tribe', 'feed': root, 'upcoming': d.get('total', 0), 'samples': [e['start_date'][:10] + ' ' + e['title'][:60] for e in d.get('events', [])[:4]]})
        except ValueError:
            pass
        if not any(f['type'] == 'tribe' for f in res['found']):
            c = ics_count(root + '/events/?ical=1')
            if c:
                res['found'].append({'type': 'tribe-ics', 'feed': root + '/events/?ical=1', **c})
    # schema.org JSON-LD events
    for u, t in pages:
        ev = ld_events(t)
        if ev:
            res['found'].append({'type': 'jsonld', 'feed': u, 'upcoming': len(ev), 'samples': [e['d'] + ' ' + e['t'] + ' @ ' + e['loc'][:40] for e in ev[:4]]})
            break
    # Google Calendar embeds and iCal links
    gcal = set()
    for m in re.finditer(r'calendar\.google\.com/calendar/(?:u/\d/)?embed\?([^"\'<> ]+)', alltext):
        for s in re.findall(r'(?:^|&|&amp;)src=([^&]+)', m.group(1)):
            gcal.add(unquote(s))
    for s in list(gcal)[:4]:
        c = ics_count(f'https://calendar.google.com/calendar/ical/{requests.utils.quote(s, safe="")}/public/basic.ics')
        if c:
            res['found'].append({'type': 'gcal', 'feed': f'https://calendar.google.com/calendar/ical/{requests.utils.quote(s, safe="")}/public/basic.ics', **c})
    for href in list(dict.fromkeys(re.findall(r'href=["\']((?:webcal|https?)://[^"\']+?(?:\.ics|[?&]ical=1|/ical/?)[^"\']*)["\']', alltext)))[:3]:
        c = ics_count(href.replace('webcal://', 'https://'))
        if c and c['upcoming']:
            res['found'].append({'type': 'ics', 'feed': href, **c})
    # Squarespace event collections
    if 'squarespace' in html.lower():
        for u, _ in pages[1:]:
            j = get(u.split('?')[0] + '?format=json')
            try:
                d = j.json() if j else None
            except ValueError:
                d = None
            if d and isinstance(d.get('upcoming'), list):
                res['found'].append({'type': 'squarespace', 'feed': u.split('?')[0] + '?format=json', 'upcoming': len(d['upcoming']),
                                     'samples': [datetime.datetime.utcfromtimestamp(e.get('startDate', 0) / 1000).strftime('%Y-%m-%d') + ' ' + e.get('title', '')[:60] for e in d['upcoming'][:4]]})
                break
    # things we can't read but should know about
    notes = []
    for pat, label in [(r'wix-events|wixstatic.*events|"events-app"', 'wix-events'), (r'eventbrite\.com/(?:e|o)/', 'eventbrite-links'), (r'time\.ly|timely', 'timely'),
                       (r'localist', 'localist'), (r'elfsight', 'elfsight'), (r'addevent', 'addevent'), (r'cityspark|evvnt', 'cityspark/evvnt'), (r'growthzone|chambermaster', 'growthzone'),
                       (r'civicplus|/Calendar\.aspx', 'civicplus'), (r'bloxcms|townnews|/calendar/search/', 'blox'), (r'fareharbor', 'fareharbor'), (r'tockify', 'tockify')]:
        if re.search(pat, alltext, re.I):
            notes.append(label)
    res['notes'] = notes
    res['eventpages'] = [u for u, _ in pages[1:]]
    return res if res['found'] or res['eventpages'] or notes else None


def blox(name, root):
    d1 = TODAY
    d2 = (datetime.date.today() + datetime.timedelta(days=60)).isoformat()
    out = {'site': name}
    for f in ('json', 'ical', 'ics', 'rss'):
        r = get(f'{root}/calendar/search/', params={'l': 100, 'unrolled': 1, 's': 'start_time', 'sd': 'asc', 'd1': d1, 'd2': d2, 'f': f}, timeout=30)
        out[f] = (r.status_code, len(r.text), r.headers.get('content-type', ''), r.text[:300].replace('\n', ' ')) if r else None
    return out


def eventbrite(town):
    r = get(f'https://www.eventbrite.com/d/ca--{town}/all-events/', timeout=25)
    if not r:
        return {'town': town, 'status': None}
    ev = ld_events(r.text)
    return {'town': town, 'n': len(ev), 'samples': [e['d'] + ' ' + e['t'] + ' @ ' + e['loc'][:50] for e in ev[:12]]}


if __name__ == '__main__':
    sites = {}
    for c in ('amador', 'calaveras', 'tuolumne'):
        for b in json.load(open(f'data/{c}/businesses.json')):
            w = b.get('website') or ''
            if w.startswith('http') and not SKIP.search(w):
                host = urlparse(w).netloc.lower().removeprefix('www.')
                s = sites.setdefault(host, {'county': c, 'names': []})
                s['names'].append(b['name'])
        for u in EXTRA[c]:
            sites.setdefault(u, {'county': c, 'names': ['(civic/news) ' + urlparse(u).netloc]})
    print('sites to scan:', len(sites)); sys.stdout.flush()
    results = []
    with cf.ThreadPoolExecutor(24) as ex:
        futs = {ex.submit(scan, k, v['county'], v['names']): k for k, v in sites.items()}
        for i, f in enumerate(cf.as_completed(futs)):
            try:
                r = f.result()
            except Exception as e:
                r = None
            if r:
                results.append(r)
            if i % 200 == 0:
                print('done', i); sys.stdout.flush()
    report = {'scanned': len(sites), 'sites': results,
              'blox': [blox('ledger', 'https://www.ledger.news'), blox('uniondemocrat', 'https://www.uniondemocrat.com'), blox('calaverasenterprise', 'https://www.calaverasenterprise.com')],
              'eventbrite': [eventbrite(t) for t in ('ione', 'jackson', 'sutter-creek', 'plymouth', 'pine-grove', 'angels-camp', 'murphys', 'san-andreas', 'arnold', 'valley-springs', 'sonora', 'jamestown', 'twain-harte', 'groveland', 'columbia')]}
    print('SCAN_JSON_START'); print(json.dumps(report)); print('SCAN_JSON_END')
