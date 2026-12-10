"""Merge, clean and categorize directory data for Amador and Calaveras counties."""
import json, re, html, unicodedata, collections

def clean(s):
    s = html.unescape(s or '')
    s = s.replace('​', ' ').replace('\xa0', ' ')
    s = s.replace('—', ', ').replace('–', '-')  # no em dashes anywhere
    return re.sub(r'\s+', ' ', s).strip()

def norm_name(n):
    n = unicodedata.normalize('NFKD', n.lower())
    n = re.sub(r'&|\band\b', ' ', n)
    n = re.sub(r'\b(inc|llc|co|company|the|of|ca|jackson|amador|winery|wines|vineyards?|cellars?)\b', ' ', n)
    return re.sub(r'[^a-z0-9]', '', n)

def fmt_phone(p):
    if not p: return ''
    dg = re.sub(r'\D', '', p)
    if re.fullmatch(r'1?\d{10}', dg) and not re.search(r'[A-Za-z]', p):
        dg = dg[-10:]
        return f'({dg[:3]}) {dg[3:6]}-{dg[6:]}'
    m = re.search(r'\(?\b(\d{3})\)?[\s.\-]*(\d{3})[\s.\-]*(\d{4})\b', p)
    if not m:
        return ''
    a, b, c = m.groups()
    if a == '800' and 'WINN' in p.upper():
        return '(800) 822-9466'
    return f'({a}) {b}-{c}'

PHONE_RE = re.compile(r'\(?\b[2-9]\d{2}\)?[\s.\-]*\d{3}[\s.\-]*\d{4}\b')
EMAIL_RE = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.(?:com|net|org|us|biz|info|edu|gov|co|ag|wine)\b', re.I)
URL_RE = re.compile(r'(?:https?://)?(?:www\.)?[a-z0-9\-]+(?:\.[a-z0-9\-]+)*\.(?:com|net|org|us|biz|info|wine|studio|health|services|ag)(?:/[^\s,;"]*)?', re.I)

def fmt_web(w):
    w = clean(w).strip().rstrip('.,;')
    if not w or w.lower().startswith('mailto') or 'visit website' in w.lower():
        return ''
    w = re.sub(r'^(https?://)?', '', w, flags=re.I)
    w = w.replace('%27', "'")
    if '.' not in w.split('/')[0]:
        return ''
    if re.search(r'(twitter\.com|tshq\.bluesombrero|yelp\.com|menutuff\.com|res-discover\.com)', w, re.I):
        return ''
    return 'https://' + w.rstrip('/')

# ---------------------------------------------------------------- communities
AMADOR_TOWNS = ['Amador City', 'Sutter Creek', 'Pine Grove', 'River Pines', 'Fiddletown', 'Drytown', 'Plymouth',
                'Pioneer', 'Volcano', 'Martell', 'Kirkwood', 'Ione', 'Jackson', 'Silver Lake', 'Buckhorn', 'Red Corral']
AMADOR_ZIP = {'95642': 'Jackson', '95685': 'Sutter Creek', '95640': 'Ione', '95669': 'Plymouth', '95601': 'Amador City',
              '95665': 'Pine Grove', '95666': 'Pioneer', '95689': 'Volcano', '95629': 'Fiddletown', '95699': 'Drytown',
              '95654': 'Martell', '95644': 'Kirkwood', '95646': 'Kirkwood', '95675': 'River Pines'}
CAL_TOWNS = ['Angels Camp', 'Mokelumne Hill', 'Moke Hill', 'Valley Springs', 'San Andreas', 'Copperopolis', 'Murphys',
             'Arnold', 'Avery', 'Dorrington', 'Hathaway Pines', 'Vallecito', 'Douglas Flat', 'Mountain Ranch',
             'Sheep Ranch', 'West Point', 'Wilseyville', 'Rail Road Flat', 'Railroad Flat', 'Glencoe', 'Burson',
             'Wallace', 'Milton', 'Altaville', 'Camp Connell', 'Forest Meadows', 'Paloma', 'Campo Seco', 'Jenny Lind',
             'La Contenta', 'Rancho Calaveras']
