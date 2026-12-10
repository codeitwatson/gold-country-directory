"""Business sources that do not depend on membership:
  abc     California ABC liquor licenses (wineries, restaurants, bars, markets)
  cslb    California CSLB licensed contractors (trades)
  osm     OpenStreetMap shops, restaurants, services, lodging (ODbL, credit shown on the site)
  google  Google Places (only runs when GOOGLE_PLACES_KEY is set; stays inside the free monthly caps)
Each writes raw/<source>_<county>.json rows: {name, addr, town, phone, web, desc, cats, hours, gmaps}
Run: PYTHONPATH=scripts python scripts/opendata.py abc|cslb|osm|google|all
"""
import csv, io, json, os, re, sys, time, zipfile
import requests
from process import COUNTY_TOWNS

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'}
COUNTIES = ['amador', 'calaveras', 'tuolumne']
ZIP2C = {z: c for c, (_, zips, _) in COUNTY_TOWNS.items() for z in zips}
csv.field_size_limit(10**8)

SMALL = {'and', 'of', 'the', 'at', 'in', 'on', 'for', 'a', 'an', 'to', 'by', 'de', 'la'}
UPPER = {'LLC', 'INC', 'LP', 'LLP', 'DBA', 'RV', 'BBQ', 'II', 'III', 'IV', 'USA', 'CA', 'HVAC', 'DDS', 'MD', 'CPA', 'B&B', 'AMPM', 'VFW', 'KOA'}

def title(s):
    s = re.sub(r'\s+', ' ', (s or '').strip())
    if not s or (s != s.upper() and s != s.lower()):
        return s
    out = []
    for i, w in enumerate(s.split(' ')):
        if w.upper() in UPPER: out.append(w.upper()); continue
        lw = w.lower()
        if i and lw in SMALL: out.append(lw); continue
        t = '-'.join(p[:1].upper() + p[1:] for p in lw.split('-'))
        t = re.sub(r"'S\b", "'s", t)
        t = re.sub(r'^Mc([a-z])', lambda m: 'Mc' + m.group(1).upper(), t)
        out.append(t)
    return ' '.join(out)

FIRST_NAMES = set(['aaron', 'abel', 'adam', 'adrian', 'al', 'alan', 'albert', 'alberto', 'alex', 'alexander', 'alfred', 'allen', 'alvin', 'andrew', 'andy', 'angel', 'angela', 'ann', 'anna', 'anne', 'anthony', 'antonio', 'armando', 'art', 'arthur', 'austin', 'barbara', 'barry', 'ben', 'benjamin', 'bernard', 'bill', 'billy', 'blake', 'bob', 'bobby', 'brad', 'bradley', 'brady', 'brandon', 'brenda', 'brent', 'brett', 'brian', 'bruce', 'bryan', 'butch', 'byron', 'calvin', 'cameron', 'carl', 'carlos', 'carol', 'caroline', 'carrie', 'casey', 'cathy', 'chad', 'charles', 'charlie', 'chase', 'chris', 'christian', 'christina', 'christine', 'christopher', 'chuck', 'cindy', 'clark', 'clay', 'clayton', 'clifford', 'clint', 'clinton', 'cody', 'colby', 'cole', 'colin', 'connie', 'craig', 'curtis', 'cynthia', 'dale', 'dan', 'dana', 'dane', 'daniel', 'danny', 'darin', 'darrell', 'darren', 'dave', 'david', 'dawn', 'dean', 'debbie', 'deborah', 'dennis', 'derek', 'derrick', 'diana', 'diane', 'don', 'donald', 'donna', 'doug', 'douglas', 'drew', 'duane', 'dustin', 'dwayne', 'dwight', 'dylan', 'earl', 'ed', 'eddie', 'edward', 'elizabeth', 'emily', 'enrique', 'eric', 'erik', 'ernest', 'ethan', 'eugene', 'evan', 'fernando', 'francisco', 'frank', 'fred', 'frederick', 'gabriel', 'gary', 'gene', 'george', 'gerald', 'gil', 'gina', 'glen', 'glenn', 'gordon', 'grady', 'grant', 'greg', 'gregory', 'gustavo', 'hank', 'harold', 'harry', 'heather', 'hector', 'henry', 'holly', 'howard', 'ian', 'isaac', 'jack', 'jacob', 'jaime', 'jake', 'james', 'jamie', 'jan', 'jane', 'janet', 'jared', 'jason', 'javier', 'jay', 'jeanette', 'jed', 'jeff', 'jeffery', 'jeffrey', 'jennifer', 'jeremy', 'jerry', 'jesse', 'jessica', 'jesus', 'jill', 'jim', 'jimmy', 'jodi', 'joe', 'joel', 'john', 'johnny', 'jon', 'jonathan', 'jordan', 'jorge', 'jose', 'joseph', 'josh', 'joshua', 'joy', 'juan', 'judy', 'julie', 'justin', 'karen', 'kathleen', 'kathy', 'keith', 'kelly', 'ken', 'kenneth', 'kenny', 'kevin', 'kim', 'kirk', 'kris', 'kristin', 'kurt', 'kurtis', 'kyle', 'lance', 'larry', 'laura', 'lawrence', 'lee', 'leonard', 'leslie', 'levi', 'lewis', 'linda', 'lisa', 'lloyd', 'logan', 'lonnie', 'lori', 'louis', 'lucas', 'luis', 'luke', 'lyle', 'lynn', 'manuel', 'marc', 'marcus', 'maria', 'marie', 'mario', 'mark', 'marshall', 'martin', 'marty', 'mary', 'mason', 'matt', 'matthew', 'mel', 'merle', 'michael', 'michelle', 'miguel', 'mike', 'miles', 'misty', 'mitchell', 'nancy', 'nate', 'nathan', 'neil', 'nicholas', 'nick', 'nicole', 'noah', 'norman', 'oscar', 'pamela', 'pat', 'patricia', 'patrick', 'paul', 'pedro', 'peter', 'phil', 'phillip', 'rachel', 'rafael', 'ralph', 'ramon', 'randall', 'randy', 'raul', 'ray', 'raymond', 'rebecca', 'reid', 'rex', 'ricardo', 'rich', 'richard', 'rick', 'ricky', 'rob', 'robert', 'roberto', 'robin', 'rod', 'rodney', 'roger', 'ron', 'ronald', 'ross', 'roy', 'ruben', 'rudy', 'russell', 'rusty', 'ruth', 'ryan', 'sally', 'sam', 'samuel', 'sandra', 'sara', 'sarah', 'scott', 'sean', 'sergio', 'seth', 'shane', 'shannon', 'shaun', 'shawn', 'sheila', 'sherry', 'stanley', 'stephen', 'steve', 'steven', 'susan', 'tammy', 'tanner', 'tara', 'tate', 'ted', 'teresa', 'terry', 'thomas', 'tim', 'timothy', 'tina', 'todd', 'tom', 'tommy', 'tony', 'tracy', 'travis', 'trevor', 'trish', 'troy', 'ty', 'tyler', 'val', 'vernon', 'vicki', 'victor', 'vincent', 'wade', 'walter', 'warren', 'wayne', 'wendy', 'wesley', 'william', 'willie', 'wyatt', 'zachary'])

