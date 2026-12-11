"""Find each business's Facebook and Instagram from its own website.

  python scripts/socials.py      reads build/<county>.json, writes raw/socials.json

Only links a business puts on its own homepage are used, so we never guess between look-alike pages.
A handle that shows up on several unrelated websites is the web designer's or platform's, not the
business's, and is dropped. Sites checked in the last 60 days are skipped."""
import json, os, re, sys, datetime, collections
from concurrent.futures import ThreadPoolExecutor
import requests

UA = {'User-Agent': 'Mozilla/5.0 (compatible; GoldCountryDirectoryBot/1.0; +https://github.com/codeitwatson/gold-country-directory)'}
OUT = 'raw/socials.json'
FB_BAD = r'^(sharer|share|dialog|plugins|tr|policies|privacy|login|help|groups|events|watch|photo|photos|permalink|hashtag|story\.php|home\.php|business|ads|legal|terms|about|marketplace|gaming|pages/create|l\.php|v\d|wix|squarespace|godaddy|weebly|wordpress|shopify|facebook|fb|meta)$'
IG_BAD = r'^(p|reel|reels|explore|accounts|stories|tv|about|legal|developer|instagram|wix|squarespace|godaddy|shopify|wordpress)$'


def norm_site(u):
    return re.sub(r'^https?://(www\.)?', '', (u or '').lower()).rstrip('/')


def handles(html):
    html = html.replace('\\/', '/')
    fb, ig = collections.Counter(), collections.Counter()
    for m in re.finditer(r'(?:https?:)?//(?:www\.|m\.|web\.)?(?:facebook|fb)\.com/([^"\'\s<>?#]+)(\?id=\d+)?', html, re.I):
        path, q = m.group(1).strip('/'), m.group(2) or ''
        if path.lower() == 'profile.php' and q:
            fb['profile.php' + q] += 1; continue
        if path.lower().startswith('pages/'):
            parts = path.split('/')
            if len(parts) >= 3: fb['/'.join(parts[:3])] += 1
            continue
        h = path.split('/')[0]
        if re.match(r'^[A-Za-z0-9.\-]{3,80}$', h) and not re.match(FB_BAD, h, re.I):
            fb[h] += 1
    for m in re.finditer(r'(?:https?:)?//(?:www\.)?instagram\.com/([A-Za-z0-9._]{1,30})/?(?=["\'\s<>?#/]|$)', html, re.I):
        h = m.group(1)
        if not re.match(IG_BAD, h, re.I) and not h.startswith('.'):
            ig[h] += 1
    pick = lambda c: c.most_common(1)[0][0] if c else ''
    return pick(fb), pick(ig)


def check(site):
    try:
        r = requests.get(site, headers=UA, timeout=12, allow_redirects=True)
        if r.status_code != 200 or 'html' not in r.headers.get('content-type', ''):
            return site, None
        return site, handles(r.text[:1_500_000])
    except requests.RequestException:
        return site, None


def main():
    found = json.load(open(OUT)) if os.path.exists(OUT) else {}
    cutoff = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    sites = set()
    for c in ('amador', 'calaveras', 'tuolumne'):
        for r in json.load(open(f'build/{c}.json')):
            w = r.get('website') or ''
            if w and not re.search(r'facebook\.com|instagram\.com|google\.|yelp\.', w) and found.get(norm_site(w), {}).get('checked', '') < cutoff:
                sites.add(w)
    print('websites to check:', len(sites))
    today = datetime.date.today().isoformat()
    done = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        for site, res in ex.map(check, sorted(sites)):
            k = norm_site(site)
            if res is None:
                found[k] = {**found.get(k, {}), 'checked': today, 'ok': False}
                continue
            fb, ig = res
            found[k] = {'fb': fb, 'ig': ig, 'checked': today, 'ok': True}
            done += 1
    # a handle linked from several unrelated sites belongs to a designer or platform
    for key in ('fb', 'ig'):
        n = collections.Counter(v.get(key, '').lower() for v in found.values() if v.get(key))
        for v in found.values():
            if v.get(key) and n[v[key].lower()] >= 3:
                v[key] = ''
    json.dump(found, open(OUT, 'w'), indent=0, sort_keys=True)
    print('read', done, 'sites | facebook', sum(1 for v in found.values() if v.get('fb')), '| instagram', sum(1 for v in found.values() if v.get('ig')))


if __name__ == '__main__':
    main()
