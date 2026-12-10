"""Build search and answer-engine files for the three county sites and goldcountrylocal.com.

Writes (all served by GitHub Pages at https://goldcountrylocal.com/):
  sitemaps/<county>.xml      every page, town, category and business URL on the county domain
  llms/<county>.txt          plain-text guide to the county and every listing, for AI crawlers
  sitemap.xml                pages of goldcountrylocal.com itself
And copies for pasting into GHL (Settings > Domains > robots.txt / llms.txt):
  ghl/<county>/robots.txt, ghl/<county>/llms.txt

Run after build_data.py (the monthly workflow does this).
"""
import json, os, datetime
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = 'https://goldcountrylocal.com'
COUNTIES = {
    'amador': {'domain': 'https://amadorlocal.com', 'name': 'Amador County', 'brand': 'Amador Local', 'seat': 'Jackson',
               'about': 'Amador County is in the Sierra Nevada foothills of California\'s Gold Country, about an hour southeast of Sacramento along Highway 49. Known for Shenandoah Valley wineries and old-vine Zinfandel, the Gold Rush main streets of Sutter Creek, Amador City and Jackson, Black Chasm Cavern, Indian Grinding Rock State Historic Park, and Highway 88 to Kirkwood.'},
    'calaveras': {'domain': 'https://calaveraslocal.com', 'name': 'Calaveras County', 'brand': 'Calaveras Local', 'seat': 'San Andreas',
                  'about': 'Calaveras County is in the central Sierra Nevada foothills of California\'s Gold Country, east of Stockton. Known for the giant sequoias of Calaveras Big Trees State Park, Mark Twain\'s Jumping Frog story and the Jumping Frog Jubilee in Angels Camp, the tasting rooms of Murphys, Moaning Cavern and California Cavern, and New Melones Lake.'},
    'tuolumne': {'domain': 'https://tuolumnelocal.com', 'name': 'Tuolumne County', 'brand': 'Tuolumne Local', 'seat': 'Sonora',
                 'about': 'Tuolumne County is in California\'s Gold Country, east of Modesto, reaching to Yosemite National Park. Known for Columbia State Historic Park, Railtown 1897 State Historic Park in Jamestown, the Highway 120 gateway to Yosemite, Pinecrest Lake, Dodge Ridge and the Stanislaus National Forest.'},
}
CATS = [('wine', 'Wineries & Tasting Rooms'), ('dining', 'Restaurants & Cafes'), ('lodging', 'Lodging & Camping'), ('shopping', 'Shopping & Antiques'),
        ('attractions', 'Attractions, Arts & Recreation'), ('drinks', 'Breweries, Bars & Nightlife'), ('food', 'Groceries & Specialty Food'),
        ('wellness', 'Health, Beauty & Wellness'), ('home', 'Home & Trade Services'), ('pro', 'Professional & Financial Services'),
        ('realestate', 'Real Estate'), ('auto', 'Auto & Transportation'), ('events', 'Events, Weddings & Catering'), ('pets', 'Pets & Animals'),
        ('community', 'Community & Nonprofits')]
CATNAME = dict(CATS)
PAGES = [('/', 'daily', '1.0'), ('/directory', 'weekly', '0.9'), ('/towns', 'monthly', '0.8'), ('/categories', 'monthly', '0.8'),
         ('/events', 'daily', '0.9'), ('/about', 'monthly', '0.5'), ('/newsletter', 'monthly', '0.4'), ('/advertise', 'monthly', '0.4')]


def u(domain, path, id_=None):
    return domain + path + ('?id=' + quote(id_, safe='') if id_ else '')


def urlset(rows):
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, pri in rows:
        out.append(f'  <url><loc>{escape(loc)}</loc><lastmod>{lastmod}</lastmod><changefreq>{freq}</changefreq><priority>{pri}</priority></url>')
    out.append('</urlset>')
    return '\n'.join(out) + '\n'


