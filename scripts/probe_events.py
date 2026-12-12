"""One-off probe, round 2: dump upcoming events from the readable sources so they can be compared with the sites."""
import datetime, json, re, sys
import requests

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GoldCountryLocal-events-check'}
today = datetime.date.today()
end = today + datetime.timedelta(days=200)
out = {}


def tribe(name, base):
    evs, page = [], 1
    while page < 15:
        r = requests.get(f'{base}/wp-json/tribe/events/v1/events', params={'start_date': today.isoformat(), 'end_date': end.isoformat(), 'per_page': 50, 'page': page}, headers=UA, timeout=40)
        print(name, 'page', page, r.status_code, len(r.text))
        if r.status_code != 200:
            break
        j = r.json()
        for e in j.get('events', []):
            v = e.get('venue') or {}
            evs.append({'date': e['start_date'][:10], 'end': e['end_date'][:10], 'time': e['start_date'][11:16] if not e.get('all_day') else '', 'title': e['title'],
                        'venue': v.get('venue', '') if isinstance(v, dict) else '', 'city': v.get('city', '') if isinstance(v, dict) else '',
                        'addr': v.get('address', '') if isinstance(v, dict) else '', 'url': e.get('website') or e.get('url'), 'desc': re.sub('<[^>]+>', ' ', e.get('description') or '')[:300],
                        'cats': [c.get('name') for c in e.get('categories', [])]})
        if not j.get('next_rest_url'):
            break
        page += 1
    out[name] = evs
    print(name, len(evs), 'events')


for name, base in [('amadorwine', 'https://amadorwine.com'), ('visitmurphys', 'https://visitmurphys.com'), ('mymotherlode', 'https://www.mymotherlode.com')]:
    try:
        tribe(name, base)
    except Exception as ex:
        print(name, 'failed', ex)

# Sutter Creek Theatre JSON-LD
r = requests.get('https://suttercreektheatre.com/', headers=UA, timeout=30)
evs = []
for blob in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', r.text, re.S):
    try:
        d = json.loads(blob.strip())
    except ValueError:
        continue
    for x in (d if isinstance(d, list) else [d]):
        if isinstance(x, dict) and 'Event' in str(x.get('@type')):
            evs.append({'date': x.get('startDate', '')[:10], 'time': x.get('startDate', '')[11:16], 'title': x.get('name'), 'url': x.get('url'), 'desc': (x.get('description') or '')[:300]})
out['suttercreektheatre'] = evs
print('suttercreektheatre', len(evs))

# pages that need HTML reading: show what the event markup looks like
for u in ['https://sonoraca.com/calendar/', 'https://www.uniondemocrat.com/local-events/', 'https://railtown1897.org/visit/events', 'https://www.sierrarep.org/calendar/',
          'https://www.amadorarts.org/events/', 'https://volcanotheatre.net', 'https://amadorcountyfair.com/', 'https://www.ci.jackson.ca.us/calendar']:
    try:
        t = requests.get(u, headers=UA, timeout=30).text
    except Exception as ex:
        print('HTML', u, 'failed', ex); continue
    gens = re.findall(r'<meta name="generator" content="([^"]+)"', t)
    plug = sorted(set(re.findall(r'wp-content/plugins/([a-z0-9_-]+)/', t)))[:15]
    txt = re.sub(r'\s+', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S))
    txt = re.sub(r'<[^>]+>', ' | ', txt)
    hits = re.findall(r'.{0,80}\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}\b.{0,80}', txt)[:8]
    print('HTML', u, 'generator', gens, 'plugins', plug, 'iframes', re.findall(r'<iframe[^>]+src="([^"]+)"', t)[:3])
    for h in hits:
        print('     ', re.sub(r'(\s*\|\s*)+', ' | ', h)[:170])

json.dump(out, open('probe_out.json', 'w'))
print('JSONDUMP_START'); print(json.dumps(out)); print('JSONDUMP_END')
