"""Static multi-page preview (used for the Claude artifact). Hash-based routing; data bundled next to the pages."""
import os, shutil, sys
PAGES = ['index:home', 'directory:directory', 'business:business', 'towns:towns', 'town:town', 'categories:categories', 'category:category', 'events:events', 'about:about']
TITLES = {'amador': 'Amador Local', 'calaveras': 'Calaveras Local'}
SEARCH = {'amador': 'A multi-page local business directory for Amador County, California, with search, filters by town and category, business detail pages with hours and contact details, a line-map of towns along Highway 49 and 88, and a monthly events calendar.',
          'calaveras': 'A multi-page local business directory for Calaveras County, California, with search, filters by town and category, business detail pages with hours and contact details, a line-map of towns along Highways 49, 4, 12 and 26, and a monthly events calendar.'}
def build(c):
    out = f'preview/{c}'
    os.makedirs(out, exist_ok=True)
    for f in ['gcd.css', 'gcd.js']: shutil.copy(f'site/{f}', f'{out}/{f}')
    for f in os.listdir(f'data/{c}'): shutil.copy(f'data/{c}/{f}', f'{out}/{f}')
    for pg in PAGES:
        fn, page = pg.split(':')
        html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLES[c]}</title>
<meta name="claude:search" content="{SEARCH[c]}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Schibsted+Grotesk:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="gcd.css"></head>
<body style="margin:0"><div id="gcd" data-county="{c}" data-page="{page}" data-data="./" data-params="hash"></div><script src="gcd.js"></script></body></html>
'''
        open(f'{out}/{fn}.html', 'w').write(html)
    print(c, sorted(os.listdir(out)))
for c in sys.argv[1:] or ['amador', 'calaveras']: build(c)
