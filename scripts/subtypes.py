"""Business types within each category, for the "Type" filter on category pages.

Each listing gets one type. The name decides first (a business called "Lighthouse Electric" is electrical
whatever its description says); when the name says nothing, the description and the contractor license
trade decide. Listings that match nothing are left without a type and show under "Other".

Rules run in order inside a category, so put the narrow types (septic, chimney sweep) before broad ones
(general contractors). Patterns match lowercase text on word starts.

    python scripts/subtypes.py report     # counts per type and a sample of untyped listings
"""
import re
import sys

T = {
    'home': [
        ('solar', 'Solar', r'solar'),
        ('septic', 'Septic, wells & water', r'septic|well drill|water well|pump (service|co)|pumps?\b|water (treatment|systems?|softener|conditioning)|drilling|wells?\b(?! fargo)'),
        ('pest', 'Pest control', r'pest|termite|extermina|rodent'),
        ('chimney', 'Chimney & fireplace', r'chimney|fireplace|stove|hearth'),
        ('hvac', 'Heating & air', r'heating|cooling|air condition|hvac|heat(ing)? (and|&) air|furnace|heat pump|refrigerat|sheet metal|mechanical'),
        ('plumbing', 'Plumbing', r'plumb|rooter|drain|water heater'),
        ('electrical', 'Electrical', r'electric(?!al engineer)|wiring|generator'),
        ('roofing', 'Roofing & gutters', r'roof|gutter'),
        ('tree', 'Tree service', r'tree|arbor|stump|logging|timber|forestry|fire ?(fuel|break)|brush clear|defensible'),
        ('landscape', 'Landscaping & yard', r'landscap|lawn|yard|garden(ing|er)|irrigation|mowing|hardscape|sprinkler|weed'),
        ('cleaning', 'Cleaning', r'clean|janitor|maid|housekeep|pressure wash|power wash|window wash|carpet care|restoration|water damage|mold'),
        ('painting', 'Painting', r'paint(?!ball)|coatings?|stain'),
        ('floors', 'Floors, tile & cabinets', r'floor|tile|carpet|countertop|granite|cabinet|kitchen|marble|quartz|terrazzo|wood ?work|millwork|finish carpentry'),
        ('drywall', 'Drywall, insulation & plaster', r'drywall|insulat|plaster|stucco|lath'),
        ('concrete', 'Excavation, paving & concrete', r'excavat|grading|paving|asphalt|concrete|masonry|stone ?work|earth ?work|engineering contractor|general engineering|parking and highway|demolition|trucking|gravel|rock\b|sealant|sealcoat|retaining wall|underground|pipeline'),
        ('fence', 'Fencing, welding & metal', r'fenc|gate|weld|metalwork|iron ?work|steel|metal (fab|build)|fabricat|ornamental'),
        ('glass', 'Windows, doors & glass', r'window|glass|glazing|door|screen|shutter|blind'),
        ('pools', 'Pools & spas', r'pool|hot tub|spas?\b|tubs?\b'),
        ('security', 'Locks, security & fire safety', r'lock(smith)?|security|alarm|fire (protection|extinguish|sprinkler|safety)|camera|surveillance'),
        ('moving', 'Moving, storage & hauling', r'storage|moving|movers|haul|junk|dumpster|disposal|waste|recycl|garbage|sanitation|portable (toilet|restroom)|porta'),
        ('propane', 'Propane & firewood', r'propane|firewood|fuel oil|heating oil|gas co'),
        ('appliance', 'Appliance repair', r'appliance'),
        ('design', 'Architects, design & surveying', r'architect|interior design|design(s|ers?)?\b|drafting|survey|engineer|inspection|energy'),
        ('handyman', 'Handyman & repair', r'handyman|handy man|home (repair|maintenance|improvement|services)|property maintenance|odd jobs|fix ?it|repairs?\b|maintenance'),
        ('builders', 'General contractors & builders', r'construct|builder|building|homes?\b|remodel|renovat|contractor|carpent|framing|cabin|deck|decks|patio|barn|garage|siding|structures|develop'),
        ('rental', 'Equipment rental', r'rental|rentals|equipment'),
    ],
    'pro': [
        ('insurance', 'Insurance', r'insurance|state farm|allstate|farmers|edward jones(?=.*insur)|nationwide|mutual'),
        ('tax', 'Accounting & tax', r'tax|cpa|account|bookkeep|payroll|enrolled agent|h&r block|h ?& ?r'),
        ('legal', 'Legal services', r'law\b|laws\b|law (office|firm|group|center|corp)|attorney|atty|lawyer|legal|esq|paralegal|estate planning|probate|mediat|district attorney|public defender'),
        ('finance', 'Banking, investing & lending', r'bank|credit union|financ|wealth|invest|advis|retirement|edward jones|lending|loan|capital|fiduciar|annuit|planner'),
        ('marketing', 'Marketing, design & print', r'market|advertis|media|design|graphic|sign(s|age)?\b|print|engrav|embroider|screen print|photo|video|brand|creative|seo|promot|publish|news|radio|magazine|kvgc|\bam\b|\bfm\b|journal|press'),
        ('tech', 'Tech, IT & web', r'computer|\bit\b|tech|software|network|web|internet|wireless|cellular|phone|telecom|data|cyber|pc\b|electronics|cricket|verizon|t-mobile|at&t|satellite|broadband'),
        ('notary', 'Notary, shipping & office', r'notary|ship|pack|mail|postal|ups store|fedex|copy|office (supply|services)|document|courier|printing|po box|live scan|fingerprint'),
        ('personal', 'Personal services', r'cleaners|dry clean|laundr|laundromat|linen|tailor|alteration|watch|clock|shoe repair|travel|photograph|images|funeral|mortuar|cemetery|monument|memorial|engrav|tutor|pet sit|errand|concierge|organiz'),
        ('staffing', 'Staffing & business services', r'staffing|employ|recruit|temp|consult|business|management|associates|enterprise|solutions|services inc|group|agency|coach|training'),
    ],
    'wellness': [
        ('dental', 'Dentists & orthodontists', r'dent|dds|dmd|orthodon|oral surg|endodon|periodon'),
        ('eye', 'Eye care', r'optom|optic|eye|vision|ophthalm|\bod\b|o\.d\.'),
        ('care', 'Senior & home care', r'home care|home health|in-home|senior|assisted|hospice|caregiv|memory care|residential care|elder|assistcare|nursing'),
        ('chiro', 'Chiropractic & physical therapy', r'chiropract|\bdc\b|d\.c\.|physical therap|rehab|sports medicine|\bpt\b|orthoped|spine|acupunct|osteopath'),
        ('massage', 'Massage & bodywork', r'massage|bodywork|\bcmt\b|reflexolog|myofascial'),
        ('counsel', 'Counseling & mental health', r'counsel|therapist|psych|\bmft\b|lmft|lcsw|behavioral|mental health|recovery|addiction|marriage|family therapy'),
        ('pharmacy', 'Pharmacies', r'pharm|drug|\brx\b|apothecar'),
        ('medical', 'Doctors & medical clinics', r'\bmd\b|m\.d\.|\bdo\b|d\.o\.|physician|doctor|\bdr\b|dr\.|medical|clinic|health center|healthcare|health care|urgent|hospital|family (practice|medicine)|pediatric|dermatolog|cardio|podiatr|audiolog|hearing|lab\b|laborator|imaging|radiolog|surgery|surgeon|obstetric|women.s health|nurse|np\b|wound|infusion|dialysis|cancer|oncolog|vaccin'),
        ('fitness', 'Fitness, yoga & martial arts', r'fitness|gym|yoga|pilates|crossfit|training|trainer|martial|karate|jiu|jitsu|taekwondo|kung fu|boxing|barre|athletic|workout|strength|cycle|spin'),
        ('nails', 'Nails, lashes & skin', r'nail|lash|brow|skin|esthetic|facial|wax|aesthetic|botox|medspa|med spa|laser|tan(ning)?\b|glow|makeup|permanent makeup|microblad|tattoo|piercing'),
        ('spa', 'Day spas', r'spa\b|day spa|float|sauna|bath'),
        ('hair', 'Hair salons & barbers', r'salon|hair|barber|stylist|beauty|cut|mane|curl|shear|blowout|color'),
        ('holistic', 'Holistic & natural health', r'therapies|holistic|naturopath|herbal|reiki|healing|energy|wellness|ayurved|homeopath|nutrition|integrative|functional|meditation|sound bath|aroma|perfume|essential oil|cbd'),
    ],
    'shopping': [
        ('antiques', 'Antiques & vintage', r'antique|vintage|collectib|relic|old\b|olde|retro|primitive|estate sale'),
        ('thrift', 'Thrift & consignment', r'thrift|consign|resale|second ?hand|hospice shop|lost and found|treasure|swap|goodwill|savers'),
        ('clothing', 'Clothing & boutiques', r'couture|pretty|groovy|thread|jute|boutique|cloth|apparel|fashion|wear|dress|shoe|boot|western wear|threads|closet|mine\b(?=.*cloth)'),
        ('jewelry', 'Jewelry & gems', r'jewel|gem|gold buyer|rock shop|mineral|crystal|bead'),
        ('gifts', 'Gifts, home decor & art', r'gift|decor|home (accent|goods)|candle|soap|card|import|gallery|art|craft|quilt|yarn|fabric|sew|pottery|stained glass|handmade|design|studio|frame|whirl|garden art'),
        ('books', 'Books, toys & hobbies', r'book|toy|game|hobby|comic|puzzle|music|record|guitar|instrument|doll|model|kite'),
        ('outdoor', 'Outdoor, sporting & guns', r'fly (co|shop)|prospect|adventure|optics|outdoor|fish|tackle|bait|bike|cycle|ski|snowboard|gun|firearm|ammo|archery|hunt|survival|outfit|camping|kayak|paddle|marine|boat'),
        ('hardware', 'Hardware, feed & farm supply', r'wilco|farm store|abc supply|saw shop|saw & mower|mower|blacksmith|wood\b|woods\b|hardware|lumber|feed|farm supply|ranch supply|tractor|ace\b|true value|building supply|tool|saddle|tack\b|nursery|garden center|plant|seed|landscape supply|irrigation supply'),
        ('furniture', 'Furniture & mattresses', r'furniture|mattress|sofa|bedding|rug'),
        ('smoke', 'Smoke shops & cannabis', r'smoke|tobacco|cigar|cigarette|vape|cannabis|dispensar|hemp|420|glass house'),
        ('electronics', 'Electronics & appliances', r'electronic|appliance|computer|phone|wireless|tv\b|radio shack|camera'),
        ('general', 'General & department stores', r'kohl|t\.?j\.? ?maxx|big lots|ross\b|marshalls|walmart|target\b|tractor supply|gnc\b|sally beauty|general store|store\b|mart\b|emporium|trading|hub\b|supply co|mercantile|trading post|variety|market\b|five and dime|dollar|plaza|outpost|country store|shopping center|merchant'),
    ],
    'dining': [
        ('coffee', 'Coffee & tea', r'coffee|espresso|cafe(?!teria)|café|roast|tea\b|teas\b|tea (house|room)|java|brew(?!ery|ing co)|latte|bean'),
        ('bakery', 'Bakeries & sweets', r'bak(e|ery|ing)|donut|doughnut|pastr|dessert|sweet|candy|chocolate|fudge|ice cream|creamery|gelato|frozen yogurt|yogurt|cupcake|pie\b|pies\b|cookie|cake|confection|scoop|shave ice'),
        ('pizza', 'Pizza', r'pizz'),
        ('mexican', 'Mexican', r'mexican|taco|taqueri|burrito|cantina|cocina|el\b|la\b|los\b|las\b|tortill|mariscos|carnitas|tequila|salsa|azteca|jalisco|michoacan'),
        ('asian', 'Asian & international', r'thai|chinese|china|sushi|japan|teriyaki|pho\b|viet|india|curry|asian|wok|dragon|panda|hunan|szechuan|mandarin|korean|bbq house|ramen|hibachi|mediterr|greek|gyro|kebab|falafel|euro|german|french|bistro|crepe'),
        ('italian', 'Italian', r'italian|trattoria|ristorante|pasta|osteria|cucina|bella|mangia'),
        ('bbq', 'BBQ & steakhouses', r'bbq|barbecue|bar-b|smokehouse|smoke house|steak|grill house|chop house|rib\b|ribs\b|brisket|tri[- ]tip'),
        ('deli', 'Delis & sandwiches', r'deli\b|delicatessen|sandwich|sub\b|subs\b|hoagie|wrap|bagel|panini'),
        ('burgers', 'Burgers & casual', r'burger|drive[- ]in|freez|fries|hot dog|wings|chicken|frost|dog house|shake|diner|snack|fast|grub|kitchen|eatery|grill|grille|take ?out'),
        ('breakfast', 'Breakfast & brunch', r'breakfast|brunch|pancake|waffle|egg|morning|sunrise|griddle'),
        ('american', 'American & fine dining', r'restaurant|dining|bistro|tavern|house|inn\b|room|table|cuisine|farm[- ]to[- ]table|supper|chophouse|steakhouse|saloon|pub|hotel'),
    ],
    'lodging': [
        ('camping', 'Camping & RV parks', r'camp|\brv\b|r\.v\.|trailer|campground|glamping|tent|mobile home|koa\b|park(?= )|resort(?=.*rv)'),
        ('bnb', 'B&Bs & inns', r'b ?& ?b|bed (and|&) breakfast|\binn\b|guest ?house|manor|mansion|victorian'),
        ('hotel', 'Hotels & motels', r'hotel|motel|lodge(?! no)|motor|suites|best western|holiday inn|days inn|super 8|comfort|quality inn|travelodge|national 9|rodeway|econo'),
        ('resort', 'Resorts & retreats', r'resort|retreat|ranch|spa\b|casino|conference|center'),
        ('rental', 'Vacation rentals & cabins', r'cabin|cottage|vacation|rental|home|house|chalet|getaway|hideaway|airbnb|vrbo|bungalow|loft|suite|stay|nest|haven|properties|property management|lake|river|creek|pines?\b|mountain|view'),
    ],
    'attractions': [
        ('caves', 'Caves & gold mines', r'cave|cavern|mine\b|mining|gold (pan|prospect|discovery)|panning|kennedy gold'),
        ('museums', 'Museums & history', r'museum|histor|heritage|monument|cemetery|jail|foundry|depot|railroad|railtown|mansion|chapel|landmark|chew kee|state historic|interpretive|archive'),
        ('arts', 'Art galleries & studios', r'gallery|galleries|art\b|arts\b|artist|studio|pottery|ceramic|sculpt|glass|paint|photograph|craft|guild|mural|print'),
        ('theater', 'Theater, music & shows', r'theat|playhouse|stage|music|concert|symphon|orchestra|opera|performing|band|choir|chorus|cinema|movie|film|comedy|amphitheat|repertory|players|show'),
        ('golf', 'Golf', r'golf|country club|disc golf'),
        ('water', 'Lakes, rivers & boating', r'lake|river|marina|boat|kayak|raft|paddle|canoe|swim|beach|reservoir|water ?park|fishing|whitewater'),
        ('parks', 'Parks, trails & nature', r'park|trail|preserve|forest|grove|garden|arboret|nature|wildlife|sanctuary|state park|big trees|open space|botanic|wilderness|recreation area|campus'),
        ('ranch', 'Horseback & ranch fun', r'horse|equestr|stable|ranch|riding|trail ride|farm|petting|llama|alpaca|pumpkin|corn maze|u-pick|orchard'),
        ('winter', 'Skiing & snow', r'ski|snow|sled|bear valley|dodge ridge|winter'),
        ('family', 'Family fun & games', r'bowl|lanes|arcade|escape|laser|axe|mini golf|miniature|skate|trampoline|bounce|fun|play|game|kids|children|zoo|aquarium|race|speedway|go[- ]kart|paintball|airsoft|shooting|gun club|range|zip|ropes|adventure|climb'),
        ('casino', 'Casinos', r'casino|gaming|bingo'),
        ('tours', 'Tours & guides', r'tour|guide|excursion|expedition|safari|walking|ghost|outfitter|charter|flight|aviation|balloon|helicopter'),
        ('classes', 'Classes & lessons', r'lesson|class|academy|school|dance|instruct|learn|workshop|camp\b|tutor'),
        ('sports', 'Sports & recreation centers', r'sport|athletic|field|stadium|arena|rodeo|fair ?grounds|club|recreation|gym|pool|aquatic|rink|court|league'),
    ],
    'drinks': [
        ('brewery', 'Breweries & taprooms', r'brew|tap ?room|tap ?house|taps\b|beer|ale ?house|ales\b|hops|cider|mead|kombucha'),
        ('distillery', 'Distilleries', r'distill|spirits|whiskey|whisky|vodka|moonshine'),
        ('wine', 'Wine bars', r'wine bar|wine lounge|vino|cellar'),
        ('saloon', 'Saloons & pubs', r'saloon|pub\b|tavern|irish|public house|ale house|inn\b|hotel'),
        ('bars', 'Bars & lounges', r'\bbar\b|bars\b|lounge|cocktail|club|tiki|sports bar|nightclub|speakeasy|dive|cantina|room'),
    ],
    'wine': [
        ('tasting', 'Tasting rooms', r'tasting room|tasting|main st|downtown|wine bar|wine shop|wine store|wine merchant|bottle shop|wine (and|&) (beer|spirits|cheese)'),
        ('tours', 'Wine tours', r'tour|limo|shuttle|transport|trolley|bus\b'),
        ('vineyard', 'Wineries & vineyards', r'winer|vineyard|vine|wines?\b|estate|cellars?|vintner|ranch|family|crush|grape'),
    ],
    'food': [
        ('liquor', 'Liquor & bottle shops', r'liquor|spirits|bottle shop|beverage|wine (and|&) spirits|beer (and|&) wine'),
        ('grocery', 'Grocery & markets', r'grocer|market|supermarket|food(s)? (co|store|center)|save mart|raley|safeway|grocery outlet|mart\b|mercantile|food 4 less|sprouts|natural food|co-?op'),
        ('meat', 'Butchers & meat', r'meat|butcher|beef|pork|lamb|sausage|jerky|smokehouse|game processing|poultry'),
        ('farm', 'Farms, ranches & farm stands', r'farm|ranch|orchard|produce|fruit|apple|berr|vegetable|egg|cattle|dairy|goat|honey|bee|apiar|lavender|olive|nut|walnut|almond|garden|acres|grow|harvest|csa|pumpkin|christmas tree|flower|mushroom|cherry|peach|pear|citrus|homestead'),
        ('makers', 'Local makers & specialty food', r'cheese|jam|jelly|preserve|sauce|salsa|spice|oil|vinegar|chocolate|candy|bakery|bread|kitchen|pantry|gourmet|specialty|provisions|tamale|tortill|pasta|coffee|roast|tea|kombucha|catering|cannery|mill'),
    ],
    'realestate': [
        ('title', 'Title & escrow', r'title|escrow'),
        ('mortgage', 'Mortgages & lending', r'mortgage|lending|loan|home loans|finance|bank'),
        ('pm', 'Property management', r'property management|property manag|rentals?\b|leasing|apartments?|management|hoa\b|homeowners'),
        ('appraisal', 'Appraisal & inspection', r'apprais|inspect'),
        ('land', 'Land, ranch & commercial', r'land|ranch|acreage|commercial|investment|develop|builder|homes? for sale|manufactured|mobile home'),
        ('agents', 'Agents & brokers', r'dre ?#|realt|real estate|realtor|broker|properties|homes|keller|coldwell|century 21|re/max|remax|compass|exp\b|berkshire|sotheby|agent|group|team|associates|re\b|sells|selling'),
    ],
    'auto': [
        ('towing', 'Towing & roadside', r'tow|wrecker|roadside|recovery'),
        ('body', 'Body, glass & paint', r'body|collision|paint|auto glass|windshield|dent|upholster|restoration|custom'),
        ('tires', 'Tires & wheels', r'tire|wheel|alignment|les schwab'),
        ('wash', 'Car wash & detailing', r'wash|detail|tint'),
        ('fuel', 'Gas stations & fuel', r'gas\b|fuel|chevron|shell|arco|valero|76\b|union 76|exxon|mobil|texaco|sinclair|conoco|station|propane|diesel|cardlock'),
        ('dealers', 'Dealers & sales', r'dealer|motors|auto sales|car sales|cars\b|truck sales|ford|chevrolet|chevy|dodge|ram\b|toyota|honda|nissan|subaru|gmc|buick|kia|hyundai|used|pre-owned|trailer sales|auto mall'),
        ('parts', 'Parts & supply', r'parts|napa|auto supply|carquest|salvage|wrecking|junk ?yard|pick.?n.?pull'),
        ('rv', 'RV, boat, motorcycle & small engine', r'\brv\b|r\.v\.|boat|marine|motorcycle|cycle|atv|powersports|small engine|mower|chainsaw|outdoor power|snowmobile|golf cart|trailer'),
        ('transport', 'Taxis, shuttles & transportation', r'taxi|cab\b|shuttle|limo|limousine|transit|transport|bus\b|charter|airport|driver|uber|rides?\b|trucking|freight|delivery|courier|logistics|airline|aviation|flight'),
        ('repair', 'Auto repair & service', r'jeep shop|shop\b|repair|automotive|auto\b|mechanic|garage|service|transmission|brake|muffler|exhaust|smog|lube|oil change|diesel|truck|car care|machine|engine|smog'),
    ],
    'events': [
        ('venues', 'Venues', r'venue|hall|barn|estate|manor|ranch|gardens?|chapel|ballroom|pavilion|lodge|event center|meadow|vineyard|winery|inn\b|mansion|grange|club'),
        ('catering', 'Catering & cakes', r'cater|cake|bakery|chef|kitchen|food|bbq|barbecue|taco|cuisine|cook|dessert|cookies|cupcake|bartend|mobile bar|bar service|beverage'),
        ('photo', 'Photography & video', r'photo|video|film|studio|camera|imag|drone|portrait|capture'),
        ('florist', 'Florists', r'flor|flower|bloom|petal|bouquet|blossom|rose'),
        ('rentals', 'Party & event rentals', r'rental|rent|tent|party|bounce|jump|linen|decor|chair|table|photo booth|equipment'),
        ('music', 'DJs & entertainment', r'\bdj\b|d\.j\.|entertain|music|band|sound|karaoke|magic|clown|performer|musician|singer|officiant|minister'),
        ('planning', 'Planners & beauty', r'plan|coordinat|design|wedding|bridal|bride|event|hair|makeup|beauty|dress|tux|formal'),
    ],
    'pets': [
        ('vets', 'Veterinarians', r'vet|animal hospital|animal clinic|dvm|equine (practice|medical|hospital)|animal health|vaccin'),
        ('grooming', 'Grooming', r'groom|bath|pawdicure|clip|spaw|shampoo|wash'),
        ('boarding', 'Boarding & daycare', r'board|kennel|daycare|day care|sitter|sitting|hotel|resort|camp|walker|walking|stay'),
        ('training', 'Training', r'bird dog|gun dog|train|obedien|k9|k-9|behavior|agility|academy|school'),
        ('rescue', 'Rescues & shelters', r'rescue|shelter|humane|spca|adopt|sanctuary|foster|animal services|animal control|cat|kitty|paws|save'),
        ('supplies', 'Feed & supplies', r'feed|supply|supplies|pet (store|shop|food)|food|tack|saddle|farm|ranch|barn|hay'),
        ('horses', 'Horses & livestock', r'horse|equine|equestr|stable|farrier|ranch|livestock|alpaca|llama|goat|poultry'),
    ],
    'community': [
        ('faith', 'Churches & faith', r'church|chapel|parish|ministr|faith|bible|baptist|methodist|lutheran|catholic|presbyter|episcopal|congregation|synagogue|temple|mosque|fellowship|christian|gospel|assembly of god|calvary|mission|saint|st\.? [a-z]|worship|latter-day|lds|kingdom hall|buddhist|spiritual'),
        ('clubs', 'Clubs & service organizations', r'rotary|lions?\b|kiwanis|elks|moose|eagles|odd fellows|ioof|masonic|mason|lodge|grange|vfw|legion|veteran|club|soroptimist|optimist|guild|society|sons of|native sons|daughters|e clampus|clampus|association|league of women|garden club|quilt'),
        ('education', 'Schools, libraries & learning', r'school|academy|college|universit|educat|library|learning|preschool|pre-school|montessori|charter|tutor|literacy|scholarship|4-h|ffa|scouts?\b|boy scout|girl scout'),
        ('kids', 'Child care & youth', r'extended day|child ?care|day ?care|daycare|nursery|kids|children|youth|teen|boys|girls|family resource|first 5|head start|parent|playgroup|camp'),
        ('business', 'Chambers & business groups', r'chamber|business (association|alliance|council|group)|merchants|main street|downtown|visitors|tourism|economic|development|workforce|association of realtors|board of realtors|alliance'),
        ('gov', 'Government & public services', r'county|city of|town of|district|department|agency|public|fire (district|department|protection)|sheriff|police|court|clerk|assessor|recorder|state of|federal|forest service|caltrans|cal fire|water agency|utility|veterans services|social services|health (and|&) human|government|airport|post office|attorney|elections'),
        ('health', 'Health & social services', r'assault|violence|food bank|pantry|meals|senior|shelter|housing|hospice|crisis|recovery|support|resource|care|health|clinic|counsel|services|aid|relief|habitat|hope|help|outreach|interfaith'),
        ('nonprofit', 'Nonprofits & foundations', r'foundation|fund|trust|nonprofit|non-profit|charit|council|coalition|friends of|alliance|conservancy|land trust|historical|preserv|arts|museum|society|inc\b|project|network|partnership|collective|initiative|center'),
    ],
}