CAL_ZIP = {'95222': 'Angels Camp', '95247': 'Murphys', '95223': 'Arnold', '95249': 'San Andreas', '95252': 'Valley Springs',
           '95228': 'Copperopolis', '95245': 'Mokelumne Hill', '95255': 'West Point', '95251': 'Vallecito',
           '95221': 'Altaville', '95224': 'Avery', '95229': 'Douglas Flat', '95232': 'Glencoe', '95233': 'Hathaway Pines',
           '95246': 'Mountain Ranch', '95248': 'Rail Road Flat', '95250': 'Sheep Ranch', '95254': 'Wallace',
           '95257': 'Wilseyville', '95225': 'Burson', '95226': 'Campo Seco', '95230': 'Farmington'}
CAL_ALIAS = {'Moke Hill': 'Mokelumne Hill', 'Railroad Flat': 'Rail Road Flat', 'La Contenta': 'Valley Springs',
             'Jenny Lind': 'Valley Springs', 'Rancho Calaveras': 'Valley Springs', 'Altaville': 'Angels Camp',
             'Camp Connell': 'Arnold', 'Forest Meadows': 'Murphys', 'Dorrington': 'Arnold', 'Avery': 'Arnold',
             'Hathaway Pines': 'Arnold'}
AMADOR_ALIAS = {'Martell': 'Jackson', 'Red Corral': 'Pioneer', 'Buckhorn': 'Pioneer', 'Silver Lake': 'Kirkwood',
                'River Pines': 'Plymouth'}
OUT_OF_AREA = re.compile(r'\b(Stockton|Sonora|Lodi|Placerville|Camino|Rancho Cordova|El Paso|Austin|Elk Grove|'
                         r'Sacramento|Mount Aukum|Mt\. Aukum|Farmington|Columbia|Jamestown|Oakdale|Modesto|Bear Valley|'
                         r'Markleeville|Lincoln|Murrieta|Rancho Murieta|Galt|Twain Harte|Tuolumne|Groveland)\b', re.I)

TUO_TOWNS = ['Mi-Wuk Village', 'Mi Wuk Village', 'Mi-Wuk', 'Mi Wuk', 'Sugar Pine', 'Twain Harte', 'Soulsbyville', 'East Sonora',
             'Crystal Falls', 'Phoenix Lake', 'Mono Vista', 'Standard', 'Columbia', 'Jamestown', 'Tuolumne City', 'Tuolumne',
             'Long Barn', 'Cold Springs', 'Pinecrest', 'Strawberry', 'Groveland', 'Big Oak Flat', 'Chinese Camp', 'Moccasin', 'Sonora']
TUO_ZIP = {'95370': 'Sonora', '95372': 'Soulsbyville', '95373': 'Standard', '95310': 'Columbia', '95327': 'Jamestown',
           '95379': 'Tuolumne', '95383': 'Twain Harte', '95346': 'Mi-Wuk Village', '95364': 'Pinecrest', '95375': 'Strawberry',
           '95335': 'Long Barn', '95321': 'Groveland', '95305': 'Big Oak Flat', '95309': 'Chinese Camp', '95347': 'Moccasin'}
TUO_ALIAS = {'Mi Wuk Village': 'Mi-Wuk Village', 'Mi-Wuk': 'Mi-Wuk Village', 'Mi Wuk': 'Mi-Wuk Village', 'Sugar Pine': 'Mi-Wuk Village',
             'East Sonora': 'Sonora', 'Crystal Falls': 'Sonora', 'Phoenix Lake': 'Sonora', 'Mono Vista': 'Sonora', 'Standard': 'Sonora',
             'Tuolumne City': 'Tuolumne', 'Cold Springs': 'Long Barn', 'Strawberry': 'Pinecrest', 'Big Oak Flat': 'Groveland', 'Moccasin': 'Groveland'}
TUO_OUT = re.compile(r'\b(Stockton|Lodi|Sacramento|Oakdale|Modesto|Turlock|Manteca|Riverbank|Escalon|Merced|Mariposa|Murphys|'
                     r'Angels Camp|Arnold|San Andreas|Copperopolis|Valley Springs|Jackson|Sutter Creek|Fresno|Knights Ferry|La Grange)\b', re.I)
COUNTY_TOWNS = {'amador': (AMADOR_TOWNS, AMADOR_ZIP, AMADOR_ALIAS), 'calaveras': (CAL_TOWNS, CAL_ZIP, CAL_ALIAS), 'tuolumne': (TUO_TOWNS, TUO_ZIP, TUO_ALIAS)}