def owner_first(n):
    t = n.split()
    if len(t) >= 2 and t[1].lower() in FIRST_NAMES and t[0].lower() not in FIRST_NAMES:
        rest = t[2:]
        if rest and len(rest[0].rstrip('.')) == 1: rest = rest[1:]
        return ' '.join([t[1], t[0]] + rest)
    return n

def tidy_name(n):
    n = title(n)
    n = re.sub(r',?\s+(LLC|L\.L\.C\.|Inc\.?|Incorporated|Corp\.?|Corporation|LP|LLP|Ltd\.?)$', '', n, flags=re.I)
    m = re.match(r'^(.*?),?\s+the$', n, re.I)
    if m: n = 'The ' + m.group(1)
    return n.strip(' ,.')

def phone(p):
    d = re.sub(r'\D', '', p or '')
    if len(d) == 11 and d[0] == '1': d = d[1:]
    return f'({d[:3]}) {d[3:6]}-{d[6:]}' if len(d) == 10 else ''

def town_of(city, county):
    towns, _, alias = COUNTY_TOWNS[county]
    c = (city or '').strip().lower()
    for t in towns:
        if t.lower() == c:
            return alias.get(t, t)
    return title(city)

def save(name, county, rows, minimum):
    f = f'raw/{name}_{county}.json'
    if len(rows) >= minimum:
        json.dump(rows, open(f, 'w'), ensure_ascii=False, indent=0)
        print('wrote', f, len(rows))
    else:
        print('kept previous', f, len(rows))

# ------------------------------------------------------------------ ABC liquor licenses
ABC_CAT = {'01': 'wine', '02': 'wine', '23': 'drinks', '74': 'drinks', '75': 'drinks', '40': 'drinks', '42': 'drinks',
           '48': 'drinks', '61': 'drinks', '41': 'dining', '47': 'dining', '20': 'food', '21': 'food', '58': 'events',
           '70': 'lodging', '66': 'lodging', '51': 'community', '52': 'community', '57': 'attractions', '59': 'dining'}
