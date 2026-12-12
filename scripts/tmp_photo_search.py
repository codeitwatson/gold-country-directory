"""Temporary: search Wikimedia Commons for category photos per county."""
import requests, re, json, sys
S = requests.Session(); S.headers['User-Agent'] = 'GoldCountryDirectoryBot/1.0 (+https://goldcountrylocal.com)'
Q = {
 'amador': {'home': ['Knight Foundry Sutter Creek', 'Kennedy Mine headframe', 'Amador County barn'], 'pro': ['Amador County Courthouse Jackson', 'Jackson California Main Street bank'],
   'wellness': ['Sutter Creek garden', 'Amador County lake'], 'pets': ['Amador County horses', 'Amador County cattle', 'Ione California cattle'], 'auto': ['Highway 49 Amador County', 'Amador City California gas station', 'Plymouth California garage'],
   'realestate': ['Sutter Creek house', 'Ione California house', 'Jackson California Victorian'], 'community': ['St. Sava Serbian Orthodox Church Jackson', 'Sutter Creek church', 'Volcano California'],
   'food': ['Amador County farm', 'Amador County orchard', 'Amador County Fair'], 'drinks': ['Volcano St. George Hotel', 'Drytown California', 'Amador County saloon'], 'events': ['Amador County Fair Plymouth', 'Amador County fairgrounds'],
   'dining': ['Sutter Creek restaurant', 'Jackson California restaurant'], 'shopping': ['Amador City antiques', 'Sutter Creek shops']},
 'calaveras': {'home': ['Murphys California hardware', 'Calaveras County barn', 'Altaville California'], 'pro': ['Calaveras County courthouse San Andreas', 'San Andreas California Main Street'],
   'wellness': ['Calaveras Big Trees trail', 'Mark Twain Medical Center'], 'pets': ['Calaveras County horses', 'Calaveras County cattle'], 'auto': ['Angels Camp gas station', 'Highway 4 Calaveras County', 'Highway 49 Calaveras'],
   'realestate': ['Murphys California house', 'Angels Camp house', 'Mokelumne Hill house'], 'community': ['Murphys church', 'Angels Camp church', 'Mokelumne Hill church'],
   'food': ['Calaveras County farm', 'Calaveras County orchard'], 'drinks': ['Murphys Hotel bar', 'Angels Camp saloon', 'Mokelumne Hill Hotel Leger'], 'events': ['Calaveras County Fair', 'Jumping Frog Jubilee'],
   'dining': ['Murphys California Main Street', 'Angels Camp Main Street'], 'shopping': ['Murphys California shops', 'Angels Camp Main Street shops'], 'lodging': ['Murphys Historic Hotel']},
 'tuolumne': {'home': ['Jamestown blacksmith', 'Tuolumne County barn'], 'pro': ['Tuolumne County courthouse Sonora', 'Sonora California Washington Street'],
   'wellness': ['Twain Harte lake', 'Pinecrest Lake'], 'pets': ['Tuolumne County horses', 'Yosemite mules', 'Tuolumne County cattle'], 'auto': ['Highway 108 Tuolumne', 'Highway 120 Groveland', 'Sonora California gas station'],
   'realestate': ['Sonora California house', 'Columbia California house', 'Twain Harte cabin'], 'community': ['St. James Episcopal Church Sonora', 'Sonora California church', 'Columbia California church'],
   'food': ['Tuolumne County farm', 'Tuolumne County orchard', 'Columbia candy kitchen'], 'drinks': ['Groveland Iron Door Saloon', 'Columbia California saloon', 'Jamestown California saloon'],
   'events': ['Mother Lode Fair Sonora', 'Columbia California Christmas'], 'wine': ['Tuolumne County vineyard', 'Columbia California winery'], 'dining': ['Sonora California restaurant', 'Jamestown California Main Street']},
}
out = {}
for c, cats in Q.items():
    for cat, qs in cats.items():
        for q in qs:
            r = S.get('https://commons.wikimedia.org/w/api.php', params={'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': q + ' filetype:bitmap', 'gsrlimit': 12,
                      'prop': 'imageinfo', 'iiprop': 'size|extmetadata', 'iiextmetadatafilter': 'Artist|LicenseShortName|ImageDescription'}, timeout=60).json()
            for p in sorted((r.get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 99)):
                ii = (p.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata', {})
                lic = (m.get('LicenseShortName') or {}).get('value', '')
                if ii.get('width', 0) < 1400 or not re.search(r'CC|Public domain|PD', lic, re.I) or re.search(r'NC|ND', lic): continue
                art = re.sub(r'<[^>]+>', '', (m.get('Artist') or {}).get('value', '')).strip()[:60]
                desc = re.sub(r'<[^>]+>', '', (m.get('ImageDescription') or {}).get('value', '')).strip()[:110]
                print(f'{c}|{cat}|{q}|{p["title"]}|{ii["width"]}x{ii["height"]}|{lic}|{art}|{desc}')