def find_town(text, county):
    towns, zips, alias = COUNTY_TOWNS[county]
    if not text: return ''
    for z in re.findall(r'\b(9\d{4})\b', text):
        if z in zips:
            t = zips[z]
            return alias.get(t, t)
    for t in towns:
        tail = r'(?!\s+(County|River|Road|Rd|Meadows|Utilities|Band|Me-Wuk|Park and|Park &|Trails|Memorial|General|Visitors))' if t in ('Tuolumne', 'Sonora', 'Columbia') else ''
        if re.search(r'\b' + re.escape(t) + r'\b' + tail, text, re.I):
            return alias.get(t, t)
    return ''

# ---------------------------------------------------------------- categories
CATS = [
    ('wine', 'Wineries & Tasting Rooms'),
    ('dining', 'Restaurants & Cafes'),
    ('drinks', 'Breweries, Bars & Nightlife'),
    ('lodging', 'Lodging & Camping'),
    ('shopping', 'Shopping & Antiques'),
    ('food', 'Groceries & Specialty Food'),
    ('attractions', 'Attractions, Arts & Recreation'),
    ('wellness', 'Health, Beauty & Wellness'),
    ('home', 'Home & Trade Services'),
    ('auto', 'Auto & Transportation'),
    ('realestate', 'Real Estate'),
    ('pro', 'Professional & Financial Services'),
    ('events', 'Events, Weddings & Catering'),
    ('pets', 'Pets & Animals'),
    ('community', 'Community & Nonprofits'),
]
RULES = [
    ('wine', r'\b(winer|wines?\b|vineyard|cellars?\b|tasting room|vino\b|vintner|wine bar|wine lounge|wine works)'),
    ('drinks', r'\b(brew|taproom|tap room|saloon|pub\b|lounge|bar & grill|bar and grill|night ?life|tavern|cidery|ciderworks|distill|beer garden|casino|gaming)'),
    ('lodging', r'\b(inn\b|hotel|motel|lodg|bed ?& ?breakfast|b&b|resort|rv park|rv community|campground|camping|cabins?|cottages?|vacation rental|suites|getaways)'),
    ('events', r'\b(cater|wedding|event (rental|center|venue)|party rental|rentals|venue|photograph|dj\b|florist|flowers|bridal)'),
    ('dining', r'\b(restaurant|cafe|café|bistro|grill|diner|pizza|pizzeria|burger|bbq|taqueria|deli\b|delicatessen|bakery|baked|donut|coffee|espresso|roast|ice cream|creamery|sweets|kitchen|eatery|food truck|tea\b|juice|smoothie|ravioli|salsa|bagel|sushi|thai|mexican|italian|steak|soul food)'),
    ('food', r'\b(market|grocery|meat|butcher|farm stand|produce|farmers market|olive oil|provisions|honey|nuts\b|cheese)'),
    ('pets', r'\b(veterinar|vet clinic|animal (center|hospital|clinic)|pet\b|pets\b|k9|kennel|grooming|dog\b|rescue|humane|wildlife care)'),
    ('wellness', r'\b(salon|spa\b|barber|nail|hair|wax|esthetic|massage|yoga|fitness|gym|jiujitsu|martial|dental|dentist|orthodont|chiropract|physical therapy|medical|health|clinic|hospital|hospice|pharmacy|optometr|eye ?care|therapy|therapist|counsel|wellness|tattoo|electrolysis|home care|senior living|care center|skin care|perfume)'),
    ('realestate', r'\b(real ?estate|realty|realtor|properties|property management|homes? (for sale|and vines)|sotheby|century 21|re/max|remax|apartments|title (company)?|escrow)'),
    ('auto', r'\b(auto|tire|tires|car wash|towing|transit|transportation|limo|shuttle|driver|propane|fuel|gas station|ampm|smog|oil change|speedee|midas|dealership|ford|chevrolet|rail explorers)'),
    ('home', r'\b(construct|contractor|builder|plumb|electric|hvac|heating|air condition|roof|septic|pest|landscap|tree service|pool|solar|flooring|carpet|window clean|glass|fireplace|appliance|excavat|pump|well drilling|lock ?smith|remodel|paint(ing|er)|cleaning|janitorial|handyman|security|alarm|survey|engineering|architect|interior design|furniture|mattress|waste|recycl|disposal|goat|land clear|propane|portables|storage|hardware|saw center)'),
    ('pro', r'\b(insurance|bank|credit union|financ|bookkeep|payroll|tax\b|cpa|account|attorney|law\b|legal|lawyer|mortgage|invest|advis|wealth|retirement|marketing|seo|web ?design|graphic|printing|print|publishing|radio|media|consult|coaching|computer|tech\b|it services|drone|signs?\b|engraving|awards|apparel|logowear|staffing|hr\b|travel (agency|group)|postal|shipping|telephone|communications|internet|notary|drug testing|investigat)'),
    ('attractions', r'\b(museum|cavern|caves?\b|mine\b|mining|gold|theat(er|re)|cinema|movie|gallery|art(s|ist)?\b|studio|music|band\b|concert|tour|golf|bowling|lanes|park\b|lake|river|rafting|kayak|fishing|tackle|hunting|preserve|ranch|trail|ski|stables|horse|recreation|historic|history|castle|foundry|railroad|zip ?line|mini golf|entertainment|outdoor|sports)'),
    ('shopping', r'\b(antique|boutique|gift|shop|shoppe|store|mercantile|emporium|vintage|thrift|consign|jewel|clothing|apparel|books|bookstore|home ?(&|and) ?garden|decor|kitchen store|music box|trading post|collectibles|framing|sporting goods|outfitter|nursery|garden center)'),
    ('community', r'\b(foundation|association|society|club|rotary|lions|elks|legion|chamber|council|alliance|church|ministr|nonprofit|non-profit|501|volunteer|community|league|committee|conservancy|land trust|habitat|resource connection|first 5|veterans|native (sons|daughters)|soroptim|aauw|scots|grange|food bank|interfaith|education|school|library|college|job training)'),
]
SRC_CAT = {
    # Visit Amador categories
    'Wine & Beer': 'wine', 'Tap Room': 'drinks', 'Night Life': 'drinks', 'Gaming': 'drinks',
    'Restaurant': 'dining', 'Cafe/Deli': 'dining', 'Burger/Pizza/BBQ': 'dining', 'Bakery/Confection': 'dining',
    'Coffee/Tea/Juice': 'dining', 'Hotel/Motel/Inn': 'lodging', 'Bed & Breakfast': 'lodging', 'RV Park & Camping': 'lodging',
    'Cottage/Cabin': 'lodging', 'Vacation Rental': 'lodging', 'Vacation Rental/Cabin': 'lodging', 'Shopping': 'shopping',
    'Grocery & Specialty': 'food', 'Health & Wellness': 'wellness', 'History': 'attractions', 'Tour': 'attractions',
    'Outdoor': 'attractions', 'Recreation': 'attractions', 'Arts & Entertainment': 'attractions', 'Wedding': 'events',
    'Meeting': 'events', 'Associations': 'community', 'Pet Boarding': 'pets',
    # GoCalaveras path categories
    'calaveras-wineries': 'wine', 'breweries-beer-saloons': 'drinks', 'restaurants': 'dining', 'food-drink': 'dining',
    'bakery': 'dining', 'lodging': 'lodging', 'campgrounds': 'lodging', 'shopping': 'shopping', 'grocery-stores': 'food',
    'farmers-market': 'food', 'attractions': 'attractions', 'outdoor-recreation': 'attractions', 'caves': 'attractions',
    'biking': 'attractions', 'hiking': 'attractions', 'swimming': 'attractions', 'to-do': 'attractions',
    'health-wellness': 'wellness', 'wedding-spas-beauty': 'wellness', 'real-estate': 'realestate',
    'business-services': 'pro', 'services': 'pro', 'wedding-venues': 'events', 'venues-and-events': 'events',
    'wedding-catering': 'events', 'wedding-flowers': 'events', 'wedding-transportation': 'auto',
    'wedding-services': 'events', 'wedding-photographers': 'events', 'wedding-entertainment': 'events',
    'weddings-cakes': 'dining',
    # Calaveras Chamber categories
    'agriculture': 'food', 'automotive': 'auto', 'business-professional-services': 'pro', 'churches': 'community',
    'construction': 'home', 'family-child-care': 'community', 'insurance': 'pro', 'medical-healthcare': 'wellness',
    'service-organizations': 'community', 'travel-lodging': 'lodging', 'venue-entertainment': 'attractions',
    'animals-veterinary': 'pets', 'banks-financial': 'pro', 'business-associations': 'community',
    'communications-phone': 'pro', 'education': 'community', 'marketing-advertising': 'pro', 'non-profits': 'community',
    'restaurants-food-beverages': 'dining', 'tourism-things-to-do': 'attractions', 'wine-distilleries': 'wine',
    # Tuolumne County Chamber categories
    'autoservices': 'auto', 'eat-drink': 'dining', 'gas-stations': 'auto', 'hospitality': 'lodging', 'it-services': 'pro',
    'legal-services': 'pro', 'non-profit': 'community', 'real-estate-title-mortgage': 'realestate', 'recreation-activities': 'attractions',
    'shop': 'shopping', 'consumer-services': 'pro', 'county-resources': 'community', 'construction-home-improvement': 'home',
    'educational-resources': 'community', 'rentals-and-storage': 'home', 'pet-services': 'pets', 'yard-improvements': 'home',
    # Visit Tuolumne County partner category ids
    'vt273': 'dining', 'vt729': 'dining', 'vt771': 'dining', 'vt582': 'wine', 'vt261': 'lodging', 'vt262': 'lodging', 'vt268': 'lodging',
    'vt279': 'lodging', 'vt280': 'lodging', 'vt453': 'lodging', 'vt563': 'lodging', 'vt753': 'lodging', 'vt754': 'lodging',
    'vt274': 'shopping', 'vt565': 'shopping', 'vt257': 'attractions', 'vt441': 'attractions', 'vt455': 'attractions', 'vt586': 'attractions',
    'vt733': 'attractions', 'vt433': 'attractions', 'vt730': 'attractions', 'vt277': 'attractions', 'vt439': 'attractions', 'vt461': 'attractions',
    'vt568': 'attractions', 'vt263': 'events', 'vt282': 'events', 'vt438': 'events', 'vt440': 'events', 'vt466': 'events', 'vt554': 'events',
    'vt556': 'events', 'vt577': 'events', 'vt588': 'events', 'vt589': 'events', 'vt590': 'events', 'vt591': 'events',
}