# Listings filed under a catch-all category whose NAME clearly says they belong elsewhere. Strict, name-only
# patterns: (categories it can move from, pattern, new category). Anything unclear stays where it is.
RECAT = [
    (('pro', 'shopping'), r'\bod\b|o\.d\.|optometr|\bdc\b|d\.c\.|chiropract|family practice|medical (center|group|clinic)|nursing (&|and) rehab|\bdds\b|\bmd\b|m\.d\.|physical therap|counseling|lmft|\bmft\b', 'wellness'),
    (('pro',), r'\btitle\b|escrow|\bdre ?#|realty|real estate|realtor', 'realestate'),
    (('pro', 'shopping'), r'concrete|mobile welding|metalwork|window (and mini-blind )?clean|hauling|welding|underground|civil engineer|yard (&|and) garden|construction|roofing|plumbing|electric\b|landscap|tree service|septic|paving', 'home'),
    (('pro',), r'doggie|dog daycare|equestrian center|stables|bird dogs|kennel|grooming|veterinar', 'pets'),
    (('pro',), r'daycare|day care|child ?care|preschool|tutoring|extended day|crisis|family services|coalition|senior center|resource conservation|self-help center|against (sexual|domestic)|lions?\b|lion hut|youth', 'community'),
    (('pro',), r'\bevents\b|\bcmp\b', 'events'),
    (('pro',), r'integrative medicine|\bcmt\b|therapies|massage', 'wellness'),
    (('pro',), r'canine|pomeranian', 'pets'),
    (('pro',), r'^(?!.*insurance).*broker', 'realestate'),
    (('pro', 'shopping'), r'detailing|body shop|motors\b|jeep shop|auto (repair|sales)|tire\b|towing', 'auto'),
]
_R = [(set(a), re.compile(rx, re.I), b) for a, rx, b in RECAT]


