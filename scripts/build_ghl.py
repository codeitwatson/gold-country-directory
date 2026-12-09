"""Write paste-ready GHL custom code blocks for every page: ghl/<county>/<page>.html
Change PATHS if your GHL page slugs differ, then rerun."""
import json, os
REPO = 'codeitwatson/gold-country-directory'
# Paste your GHL Inbound Webhook URL here (see README, Newsletter set-up), then run: python scripts/build_ghl.py
HOOK = ''
CDN = f'https://cdn.jsdelivr.net/gh/{REPO}@main'
RAW = f'https://raw.githubusercontent.com/{REPO}/main'
PAGES = ['home', 'directory', 'business', 'towns', 'town', 'categories', 'category', 'events', 'about', 'newsletter', 'advertise']
def paths(c):
    return {p: f'/{c}' if p == 'home' else f'/{c}-{p}' for p in PAGES}
for c in ['amador', 'calaveras']:
    os.makedirs(f'ghl/{c}', exist_ok=True)
    routes = json.dumps(paths(c), separators=(',', ':'))
    for p in PAGES:
        open(f'ghl/{c}/{p}.html', 'w').write(f'''<!-- Gold Country Directory: {c} / {p} page. Paste into one full-width Custom Code element. -->
<link rel="stylesheet" href="{CDN}/site/gcd.css">
<div id="gcd" data-county="{c}" data-page="{p}" data-data="{RAW}/data/{c}/" data-contact="mindy@coremapbuilds.com" data-signup="{HOOK}" data-routes='{routes}'></div>
<script src="{CDN}/site/gcd.js" defer></script>
''')
print('ok', 'webhook set' if HOOK else 'no webhook yet: sign-ups will open an email to the contact address')