# Town chambers and business associations (scrape.py chambers())
for _k in [c for c, _ in CATS]:
    SRC_CAT['sc:' + _k] = _k; SRC_CAT['acba:' + _k] = _k
    SRC_CAT['gcd:' + _k] = _k  # opendata.py sources (ABC, CSLB, OpenStreetMap, Google)
SRC_CAT.update({
    'yc:real-estate-%26-property-management': 'realestate', 'yc:real-estate-': 'realestate', 'yc:artists-%26-craftsmen': 'attractions',
    'yc:food-%26-beverage': 'dining', 'yc:food': 'dining', 'yc:retail-food': 'food', 'yc:clubs-%26-non-profit': 'community', 'yc:retail': 'shopping',
    'yc:recreation-services': 'attractions', 'yc:lodging': 'lodging', 'yc:stay': 'lodging', 'yc:automotive': 'auto', 'yc:general-services': 'pro',
    'yc:wellness': 'wellness', 'yc:utilities-': 'home', 'yc:education': 'community', 'yc:arts-%26-entertainment': 'attractions',
    'yc:community': 'community', 'yc:financial-services': 'pro', 'yc:youth-services': 'community', 'yc:economic-development': 'community',
    'yc:visitor-services': 'community', 'yc:insurance': 'pro', 'yc:community-service': 'community', 'yc:government-agencies': 'community',
    'mba:restaurants': 'dining', 'mba:bakeries': 'dining', 'mba:catering': 'events', 'mba:tasting-rooms': 'wine', 'mba:bars': 'drinks',
    'mba:beer-pub-tap-room': 'drinks', 'mba:coffee-tea-and-other-drinks': 'dining', 'mba:bbs': 'lodging', 'mba:hotel-motel': 'lodging',
    'mba:vacation-rentals': 'lodging', 'mba:antiques': 'shopping', 'mba:art-galleries': 'attractions', 'mba:clothing': 'shopping',
    'mba:florists': 'events', 'mba:food': 'food', 'mba:gifts-cards-home-decor': 'shopping', 'mba:home-garden': 'shopping',
    'mba:sporting-goods': 'shopping', 'mba:toys-kid-stuff': 'shopping', 'mba:activities': 'attractions', 'mba:parks': 'attractions',
    'mba:tours': 'attractions', 'mba:live-entertainment': 'attractions', 'mba:museums': 'attractions', 'mba:entertainers-musicians': 'events',
    'mba:event-planning': 'events', 'mba:photography-video': 'events', 'mba:wedding_conference_locations': 'events',
    'mba:day-spas_salons': 'wellness', 'mba:holistic': 'wellness', 'mba:medical-dental': 'wellness', 'mba:security': 'home', 'mba:storage': 'home',
    'mba:community_organizations': 'community', 'mba:homeowners-associations': 'community', 'mba:spiritual-and-religious-organizations': 'community',
    'mba:grooming': 'pets', 'mba:supplies-services': 'pets', 'mba:veterinary': 'pets', 'mba:financial-insurance-services': 'pro',
    'mba:marketing-internet-services': 'pro', 'mba:music-lessons': 'attractions', 'mba:news-media-outlets': 'pro', 'mba:other-professional-services': 'pro',
    'mba:building-design': 'home', 'mba:home-repairs': 'home', 'mba:real-estate': 'realestate', 'mba:farms-csas': 'food', 'mba:vineyards': 'wine',
    'mba:transportation': 'auto', 'mba:eat': 'dining', 'mba:drink': 'drinks', 'mba:shop': 'shopping', 'mba:stay': 'lodging', 'mba:play': 'attractions',
    'mba:pets': 'pets', 'mba:home-services': 'home', 'mba:professional-services': 'pro', 'mba:real-estate-construction': 'home',
    'mba:health-wellness': 'wellness', 'mba:organizations': 'community', 'mba:arts-entertainment': 'attractions', 'mba:event-resources': 'events',
    'mba:agriculture': 'food',
})