def recat(cat, name):
    for frm, rx, new in _R:
        if cat in frm and rx.search(name):
            return new
    return cat


# Generic intros written by the build ("Home and trade services serving Jackson.") say nothing about the type.
GENERIC = re.compile(r"(home and trade services|professional services|health and wellness provider|local shop|local business|"
                     r"state-licensed contractor|winery and tasting room|restaurant|lodging|attraction)s? (serving|in) [A-Z][\w .'-]*?(?=[.(]|$)", re.I)

_C = {cat: [(k, lab, re.compile(r'(?<![a-z0-9])(?:' + rx + ')', re.I)) for k, lab, rx in rules] for cat, rules in T.items()}
LABELS = {cat: {k: lab for k, lab, _ in rules} for cat, rules in T.items()}
ORDER = {cat: [k for k, _, _ in rules] for cat, rules in T.items()}


# Known listings whose type the rules get wrong: exact name -> type key.
OVERRIDE = {'CoreMap Builds': 'tech'}


def subtype(cat, name, intro='', desc=''):
    rules = _C.get(cat)
    if not rules:
        return ''
    if name in OVERRIDE and OVERRIDE[name] in LABELS.get(cat, {}):
        return OVERRIDE[name]
    nm = name.lower()
    for k, _, rx in rules:
        if rx.search(nm):
            return k
    text = GENERIC.sub(' ', f'{intro} {desc}').lower()
    text = re.sub(r'cslb license #\d+', ' ', text)
    for k, _, rx in rules:
        if rx.search(text):
            return k
    return ''


def report(counties=('amador', 'calaveras', 'tuolumne')):
    import collections
    import json
    import random
    for c in counties:
        rows = json.load(open(f'build/{c}.json'))
        by = collections.defaultdict(collections.Counter)
        miss = collections.defaultdict(list)
        for r in rows:
            k = subtype(r['cat'], r['name'], r.get('intro', ''), r.get('desc', ''))
            by[r['cat']][k or '-'] += 1
            if not k:
                miss[r['cat']].append(r['name'])
        print('=====', c)
        for cat, cnt in sorted(by.items(), key=lambda x: -sum(x[1].values())):
            tot = sum(cnt.values())
            print(f'{cat:12} {tot:4}  untyped {cnt["-"]:3} ({100 * cnt["-"] // tot}%)  ' + ', '.join(f'{k}:{n}' for k, n in cnt.most_common() if k != '-'))
            if len(sys.argv) > 2 and sys.argv[2] == cat:
                random.seed(0)
                print('   untyped sample:', ' | '.join(random.sample(miss[cat], min(60, len(miss[cat])))))


if __name__ == '__main__':
    if sys.argv[1:2] == ['report']:
        report(sys.argv[3:] or ('amador', 'calaveras', 'tuolumne'))
