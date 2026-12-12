"""One-off probe: which public event calendars can be read automatically? Prints a report; changes nothing."""
import json, re, sys
from urllib.parse import urlparse
import requests

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GoldCountryLocal-events-check'}
C = {
 'amador': ['https://www.amadorcounty.gov/calendar', 'https://www.amadorcounty.gov/iCalendar.aspx', 'https://www.suttercreek.org/calendar',
            'https://www.ci.jackson.ca.us/calendar', 'https://www.ione-ca.com/calendar', 'https://www.cityofplymouth.org/events',
            'https://suttercreektheater.com/', 'https://amadorchamber.com/events', 'https://www.amadorwine.com/events',
            'https://www.amadorarts.org/events', 'https://www.volcanotheatre.org/', 'https://www.amadorcountyfair.com/',
            'https://patch.com/california/amador-city-ca/calendar', 'https://www.ledger-dispatch.com/calendar/',
            'https://www.eventbrite.com/d/ca--jackson/all-events/', 'https://www.eventbrite.com/d/ca--sutter-creek/all-events/'],
 'calaveras': ['https://calaverasgov.us/Calendar.aspx', 'https://calaverasgov.us/iCalendar.aspx', 'https://www.angelscamp.gov/calendar',
               'https://calaveraschamber.org/events', 'https://visitmurphys.com/events/', 'https://www.calaveraswines.org/events',
               'https://www.frogtown.org/events', 'https://www.ironstonevineyards.com/concerts', 'https://patch.com/california/angels-ca/calendar',
               'https://www.calaverasenterprise.com/calendar/', 'https://www.eventbrite.com/d/ca--angels-camp/all-events/',
               'https://www.eventbrite.com/d/ca--murphys/all-events/', 'https://bearvalley.com/events/'],
 'tuolumne': ['https://www.tuolumnecounty.ca.gov/iCalendar.aspx', 'https://www.tuolumnecounty.ca.gov/Calendar.aspx', 'https://www.sonoraca.com/calendar',
              'https://www.sonorachamber.com/events', 'https://tcchamber.com/events-2', 'https://www.mymotherlode.com/community/events',
              'https://www.sierrarep.org/calendar', 'https://www.motherlodefair.org/events', 'https://www.uniondemocrat.com/calendar/',
              'https://www.railtown1897.org/events', 'https://patch.com/california/sonora/calendar',
              'https://www.eventbrite.com/d/ca--sonora/all-events/', 'https://www.twainhartecc.com/events'],
}
FEEDS = ['/wp-json/tribe/events/v1/events?per_page=5', '/?post_type=tribe_events&ical=1&eventDisplay=list', '/events/?ical=1']


def look(url):
    try:
        r = requests.get(url, headers=UA, timeout=25, allow_redirects=True)
    except Exception as ex:
        return f'ERR {type(ex).__name__}'
    t = r.text or ''
    ld = 0
    names = []
    for blob in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', t, re.S):
        try:
            d = json.loads(blob.strip())
        except ValueError:
            continue
        stack = [d]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack += x
            elif isinstance(x, dict):
                if 'Event' in str(x.get('@type', '')) and x.get('startDate'):
                    ld += 1
                    names.append(f"{x.get('startDate','')[:10]} {str(x.get('name',''))[:60]}")
                stack += [v for v in x.values() if isinstance(v, (list, dict))]
    vev = t.count('BEGIN:VEVENT')
    ics_links = sorted(set(re.findall(r'href="([^"]*(?:\.ics|ical|iCalendar|webcal)[^"]*)"', t, re.I)))[:4]
    tribe = 'tribe_events' in t or 'tribe-events' in t
    out = f'{r.status_code} {len(t)//1024}KB final={r.url[:70]} ld_events={ld} vevents={vev} tribe={tribe} ics_links={ics_links}'
    if names:
        out += '\n      ' + '\n      '.join(sorted(names)[:6])
    if vev:
        out += '\n      ' + '\n      '.join(re.findall(r'SUMMARY:(.*)', t)[:6])
    if url.endswith('per_page=5') and r.status_code == 200 and t.lstrip().startswith('{'):
        try:
            out += '\n      ' + '\n      '.join(f"{e['start_date'][:10]} {e['title'][:60]}" for e in r.json().get('events', []))
        except Exception:
            pass
    return out


for county, urls in C.items():
    print('=' * 20, county)
    seen_hosts = set()
    for u in urls:
        print('*', u, '\n   ', look(u))
        h = urlparse(u)
        base = f'{h.scheme}://{h.netloc}'
        if base in seen_hosts or 'eventbrite' in base or 'patch.com' in base:
            continue
        seen_hosts.add(base)
        for f in FEEDS:
            res = look(base + f)
            if res.startswith('200') and ('vevents=0' not in res or '\n' in res):
                print('   feed', f, '->', res)
sys.stdout.flush()