def classify(name, desc, src_cats):
    text = f'{name} {desc}'.lower()
    nm = name.lower()
    # strong name signals first
    for key, rx in RULES:
        if re.search(rx, nm):
            if key == 'attractions' and src_cats:  # names like "Gold Country Lanes" stay with source category if given
                break
            return key
    for c in src_cats:
        if c in SRC_CAT:
            return SRC_CAT[c]
    for key, rx in RULES:
        if re.search(rx, text):
            return key
    return 'pro'

# ---------------------------------------------------------------- exclusions
EXCLUDE_NAME = re.compile(
    r'^(city of|county of|amador county auditor|united states post|pg ?& ?e|pg e$|east bay mud|wal ?mart|staples$|pnc bank|'
    r'golden 1|at ?&? ?t|mcdonalds|baskin|jamba|aaa\b|primerica|zenbusiness|z[oó]calo|health net|bristol hospice|'
    r'big valley ford|american red cross|amador county democratic|amador county republican|calaveras county$|subway|'
    r'papa murphy|big 5|starbucks|dollar|safeway|rite aid|cvs|o\'reilly|autozone|chase|wells fargo|bank of america|'
    r'adventist health|sierra pacific industries|alpine county|calaveras county water|amador water agency|'
    r'calaveras government|calaveras county (animal|airport|library|public)|richard a\. ciummo|ucce|mother lode job|'
    r'dignity health|sutter amador hospital|amador senior center|first 5|nexus youth|operation care|'
    r'buena vista gaming authority|kristina agustin|neil carlson|lucy hackett\.$|amador county association of realtors®?$)',
    re.I)