def write(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    today = datetime.date.today().isoformat()
    for c, cfg in COUNTIES.items():
        d = os.path.join(ROOT, 'data', c)
        biz = json.load(open(os.path.join(d, 'businesses.json')))
        meta = json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}
        events = json.load(open(os.path.join(d, 'events.json'))) if os.path.exists(os.path.join(d, 'events.json')) else []
        upd = meta.get('updated', today)
        dom = cfg['domain']
        towns = {}
        for r in biz:
            towns[r['town']] = towns.get(r['town'], 0) + 1
        cats = {}
        for r in biz:
            cats[r['cat']] = cats.get(r['cat'], 0) + 1
        rows = [(dom + p, today if f == 'daily' else upd, f, pr) for p, f, pr in PAGES]
        rows += [(u(dom, '/town', t), upd, 'weekly', '0.8') for t in sorted(towns, key=lambda t: -towns[t])]
        rows += [(u(dom, '/type', k), upd, 'weekly', '0.7') for k, _ in CATS if cats.get(k)]
        rows += [(u(dom, '/business', r['id']), upd, 'monthly', '0.6') for r in sorted(biz, key=lambda r: r['name'].lower())]
        write(f'sitemaps/{c}.xml', urlset(rows))

        robots = f"User-agent: *\nAllow: /\n\n# AI search and answer engines are welcome\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Google-Extended\nAllow: /\n\nSitemap: {MASTER}/sitemaps/{c}.xml\n"
        write(f'ghl/{c}/robots.txt', robots)

        town_list = [t for t in sorted(towns, key=lambda t: -towns[t]) if t != 'Countywide']
        short = (f"# {cfg['brand']}\n\n> The free, independent guide to local businesses and events in {cfg['name']}, California. "
                 f"{len(biz):,} listings across {len(town_list)} towns, refreshed monthly; events refreshed daily.\n\n{cfg['about']} The county seat is {cfg['seat']}.\n\n"
                 f"## Main pages\n- [Business directory]({dom}/directory): search every listing by name, town or category\n"
                 f"- [Events calendar]({dom}/events): upcoming events in {cfg['name']}\n- [Towns]({dom}/towns)\n- [Categories]({dom}/categories)\n"
                 f"- [About and add a listing]({dom}/about)\n\n## Towns\n" + ''.join(f"- [{t}]({u(dom, '/town', t)}): {towns[t]} listing{'s' if towns[t] != 1 else ''}\n" for t in town_list) +
                 "\n## Categories\n" + ''.join(f"- [{n}]({u(dom, '/type', k)}): {cats[k]} listings\n" for k, n in CATS if cats.get(k)) +
                 f"\n## Full listing data\n- [Every business in plain text]({MASTER}/llms/{c}.txt)\n- [Sitemap]({MASTER}/sitemaps/{c}.xml)\n\n"
                 f"## Network\n- [Gold Country Local]({MASTER}/): Amador, Calaveras and Tuolumne county guides\n")
        write(f'ghl/{c}/llms.txt', short)

        full = [short.replace('## Full listing data', '## More').rstrip(), '', f'## Upcoming events (as of {today})']
        for e in sorted(events, key=lambda e: e.get('date', '')):
            if (e.get('end') or e.get('date', '')) < today:
                continue
            full.append(f"- {e.get('date')}{' to ' + e['end'] if e.get('end') else ''}: {e.get('title')}, {e.get('town', '')}" + (f" ({e['time']})" if e.get('time') else ''))
        full += ['', '## Every listing, by town']
        for t in sorted(towns, key=lambda t: (t == 'Countywide', t)):
            full += ['', f'### {t}']
            for r in sorted((r for r in biz if r['town'] == t), key=lambda r: r['name'].lower()):
                bits = [CATNAME.get(r['cat'], '')]
                for k in ('address', 'phone', 'website', 'hours'):
                    if r.get(k):
                        bits.append(str(r[k]))
                full.append(f"- [{r['name']}]({u(dom, '/business', r['id'])}): " + ' | '.join(b for b in bits if b))
        write(f'llms/{c}.txt', '\n'.join(full) + '\n')
        print(c, len(rows), 'urls')

    write('sitemap.xml', urlset([(MASTER + '/', today, 'weekly', '1.0'), (MASTER + '/privacy/', today, 'yearly', '0.2')]))


if __name__ == '__main__':
    main()