ABC_DESC = {'01': 'Licensed winery', '02': 'Licensed winery', '23': 'Craft brewery', '74': 'Craft distillery', '75': 'Brewpub',
            '40': 'Bar serving beer', '42': 'Beer and wine bar', '48': 'Full bar', '61': 'Bar serving beer', '41': 'Restaurant serving beer and wine',
            '47': 'Restaurant with a full bar', '20': 'Market selling beer and wine', '21': 'Market and liquor store', '58': 'Licensed caterer',
            '70': 'Lodging with bar service', '66': 'Lodging', '57': 'Club with bar service', '59': 'Restaurant serving beer and wine', '51': 'Club', '52': 'Veterans club'}
STORE_NO = re.compile(r'(#\s?\d+|\bstore\s?\d+|\b\d{3,}$)', re.I)

def abc():
    r = requests.get('https://www.abc.ca.gov/wp-content/uploads/DailyExport-CSV.zip', headers=UA, timeout=300)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    name = [n for n in z.namelist() if n.lower().endswith(('.csv', '.txt'))][0]
    text = z.read(name).decode('latin-1')
    rd = csv.reader(io.StringIO(text.lstrip('\ufeff\u00ef\u00bb\u00bf')))
    head = next(rd)
    while len(head) < 5: head = next(rd)
    head = [h.strip().lower() for h in head]
    print('ABC columns:', head)
    col = lambda *keys: next((i for i, h in enumerate(head) if all(k in h for k in keys)), None)
    i_type, i_stat, i_prim, i_dba = col('license', 'type'), col('status'), col('primary'), col('dba')
    i_a1, i_city, i_zip, i_cty = col('prem', 'addr', '1') or col('prem', 'street', '1'), col('prem', 'city'), col('prem', 'zip'), col('prem', 'county')
    i_master = col('master')
    out = {c: {} for c in COUNTIES}
    seen_status = {}
    for row in rd:
        if len(row) < len(head): continue
        cty = (row[i_cty] if i_cty is not None else '').strip().lower()
        z5 = (row[i_zip] or '')[:5]
        county = cty if cty in COUNTIES else ZIP2C.get(z5) if not cty else None
        if county not in COUNTIES: continue
        st = row[i_stat].strip().upper()
        seen_status[st] = seen_status.get(st, 0) + 1
        if not st.startswith('ACT'): continue
        lt = row[i_type].strip().zfill(2)
        if lt not in ABC_CAT: continue
        nm = tidy_name(row[i_dba].strip() or row[i_prim].strip())
        if not nm or STORE_NO.search(nm): continue
        key = (re.sub(r'[^a-z0-9]', '', nm.lower()), row[i_a1].strip().lower())
        town = town_of(row[i_city], county)
        prev = out[county].get(key)
        # keep the most specific category: winery or restaurant beats market
        rank = list(ABC_CAT).index(lt)
        if prev and prev['_rank'] <= rank: continue
        out[county][key] = {'name': nm, 'addr': f"{title(row[i_a1])}, {town}, CA {z5}", 'town': town, 'phone': '', 'web': '',
                            'desc': '', 'cats': ['gcd:' + ABC_CAT[lt]], '_rank': rank}
    print('ABC status values in our counties:', seen_status)
    for c in COUNTIES:
        rows = [{k: v for k, v in x.items() if k != '_rank'} for x in out[c].values()]
        save('abc', c, rows, 40)

# ------------------------------------------------------------------ CSLB contractors
CSLB_CLASS = {'A': 'general engineering', 'B': 'general building', 'B-2': 'residential remodeling', 'C-2': 'insulation', 'C-4': 'boilers and steam fitting',
              'C-5': 'framing and carpentry', 'C-6': 'cabinets and millwork', 'C-7': 'low voltage systems', 'C-8': 'concrete', 'C-9': 'drywall',
              'C-10': 'electrical', 'C-11': 'elevators', 'C-12': 'earthwork and paving', 'C-13': 'fencing', 'C-15': 'flooring', 'C-16': 'fire protection',
              'C-17': 'glazing', 'C-20': 'heating and air conditioning', 'C-21': 'demolition', 'C-22': 'asbestos abatement', 'C-23': 'ornamental metal',
              'C-27': 'landscaping', 'C-28': 'lock and security equipment', 'C-29': 'masonry', 'C-31': 'traffic control', 'C-32': 'parking and highway improvement',
              'C-33': 'painting', 'C-34': 'pipeline', 'C-35': 'lathing and plastering', 'C-36': 'plumbing', 'C-38': 'refrigeration', 'C-39': 'roofing',
              'C-42': 'sanitation systems', 'C-43': 'sheet metal', 'C-45': 'signs', 'C-46': 'solar', 'C-47': 'manufactured housing', 'C-49': 'tree service',
              'C-50': 'reinforcing steel', 'C-51': 'structural steel', 'C-53': 'swimming pools', 'C-54': 'tile', 'C-55': 'water conditioning',
              'C-57': 'well drilling', 'C-60': 'welding', 'C-61': 'specialty', 'D-12': 'synthetic products', 'D-49': 'tree service', 'D-64': 'non-specialized'}