def polish(s, name):
    nm = re.escape(name.strip())
    s = re.sub(r'^(?:' + nm + r')\s+(?=[A-Z])', '', s)
    s = re.sub(r'^\d{1,6}\s+[^.]*?\b9\d{4}\b,?\s*', '', s)
    s = re.sub(r'\s*\d{2,6} [A-Z0-9][\w .-]{2,40}?,? [A-Z][a-z]+(?: [A-Z][a-z]+)?,? CA,? 9\d{4}\.?$', '.', s)
    s = re.sub(r'^(Youtube|YouTube|Facebook|Instagram|Blogs?)\b.*?(?=[A-Z][a-z]+ [a-z])', '', s)
    s = re.sub(r'^(Website|Visit Website|Menu|About Us|About|Welcome!?)\s+(?=[A-Z])', '', s)
    nt = {re.sub(r'[^a-z0-9]', '', w.lower()) for w in re.split(r'[\s&]+', name)} - {'', 'and', 'the', 'a'}
    nj = re.sub(r'[^a-z0-9]', '', name.lower())
    ws = s.split(' ')
    k = 0
    for w in ws[:8]:
        wn = re.sub(r'[^a-z0-9]', '', w.lower())
        if wn and (wn in nt or (len(wn) > 3 and wn in nj) or wn in ('and', 'diner', 'house', 'cafe')) or w in ('&',):
            k += 1
        else:
            break
    if k >= 2 and k < len(ws) and ws[k][:1].isupper():
        s = ' '.join(ws[k:])
    s = re.sub(r'\s*\d{2,6}\s+[^.]{0,60}?\b(?:Hwy|Highway|Road|Rd|Street|St|Ave|Drive|Dr|Lane|Way)\b[^.]{0,40}?\b9\d{4}\s*', ' ', s).strip()
    if s[:1].islower():
        s = name.strip() + ' ' + s
    s = re.sub(r'\.\.$', '.', s.strip())
    return s

