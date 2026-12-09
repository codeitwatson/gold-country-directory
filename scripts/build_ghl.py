"""Write paste-ready GHL custom code blocks for every page: ghl/<county>/<page>.html
Change PATHS if your GHL page slugs differ, then rerun."""
import json, os
REPO = 'codeitwatson/gold-country-directory'
# GHL Inbound Webhook URL per county (see README, Newsletter set-up). After changing, run: python scripts/build_ghl.py
HOOK = {'amador': 'https://services.leadconnectorhq.com/hooks/heJIxF1DJAJ6rbl9is7u/webhook-trigger/b360c062-f5d3-4cf2-b039-af04251ad14c',
        'calaveras': 'https://services.leadconnectorhq.com/hooks/yUKtEgUPBysWPpR43Hpi/webhook-trigger/2bf87668-65f8-4065-97d1-3e7091ff2c26',
        'tuolumne': 'https://services.leadconnectorhq.com/hooks/M5ngdr3CmfiYts8mDnQT/webhook-trigger/4fd82b7a-498e-45a6-871d-8213368f14d1'}
CDN = f'https://cdn.jsdelivr.net/gh/{REPO}@main'
RAW = f'https://raw.githubusercontent.com/{REPO}/main'
PAGES = ['home', 'directory', 'business', 'towns', 'town', 'categories', 'category', 'events', 'about', 'newsletter', 'advertise']
DOMAIN = {'amador': 'amadorlocal.com', 'calaveras': 'calaveraslocal.com', 'tuolumne': 'tuolumnelocal.com'}
def paths(c):  # each county is its own GHL site on its own domain: / , /directory , /business ...
    return {p: '/' if p == 'home' else f'/{p}' for p in PAGES}
for c in DOMAIN:
    os.makedirs(f'ghl/{c}', exist_ok=True)
    routes = json.dumps(paths(c), separators=(',', ':'))
    for p in PAGES:
        open(f'ghl/{c}/{p}.html', 'w').write(f'''<!-- Gold Country Directory: {c} / {p} page. Paste into one full-width Custom Code element. -->
<link rel="stylesheet" href="{CDN}/site/gcd.css">
<div id="gcd" data-county="{c}" data-page="{p}" data-data="{RAW}/data/{c}/" data-contact="mindy@coremapbuilds.com" data-signup="{HOOK.get(c, '')}" data-routes='{routes}'></div>
<script src="{CDN}/site/gcd.js" defer></script>
''')
print('ok', {c: bool(HOOK.get(c)) for c in DOMAIN})