def cslb_csv():
    s = requests.Session(); s.headers.update(UA)
    url = 'https://www.cslb.ca.gov/OnlineServices/DataPortal/ContractorList'
    def form(html):
        return {m.group(1): m.group(2) for m in re.finditer(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', html)}
    h = s.get(url, timeout=120).text
    f = form(h); f.update({'__EVENTTARGET': 'ctl00$MainContent$ddlStatus', '__EVENTARGUMENT': '', 'ctl00$MainContent$ddlStatus': 'M'})
    h = s.post(url, data=f, timeout=120).text
    f = form(h); f.update({'__EVENTTARGET': 'ctl00$MainContent$lbMasterCSV', '__EVENTARGUMENT': '', 'ctl00$MainContent$ddlStatus': 'M'})
    data = b''
    for attempt in range(7):
        try:
            with s.post(url, data=f, timeout=900, stream=True, headers={'Accept-Encoding': 'identity'}) as r:
                r.raise_for_status()
                buf = io.BytesIO()
                for chunk in r.iter_content(1 << 20): buf.write(chunk)
                data = buf.getvalue()
            break
        except Exception as e:
            print('CSLB download attempt', attempt + 1, 'failed', repr(e)); time.sleep(45 * (attempt + 1))
            h = s.get(url, timeout=120).text
            f = form(h); f.update({'__EVENTTARGET': 'ctl00$MainContent$ddlStatus', '__EVENTARGUMENT': '', 'ctl00$MainContent$ddlStatus': 'M'})
            h = s.post(url, data=f, timeout=120).text
            f = form(h); f.update({'__EVENTTARGET': 'ctl00$MainContent$lbMasterCSV', '__EVENTARGUMENT': '', 'ctl00$MainContent$ddlStatus': 'M'})
    if not data: raise RuntimeError('CSLB download failed')
    print('CSLB download', len(data), r.headers.get('content-type'))
    if data[:2] == b'PK':
        z = zipfile.ZipFile(io.BytesIO(data)); data = z.read(z.namelist()[0])
    return data.decode('latin-1')

def cslb():
    text = cslb_csv()
    rd = csv.reader(io.StringIO(text.lstrip('\ufeff')))
    head = next(rd)
    while len(head) < 5: head = next(rd)
    head = [h.strip().lower() for h in head]
    print('CSLB columns:', head)
    col = lambda *keys: next((i for i, h in enumerate(head) if all(k in h for k in keys)), None)
    i_name, i_city, i_zip, i_cty = col('businessname') if col('businessname') is not None else col('business', 'name'), col('city'), col('zip'), col('county')
    i_ph, i_stat, i_cls, i_no = col('phone'), col('primarystatus') if col('primarystatus') is not None else col('status'), col('classif'), col('licenseno') if col('licenseno') is not None else col('license')
    out = {c: [] for c in COUNTIES}
    statuses = {}
    i_n2, i_full, i_bt = col('bus-name-2'), col('fullbusinessname'), col('businesstype')
    shown = 0
    for row in rd:
        if len(row) < len(head): continue
        cty = (row[i_cty] if i_cty is not None else '').strip().lower()
        county = cty if cty in COUNTIES else ZIP2C.get((row[i_zip] or '')[:5])
        if county not in COUNTIES: continue
        st = row[i_stat].strip().upper(); statuses[st] = statuses.get(st, 0) + 1
        if st not in ('CLEAR', 'ACTIVE'): continue
        full = row[i_full].strip() if i_full is not None else ''
        nm = tidy_name(full or row[i_name])
        if not nm: continue
        if not full and i_bt is not None and 'sole' in row[i_bt].lower(): nm = owner_first(nm)
        codes = [c.strip().upper() for c in re.split(r'[|,;]', row[i_cls] or '') if c.strip()]
        kinds = [CSLB_CLASS.get(c) or CSLB_CLASS.get(re.sub(r'^(C)(\d)', r'\1-\2', c)) for c in codes]
        kinds = [k for k in kinds if k][:4]
        town = town_of(row[i_city], county)
        desc = f"State-licensed contractor in {town}" + (f" ({', '.join(kinds)})" if kinds else '') + f". CSLB license #{row[i_no].strip()}."
        # no street address: many licenses are registered at the owner's home
        out[county].append({'name': nm, 'addr': f'{town}, CA', 'town': town, 'phone': phone(row[i_ph]) if i_ph is not None else '', 'web': '',
                            'desc': desc, 'cats': ['gcd:home']})
    print('CSLB status values in our counties:', statuses)
    for c in COUNTIES:
        save('cslb', c, out[c], 40)

# ------------------------------------------------------------------ OpenStreetMap
OSM_SKIP = re.compile(r'^(parking|toilets|bench|waste_basket|drinking_water|post_box|place_of_worship|school|grave_yard|fire_station|police|townhall|'
                      r'courthouse|post_office|recycling|shelter|fountain|bicycle_parking|telephone|charging_station|atm|vending_machine|picnic_table|'
                      r'parking_entrance|motorcycle_parking|hunting_stand|loading_dock|public_bookcase|clock|bbq|shower|water_point|dog_park|'
                      r'library|prison|social_facility|kindergarten|college|university|community_centre|ranger_station|grit_bin|letter_box|'
                      r'sanitary_dump_station|compressed_air|watering_place|parcel_locker|give_box|field|yes|vacant|no)$')
def osm_cat(t):
    a, s, tr, l, cr, o, hc = (t.get(k, '') for k in ('amenity', 'shop', 'tourism', 'leisure', 'craft', 'office', 'healthcare'))
    if cr in ('winery',) or s in ('wine',) and 'tasting' in t.get('name', '').lower(): return 'wine'
    if cr in ('brewery', 'distillery') or a in ('bar', 'pub', 'biergarten', 'nightclub', 'casino'): return 'drinks'
    if a in ('restaurant', 'cafe', 'fast_food', 'ice_cream', 'food_court'): return 'dining'
    if tr in ('hotel', 'motel', 'guest_house', 'hostel', 'camp_site', 'caravan_site', 'chalet', 'apartment', 'alpine_hut', 'wilderness_hut'): return 'lodging'
    if tr in ('museum', 'gallery', 'zoo', 'theme_park') or l in ('golf_course', 'sports_centre', 'marina', 'water_park', 'horse_riding', 'miniature_golf', 'bowling_alley', 'amusement_arcade') or a in ('theatre', 'cinema', 'arts_centre'): return 'attractions'
    if l in ('fitness_centre',) or hc or a in ('dentist', 'doctors', 'clinic', 'pharmacy', 'hospital') or s in ('hairdresser', 'beauty', 'massage', 'tattoo', 'cosmetics', 'optician', 'chemist', 'nutrition_supplements'): return 'wellness'
    if a == 'veterinary' or s in ('pet', 'pet_grooming'): return 'pets'
    if s in ('supermarket', 'convenience', 'butcher', 'bakery', 'deli', 'greengrocer', 'farm', 'alcohol', 'beverages', 'cheese', 'confectionery', 'seafood', 'health_food', 'wine', 'coffee', 'tea'): return 'food'
    if s in ('car_repair', 'tyres', 'car', 'car_parts', 'motorcycle', 'fuel', 'boat') or a in ('fuel', 'car_wash', 'car_rental', 'vehicle_inspection'): return 'auto'
    if s in ('hardware', 'doityourself', 'trade', 'garden_centre', 'building_materials', 'paint', 'furniture', 'appliance', 'flooring', 'kitchen', 'bathroom_furnishing', 'electrical', 'locksmith') or cr: return 'home'
    if o in ('estate_agent',) or s == 'estate_agent': return 'realestate'
    if o or a in ('bank', 'bureau_de_change') or s in ('copyshop', 'computer', 'mobile_phone', 'travel_agency', 'dry_cleaning', 'laundry', 'storage_rental') or a in ('storage_rental',): return 'pro'
    if s: return 'shopping'
    return ''

DAYS = {'Mo': 'Mon', 'Tu': 'Tue', 'We': 'Wed', 'Th': 'Thu', 'Fr': 'Fri', 'Sa': 'Sat', 'Su': 'Sun', 'PH': 'holidays'}
def osm_hours(h):
    if not h or len(h) > 120: return ''
    if h.strip() == '24/7': return 'Open 24 hours'
    def tm(m):
        hh, mm = int(m.group(1)), m.group(2)
        ap = 'am' if hh < 12 or hh == 24 else 'pm'; hh = hh % 12 or 12
        return f'{hh}{"" if mm == "00" else ":" + mm}{ap}'
    h = re.sub(r'\b(\d{1,2}):(\d{2})\b', tm, h)
    h = re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b', lambda m: DAYS[m.group(1)], h)
    return h.replace(' off', ' closed').replace(',', ', ').replace(';', ';')

GENERIC = re.compile(r'^(the )?(bakery|cafe|café|restaurant|bar|pool bar|snack bar|snack shack|deli|market|store|gift shop|shop|pub|grill|coffee|coffee shop|'
                     r'gas|gas station|fuel|laundry|laundromat|salon|hair salon|motel|hotel|lodge|cabins?|campground|camp|winery|tasting room|pharmacy|dentist|'
                     r'bank|atm|clinic|ice cream|pizza|food|kiosk|visitor center|general store|post office|office|warehouse|garage|parking)$', re.I)
import math
def nearest_town(lat, lon, places):
    best, bd = '', 9e9
    for t, (a, b) in places.items():
        d = math.hypot((lat - a) * 111, (lon - b) * 88)
        if d < bd: best, bd = t, d
    return best if bd <= 9 else ''

def osm():
    q = """[out:json][timeout:300];
area["boundary"="administrative"]["admin_level"="6"]["name"="%s County"]->.c;
(nwr(area.c)["name"]["shop"]; nwr(area.c)["name"]["amenity"]; nwr(area.c)["name"]["craft"]; nwr(area.c)["name"]["office"];
 nwr(area.c)["name"]["tourism"]; nwr(area.c)["name"]["healthcare"]; nwr(area.c)["name"]["leisure"~"fitness_centre|golf_course|sports_centre|marina|horse_riding|miniature_golf|bowling_alley|water_park"];);
out center tags;
node(area.c)["place"~"^(city|town|village|hamlet|suburb|locality)$"]["name"];
out;"""
    for c in COUNTIES:
        rows = []
        els = None
        for ep in ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter']:
            if els is not None: break
            time.sleep(10)
            try:
                r = requests.post(ep, data={'data': q % c.title()}, headers={'User-Agent': 'GoldCountryLocal/1.0 (+https://github.com/codeitwatson/gold-country-directory)', 'Accept': '*/*'}, timeout=400)
                r.raise_for_status(); els = r.json()['elements']; break
            except Exception as e:
                print('overpass failed', ep, repr(e)); els = None
        if els is None: continue
        towns, _, alias = COUNTY_TOWNS[c]
        places = {}
        for e in els:
            t = e.get('tags', {})
            if t.get('place') in ('city', 'town', 'village', 'hamlet', 'suburb', 'locality') and e.get('lat'):
                nm = alias.get(t.get('name', ''), t.get('name', ''))
                if any(nm.lower() == x.lower() for x in towns): places[nm] = (e['lat'], e['lon'])
        print('osm', c, 'town points', len(places))
        for e in els:
            if e.get('tags', {}).get('place'): continue
            t = e.get('tags', {})
            if t.get('amenity') and OSM_SKIP.search(t['amenity']) and not (t.get('shop') or t.get('craft') or t.get('office')): continue
            if t.get('disused:shop') or t.get('abandoned') or t.get('opening_hours') == 'closed': continue
            if t.get('office') in ('government', 'educational_institution', 'religion', 'political_party', 'diplomatic') or t.get('government'): continue
            cat = osm_cat(t)
            if not cat: continue
            nm = t['name'].strip()
            if GENERIC.search(nm) or len(nm) < 3: continue
            city = t.get('addr:city', '')
            z5 = (t.get('addr:postcode') or '')[:5]
            street = ' '.join(x for x in (t.get('addr:housenumber', ''), t.get('addr:street', '')) if x)
            town = town_of(city, c) if city else ''
            la, lo = e.get('lat') or e.get('center', {}).get('lat'), e.get('lon') or e.get('center', {}).get('lon')
            if not town and la: town = nearest_town(la, lo, places)
            addr = ', '.join(x for x in (street, town, ('CA ' + z5).strip() if z5 else '') if x)
            rows.append({'name': nm, 'addr': addr, 'town': town, 'phone': phone(t.get('phone') or t.get('contact:phone', '')),
                         'web': t.get('website') or t.get('contact:website', ''), 'hours': osm_hours(t.get('opening_hours', '')),
                         'desc': '', 'cats': ['gcd:' + cat], 'lat': e.get('lat') or e.get('center', {}).get('lat'), 'lon': e.get('lon') or e.get('center', {}).get('lon')})
        save('osm', c, rows, 40)
        time.sleep(5)

# ------------------------------------------------------------------ Google Places (optional, needs a key)
G_TERMS = ['restaurant', 'cafe', 'bakery', 'bar', 'brewery', 'winery', 'tasting room', 'hotel', 'bed and breakfast', 'vacation rental', 'campground', 'rv park',
           'grocery store', 'market', 'gift shop', 'boutique', 'antique store', 'thrift store', 'hardware store', 'feed store', 'nursery garden center',
           'hair salon', 'barber', 'nail salon', 'spa', 'massage', 'yoga', 'gym', 'dentist', 'doctor', 'chiropractor', 'physical therapy', 'optometrist',
           'veterinarian', 'pet grooming', 'dog boarding', 'auto repair', 'tire shop', 'towing', 'car wash', 'plumber', 'electrician', 'general contractor',
           'roofing', 'hvac', 'landscaping', 'tree service', 'house cleaning service', 'cleaning service', 'property management', 'vacation home management',
           'handyman', 'pest control', 'septic service', 'well drilling', 'solar', 'painter', 'flooring', 'storage units', 'real estate agency', 'insurance agency',
           'accountant', 'bookkeeping', 'attorney', 'notary', 'printing', 'computer repair', 'marketing agency', 'photographer', 'caterer', 'wedding venue',
           'florist', 'event rentals', 'art gallery', 'museum', 'golf course', 'horse stables', 'fishing guide', 'tattoo', 'day care', 'tutoring', 'music lessons',
           'church thrift', 'nonprofit']
G_TOWN_TERMS = ['cleaning service', 'property management', 'handyman', 'contractor', 'landscaping', 'salon']
G_TOWNS = {'amador': ['Jackson', 'Sutter Creek', 'Ione', 'Plymouth', 'Pine Grove', 'Pioneer', 'Volcano', 'Amador City', 'Drytown'],
           'calaveras': ['San Andreas', 'Angels Camp', 'Murphys', 'Arnold', 'Valley Springs', 'Copperopolis', 'Mokelumne Hill', 'Mountain Ranch', 'West Point'],
           'tuolumne': ['Sonora', 'Jamestown', 'Columbia', 'Twain Harte', 'Tuolumne', 'Groveland', 'Mi-Wuk Village', 'Soulsbyville', 'Pinecrest']}
G_BOX = {'amador': ((38.21, -121.03), (38.72, -120.07)), 'calaveras': ((37.83, -121.03), (38.51, -120.00)), 'tuolumne': ((37.63, -120.66), (38.44, -119.20))}
G_SKIP_TYPES = {'school', 'primary_school', 'secondary_school', 'local_government_office', 'city_hall', 'courthouse', 'police', 'fire_station', 'post_office',
                'church', 'place_of_worship', 'park', 'hiking_area', 'cemetery', 'atm', 'parking', 'bus_station', 'transit_station', 'library'}
G_TYPE_CAT = [('winery', 'wine'), ('bar', 'drinks'), ('brewery', 'drinks'), ('night_club', 'drinks'), ('restaurant', 'dining'), ('cafe', 'dining'), ('bakery', 'dining'),
              ('coffee_shop', 'dining'), ('lodging', 'lodging'), ('campground', 'lodging'), ('rv_park', 'lodging'), ('hotel', 'lodging'), ('grocery_store', 'food'),
              ('supermarket', 'food'), ('veterinary_care', 'pets'), ('pet_store', 'pets'), ('dentist', 'wellness'), ('doctor', 'wellness'), ('beauty_salon', 'wellness'),
              ('hair_care', 'wellness'), ('spa', 'wellness'), ('gym', 'wellness'), ('physiotherapist', 'wellness'), ('car_repair', 'auto'), ('car_wash', 'auto'),
              ('real_estate_agency', 'realestate'), ('plumber', 'home'), ('electrician', 'home'), ('roofing_contractor', 'home'), ('general_contractor', 'home'),
              ('painter', 'home'), ('locksmith', 'home'), ('moving_company', 'home'), ('storage', 'home'), ('florist', 'events'), ('wedding_venue', 'events'),
              ('event_venue', 'events'), ('museum', 'attractions'), ('art_gallery', 'attractions'), ('golf_course', 'attractions'), ('tourist_attraction', 'attractions'),
              ('insurance_agency', 'pro'), ('accounting', 'pro'), ('lawyer', 'pro'), ('store', 'shopping')]
G_SEARCH_CAP = int(os.environ.get('GOOGLE_SEARCH_CAP', 950))    # Text Search Enterprise (includes phone, website): 1,000 free a month

def google():
    key = os.environ.get('GOOGLE_PLACES_KEY')
    if not key:
        print('google: no GOOGLE_PLACES_KEY secret, skipped'); return
    H = {'X-Goog-Api-Key': key, 'Content-Type': 'application/json'}
    fm = 'places.id,places.displayName,places.formattedAddress,places.addressComponents,places.types,places.primaryType,places.businessStatus,places.googleMapsUri,places.nationalPhoneNumber,places.websiteUri,nextPageToken'
    used = {'search': 0}
    found = {c: {} for c in COUNTIES}
    towns_of = {c: [t for t in G_TOWNS[c]] for c in COUNTIES}
    def in_county(p, c):
        comp = {t: x.get('longText') for x in p.get('addressComponents', []) for t in x.get('types', [])}
        z5 = (comp.get('postal_code') or '')[:5]
        if z5: return ZIP2C.get(z5) == c
        # service-area businesses hide their street and ZIP: go by county or town
        if (comp.get('administrative_area_level_2') or '').lower() == f'{c} county': return True
        loc = (comp.get('locality') or '').lower()
        return bool(loc) and any(loc == t.lower() for t in COUNTY_TOWNS[c][0])
    only_named = os.environ.get('GOOGLE_ONLY') == 'lookups'
    queries = []
    if not only_named:
        for c in COUNTIES:
            queries += [(c, f'{term} in {c.title()} County, California', 3, True) for term in G_TERMS]
        for c in COUNTIES:
            queries += [(c, f'{term} in {t}, CA', 1, False) for t in towns_of[c] for term in G_TOWN_TERMS]
    named = {c: {} for c in COUNTIES}
    lookups = [l.strip() for l in open('lookups.txt').read().splitlines() if l.strip() and not l.startswith('#')] if os.path.exists('lookups.txt') else []
    for l in lookups:
        town = l.rsplit(',', 1)[-1].strip()
        c = next((k for k in COUNTIES if any(town.lower() == t.lower() for t in COUNTY_TOWNS[k][0])), None)
        if c: queries.append((c, f'{l}, CA', 1, None))
    for c, text, pages, strict in queries:
        (lo_lat, lo_lng), (hi_lat, hi_lng) = G_BOX[c]
        if True:
            tok = None
            for _ in range(pages):
                if used['search'] >= G_SEARCH_CAP: break
                body = {'textQuery': text, 'pageSize': 20 if strict is not None else 3}
                rect = {'rectangle': {'low': {'latitude': lo_lat, 'longitude': lo_lng}, 'high': {'latitude': hi_lat, 'longitude': hi_lng}}}
                if strict: body['locationRestriction'] = rect
                elif strict is False: body['locationBias'] = rect
                if tok: body['pageToken'] = tok
                r = requests.post('https://places.googleapis.com/v1/places:searchText', json=body, headers={**H, 'X-Goog-FieldMask': fm}, timeout=60)
                used['search'] += 1
                if not r.ok: print('google search error', r.status_code, r.text[:200]); break
                j = r.json()
                for p in j.get('places', []):
                    if p.get('businessStatus') and p['businessStatus'] != 'OPERATIONAL': continue
                    types = set(p.get('types', []))
                    if types & G_SKIP_TYPES and not types & {'store', 'restaurant', 'lodging'}: continue
                    if not in_county(p, c): continue
                    if strict is None:
                        want = set(re.findall(r'[a-z0-9]+', text.lower().rsplit(',', 2)[0].replace("'", ''))) - {'the', 'and', 'inc', 'llc'}
                        got = set(re.findall(r'[a-z0-9]+', p['displayName']['text'].lower().replace("'", ''))) - {'the', 'and', 'inc', 'llc'}
                        if not want or len(want & got) / len(want) < 0.6: continue  # a different business
                    (named if strict is None else found)[c][p['id']] = p
                    if strict is None: break  # a name lookup keeps only its best match
                tok = j.get('nextPageToken')
                if not tok: break
                time.sleep(1.5)
    # phone and website for every place, within the free monthly cap
    for c in COUNTIES:
      for kind, pool, minimum in (('google', found, 40), ('gnamed', named, 0)):
        if kind == 'google' and only_named: continue
        rows = []
        for pid, p in pool[c].items():
            comp = {t: x.get('longText') for x in p.get('addressComponents', []) for t in x.get('types', [])}
            town = town_of(comp.get('locality') or comp.get('neighborhood') or '', c)
            ph, web = p.get('nationalPhoneNumber', ''), p.get('websiteUri', '')
            types = p.get('types', [])
            cat = next((k for t, k in G_TYPE_CAT if t in types), '')
            street = (p.get('formattedAddress') or '').split(',')[0]
            has_street = bool(re.match(r'\d', street))
            rows.append({'name': p['displayName']['text'], 'addr': (p.get('formattedAddress') or '').replace(', USA', '') if has_street else f'{town}, CA',
                         'town': town, 'phone': phone(ph), 'web': web, 'desc': '', 'cats': ['gcd:' + cat] if cat else [], 'gmaps': p.get('googleMapsUri', ''), 'gid': pid})
        save(kind, c, rows, minimum)
    print('google places found', {c: len(found[c]) for c in COUNTIES}, 'named', {c: [p['displayName']['text'] for p in named[c].values()] for c in COUNTIES}, 'searches used', used)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for fn in ([abc, cslb, osm, google] if which == 'all' else [globals()[which]]):
        try: fn()
        except Exception as e: print('FAILED', fn.__name__, repr(e))
