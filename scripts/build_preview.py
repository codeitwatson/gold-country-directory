"""Static multi-page preview (used for the Claude artifact). Hash-based routing; data bundled next to the pages."""
import os, shutil, sys, re, json
PAGES = ['index:home', 'directory:directory', 'business:business', 'towns:towns', 'town:town', 'categories:categories', 'category:category', 'events:events', 'about:about', 'newsletter:newsletter', 'advertise:advertise']
TITLES = {'amador': 'Amador Local', 'calaveras': 'Calaveras Local', 'tuolumne': 'Tuolumne Local'}
NET = json.load(open('preview/net.json')) if os.path.exists('preview/net.json') else {}
SEARCH = {'amador': 'A multi-page local business directory for Amador County, California, with search, filters by town and category, business detail pages with hours and contact details, a line-map of towns along Highway 49 and 88, and a monthly events calendar.',
          'calaveras': 'A multi-page local business directory for Calaveras County, California, with search, filters by town and category, business detail pages with hours and contact details, a line-map of towns along Highways 49, 4, 12 and 26, and a monthly events calendar.',
          'tuolumne': 'A multi-page local business directory for Tuolumne County, California, with search, filters by town and category, business detail pages with hours and contact details, a line-map of towns along Highways 49, 108 and 120, and a monthly events calendar.'}
def build(c):
    out = f'preview/{c}'
    os.makedirs(out, exist_ok=True)
    for f in ['gcd.css', 'gcd.js']: shutil.copy(f'site/{f}', f'{out}/{f}')
    shutil.copytree('site/fonts', f'{out}/fonts', dirs_exist_ok=True)
    js = open('site/gcd.js').read(); blk = js[js.index('const PH = {'):js.index('}[CFG.county];', js.index('const PH = {'))]
    blk = blk[blk.index(c + ': {'):]; blk = blk[:blk.index(']', blk.index('pool:'))] + " 'shenandoah' 'big-trees' 'hetch-hetchy'"
    ids = set(re.findall(r"'([a-z0-9-]+)'", blk))
    os.makedirs(f'{out}/photos', exist_ok=True)
    for f in os.listdir(f'{out}/photos'): os.remove(f'{out}/photos/{f}')
    for i in ids:
        for w in (900, 2000):
            if os.path.exists(f'photos/{i}-{w}.webp'): shutil.copy(f'photos/{i}-{w}.webp', f'{out}/photos/{i}-{w}.webp')
    if os.path.exists('photos/credits.json'):
        cr = json.load(open('photos/credits.json')); json.dump({k: v for k, v in cr.items() if k in ids}, open(f'{out}/photos/credits.json', 'w'), ensure_ascii=False)
    for f in os.listdir(f'data/{c}'): shutil.copy(f'data/{c}/{f}', f'{out}/{f}')
    netattr = (" data-net='" + json.dumps(NET, separators=(',', ':')) + "'") if NET else ''
    for pg in PAGES:
        fn, page = pg.split(':')
        html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLES[c]}</title>
<meta name="claude:search" content="{SEARCH[c]}">
<link rel="stylesheet" href="gcd.css"></head>
<body style="margin:0"><div id="gcd" data-county="{c}" data-page="{page}" data-data="./" data-photos="photos/" data-params="hash"{{NETATTR}}></div><script src="gcd.js"></script></body></html>
'''.replace('{NETATTR}', netattr)
        open(f'{out}/{fn}.html', 'w').write(html)
    print(c, sorted(os.listdir(out)))
for c in sys.argv[1:] or ['amador', 'calaveras', 'tuolumne']: build(c)