def first_sentence(desc, name):
    d = clean(desc)
    d = re.sub(r'\b\d+ of \d+\b', ' ', d)
    d = re.sub(r'Category\(s\):.*$', '', d)
    d = re.sub(r'(Tags|Social Media|Custom Fields|Business Info|Be A Fan).*$', '', d)
    d = re.sub(r'https?://\S+|www\.\S+', '', d)
    d = re.sub(r'\.add \{[^}]*\}', '', d)
    d = clean(d)
    if not d or len(d) < 25:
        return ''
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', d)
    merged = []
    for p in parts:  # a 'sentence' ending on a preposition is a source typo: glue it to the next one
        if merged and re.search(r'\b(along|to|of|with|for|in|at|on|the|and|our|your|a|an)\.$', merged[-1], re.I):
            merged[-1] = merged[-1][:-1] + ' ' + p
        else:
            merged.append(p)
    parts = merged
    s = ''
    for p in parts:
        p = p.strip()
        if len(re.sub(r'[^A-Za-z]', '', p)) < 15:  # skip address or phone fragments
            continue
        if re.match(r'^(Hours|Phone|Email|Address|Open|Located at|Tasting Room (is )?open|Mailing)', p, re.I):
            continue
        if re.search(r'\b(blogs?|youtube|facebook page|instagram|click here|read the reviews|trip ?advisor)\b', p, re.I):
            continue
        p = polish(polish(p, name), name)
        if len(re.sub(r'[^A-Za-z]', '', p)) < 15:
            continue
        s = p
        break
    if not s:
        return ''
    s = re.sub(r'\s*(Hours?|Phone|Email|Tasting Room Open)\b.*$', '', s)
    s = re.sub(r'\d{3,6} [A-Z][a-z]+ (Road|Rd|Street|St|Hwy|Highway|Ave)\b.*$', '', s).strip()
    if len(s) > 170:
        cut = s[:170]
        cut = cut[:cut.rfind(' ')].rstrip(',;:-')
        s = cut + '...'
    if s and s[-1] not in '.!?':
        s += '.'
    if len(s) < 25:
        return ''
    if re.search(r'closed until|temporarily closed|permanently closed|closed for (the )?20', s, re.I) or re.match(r'^([A-Z]{2,}[\W]+){2,}', s):
        return ''
    letters = re.sub(r'[^A-Za-z]', '', s)
    if letters and sum(ch.isupper() for ch in letters) / len(letters) > 0.35:
        return ''
    if re.search(r'\b(AM|PM|am|pm)\b.*\b(AM|PM|am|pm)\b', s[:60]) or s.startswith(('-', '(', '|')):
        return ''
    if re.search(r'[a-z][A-Z][a-z]', s.replace('McD','').replace('MacD','')) and len(re.findall(r'[a-z][A-Z][a-z]', s)) > 1:
        return ''
    # avoid starting with the same "Welcome to X" phrasing
    s = re.sub(r'^Welcome to ', 'Welcome to ', s)
    return s

def fallback_intro(name, cat, town, county_name):
    label = dict(CATS)[cat]
    where = town if town else county_name
    nouns = {
        'wine': 'Winery and tasting room', 'dining': 'Local eatery', 'drinks': 'Local spot for drinks and entertainment',
        'lodging': 'Place to stay', 'shopping': 'Local shop', 'food': 'Local food source',
        'attractions': 'Local attraction', 'wellness': 'Health and wellness provider', 'home': 'Home and trade services',
        'auto': 'Automotive and transportation services', 'realestate': 'Real estate services',
        'pro': 'Professional services', 'events': 'Event and wedding services', 'pets': 'Pet and animal services',
        'community': 'Community organization'}
    return f'{nouns[cat]} serving {where}.'

