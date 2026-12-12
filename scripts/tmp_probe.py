import requests, re
S = requests.Session(); S.headers['User-Agent'] = 'GoldCountryDirectoryBot/1.0 (+https://goldcountrylocal.com)'
base = 'https://amadorcountychamber.growthzoneapp.com'
home = S.get(base + '/directory', timeout=60).text
print('forms:', re.findall(r'<form[^>]*>', home)[:5]); print('search inputs:', re.findall(r'<input[^>]*(?:search|term|q)[^>]*>', home, re.I)[:5])
print('links:', sorted(set(re.findall(r'href="(/directory/[A-Za-z]+[^"]{0,40})"', home)))[:40])
for path in ['/directory/Search?term=coremap', '/directory/FindSearch?term=coremap', '/directory/Find?term=coremap', '/directory/FindStartsWith?term=coremap',
             '/directory/SearchResults?term=coremap', '/directory/Search?q=coremap', '/directory/search?term=coremap&searchType=0', '/directory/FindStartsWith?term=%21']:
    try:
        r = S.get(base + path, timeout=60); t = r.text
        hits = re.findall(r'href="([^"]*Details/[^"]*coremap[^"]*)"', t, re.I)
        print(path, r.status_code, len(t), 'coremap' in t.lower(), hits[:3], 'count', len(re.findall(r'mn-main-heading', t)))
    except Exception as e: print(path, 'ERR', e)
# category pages
cats = sorted(set(re.findall(r'href="(/directory/(?:FindStartsWith\?|Results\?|[A-Za-z]+/)?[^"]*(?:category|Category|cat)[^"]*)"', home)))
print('cat links', len(cats), cats[:10])