HOURS_STOP = r'(?=\s*(Website|Email|Address|Phone|Admission|Category|Be A Fan|Links|Tags|Located|Please|$))'
def extract_hours(*texts):
    for t in texts:
        if not t: continue
        t = clean(t)
        m = re.search(r'\bHours(?: Open)?\s*:?\s*(.{4,220}?)' + HOURS_STOP, t)
        if m:
            h = m.group(1).strip(' :;-')
            if re.search(r'website|see the|visit the|up-to-date', h, re.I):
                continue
            h = re.sub(r'(?<=[a-z0-9.])(?=(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\b)', '; ', h)
            h = re.sub(r'(?<=[ap]m)(?=[A-Z])', '; ', h, flags=re.I)
            h = re.sub(r'\s*;\s*;\s*', '; ', h)
            return h[:200].strip('; ')
    for t in texts:
        if not t: continue
        t = clean(t)
        m = re.search(r'((?:Open )?(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun|Daily|Thursday|Friday|Saturday|Wednesday)[A-Za-z]*'
                      r'[^.]{0,80}?\d{1,2}(?::\d{2})?\s*(?:am|a\.m\.|pm|p\.m\.)[^.]{0,60}?\d{1,2}(?::\d{2})?\s*(?:am|a\.m\.|pm|p\.m\.))', t, re.I)
        if m:
            return m.group(1).strip()[:160]
    return ''

def extract_address(text, county):
    t = clean(text)
    m = re.search(r'(?<![\d\-:$])(\d{1,6}[A-Za-z]?\s+(?:[NSEW]\.?\s+)?(?:[A-Z0-9][\w\'.]*\s+){0,4}?(?:(?:State |CA )?(?:Highway|Hwy)\.?\s*\d{1,3}|CA-\d+|Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Lane|Ln|Way|Blvd|Court|Ct|Place|Pl|Circle|Highway|Hwy)\.?'
                  r'(?:,?\s*(?:Suite|Ste|Unit|#)\s*[A-Za-z0-9\-]{1,5}?(?=[A-Z][a-z]|[\s,.]|$))?)', t)
    if m:
        a = m.group(1).strip().rstrip(',')
        town = find_town(t[m.end():m.end() + 60], county)
        return a, town
    return '', ''

def tidy_addr(addr, town):
    a = clean(addr)
    a = re.sub(r'^(and )?Mailing\s*', '', a, flags=re.I)
    a = re.sub(r'\s+CA\s+\d{5}(-\d*)?$', '', a)
    a = re.sub(r'\s+US$', '', a)
    a = re.sub(r'\b(9\d{4})-$', r'\1', a)
    if not a or not re.search(r'\d', a) or re.match(r'^(n/a|CA|PO Box|P\.?O\.? Box)', a, re.I):
        return ''
    if town and town.lower() not in a.lower():
        a = a.rstrip(',') + ', ' + town
    return a


DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
AB = dict(zip(DAYS, ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']))
def compress_hours(h):
    h = clean(h).replace('\u2013', '-').replace(' – ', ' - ')
    parts = re.findall(r'(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday):\s*(Closed|Open 24 hours|[\d:]+\s*(?:[AP]M)?\s*[-–]\s*[\d:]+\s*[AP]M)', h, re.I)
    if len(parts) < 5:
        return h
    vals = {d.capitalize(): re.sub(r'\s*[-–]\s*', '-', v.replace(':00', '').replace(' AM', 'am').replace(' PM', 'pm')) for d, v in parts}
    def ampm(v):
        m = re.match(r'^(\d{1,2})(:\d\d)?-', v)
        if m and 6 <= int(m.group(1)) <= 11:
            v = m.group(1) + (m.group(2) or '') + 'am' + v[m.end() - 1:]
        elif m and int(m.group(1)) == 12:
            v = m.group(1) + (m.group(2) or '') + 'pm' + v[m.end() - 1:]
        return v
    vals = {k: ampm(v) for k, v in vals.items()}
    out, i = [], 0
    while i < 7:
        d = DAYS[i]
        v = vals.get(d)
        j = i
        while j + 1 < 7 and vals.get(DAYS[j + 1]) == v:
            j += 1
        if v:
            span = AB[d] if i == j else f'{AB[d]}-{AB[DAYS[j]]}'
            out.append(f'{span} {v}')
        i = j + 1
    return ', '.join(out)
