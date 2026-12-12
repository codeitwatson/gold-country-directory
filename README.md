# Gold Country Directory

Local business directories for **Amador**, **Calaveras** and **Tuolumne** counties, California: amadorlocal.com, calaveraslocal.com, tuolumnelocal.com. Built by CoreMap Builds.

- `data/<county>/`: what the live site reads (businesses, events, logo sprite, meta). Updated automatically.
- `site/gcd.js`, `site/gcd.css`, `site/fonts/`: the whole front end (fonts are bundled, no Google Fonts needed).
- `photos/`: area photographs from Wikimedia Commons (list in `photos/photos.json`, credits in `photos/credits.json`, shown on each About page). Add a row to photos.json and push; the "Fetch photos" Action downloads and optimizes it.
- `ghl/<county>/<page>.html`: paste-ready code for each GHL page.
- `scripts/`: scrapers and build steps. `raw/` holds scraped source data, `logos/` the downloaded logos.
- `preview/`: static multi-page preview of each site.

## Automatic refresh

| Workflow | When | What it does |
|---|---|---|
| Daily events refresh | Every day, about 5:17 am Pacific | Pulls new and changed events from Visit Amador, GoCalaveras and Visit Tuolumne County, rebuilds `data/`, commits. |
| Town chambers refresh | On demand (Actions, Refresh town chambers) | Re-scrapes only the five town chambers and business associations, then rebuilds. The monthly run also includes them. |
| Open business data refresh | On demand (Actions, Refresh open business data; choose `all` or one source) | Pulls California ABC liquor licenses, California CSLB contractor licenses, OpenStreetMap, and Google Places when the `GOOGLE_PLACES_KEY` secret is set. The monthly run also does this. Contractor listings show town and phone only (no street address), since many licenses are registered at a home. |
| Monthly full refresh | 1st of the month, about 2:43 am Pacific | Re-scrapes all eleven business sources (Amador Chamber, Sutter Creek Business & Professional Association, Visit Amador, GoCalaveras, Calaveras Chamber, Murphys Business Association, Angels Camp Business Association, Visit Tuolumne County, Tuolumne County Chamber, Sonora Chamber, Yosemite Chamber), new logos and site icons, storefront addresses from business websites, events, then the open business data above, then rebuilds and commits. |

Both can be run by hand: **Actions** tab, pick the workflow, **Run workflow**.

If a source site is down or returns too few results, the scraper keeps last month's data instead of wiping it.

## Installing in GHL

Each county is its own GHL website on its own domain:

| County | Domain | GHL webhook (sign-ups and Advertise form) |
|---|---|---|
| Amador | amadorlocal.com | set in `scripts/build_ghl.py` |
| Calaveras | calaveraslocal.com | set in `scripts/build_ghl.py` |
| Tuolumne | tuolumnelocal.com | set in `scripts/build_ghl.py` |

Each county site is set up in **site-wide mode** (live on all three domains):

- **Website > Settings > Head tracking code:** `ghl/<county>/head-tracking-code.html`
- **Website > Settings > Body tracking code:** `ghl/<county>/website-body-tracking-code.html` (loads `gcd.css` and `gcd.js` with `window.GCD_COUNTY` set)
- **Optimize JavaScript:** off (otherwise GHL lazy-loads the app script)
- **Favicon:** `site/favicons/<county>-180.png` on jsDelivr (gcd.js also adds the SVG and Apple touch icons)
- **Settings > Domains > Manage:** Default Page and 404 Page both set to Home

The website has 11 pages, each a single blank section; the app reads the URL path and draws the right page.

| Page | GHL path |
|---|---|
| Home | `/welcome` (served at `/` through the domain's Default Page) |
| Directory | `/directory` |
| Business detail | `/business` |
| Towns | `/towns` |
| Single town | `/town` |
| Categories | `/categories` |
| Single category | `/type` (GHL reserves `/category`) |
| Events | `/events` |
| About and contact | `/about` |
| Newsletter | `/newsletter` |
| Advertise | `/advertise` |

To rebuild a county site: clone an existing county website to the subaccount (Websites > row menu > Clone), then change the name, domain, path, favicon and both tracking codes, turn off Optimize JavaScript, and set the domain's Default Page.

After pushing changes to `site/`, purge jsDelivr so the live sites pick them up: open `https://purge.jsdelivr.net/gh/codeitwatson/gold-country-directory@main/site/gcd.js` (and `gcd.css`).

Detail pages use `?id=` in the URL, for example `amadorlocal.com/business?id=cooper-vineyards` or `tuolumnelocal.com/town?id=sonora`.

**The three sites link to each other** (Gold Country Local): a county switcher next to the logo, "Cross the county line" cards on the home and Towns pages, a footer column, "Also happening next door" on the Events page, and the weekly email footer. The domains live in `net` near the top of `site/gcd.js`.

## Hosting, search and AI visibility

The repo is served by GitHub Pages at **https://goldcountrylocal.com** (DNS in Cloudflare: four A records to 185.199.108-111.153 and a `www` CNAME to codeitwatson.github.io, all "DNS only"). That one host serves:

- the hub site (`index.html`, `privacy/`, `404.html`), built from live data by `scripts/build_master.py`
- the county app (`site/gcd.js`, `site/gcd.css`, fonts, favicons) and photos, loaded by each GHL site's body tracking code
- `sitemaps/<county>.xml` and `llms/<county>.txt`, built by `scripts/build_seo.py`

jsDelivr is no longer used: it refuses repos over 50 MB, which left visitors on stale files.

On every page `gcd.js` sets the title, meta description, canonical URL, Open Graph and Twitter tags, and one JSON-LD graph (WebSite with search, Organization, the county, breadcrumbs, LocalBusiness subtypes with opening hours, ItemLists for towns and categories, Events, and the home page FAQ).

In each GHL website, paste:
- `ghl/<county>/head-tracking-code.html` into Settings > Head tracking code
- `ghl/<county>/website-body-tracking-code.html` into Settings > Body tracking code
- `ghl/<county>/robots.txt` and `ghl/<county>/llms.txt` into the domain's robots.txt and llms.txt settings

Privacy: the sites use no advertising or cross-site cookies, so there is no cookie banner. The notice at goldcountrylocal.com/privacy/ covers all four sites.

## Adding events by hand

`events.csv` holds events that aren't on the county tourism calendars (a bar's karaoke night, a Chamber newsletter event). One row per event; for something weekly, put the first date in `date` and `weekly` in `repeat` (optional `until`). The daily run adds these to the calendar, and one-off rows drop off once they pass. To apply an edit right away without scraping, run `python scripts/extra_events.py` and rebuild.

Casino events (Jackson Rancheria, Acorn Ridge, Black Oak, Chicken Ranch) are read from the casinos' own pages every morning by `scripts/extra_events.py`.

Community calendars are listed in `event_sources.csv` and read the same way every morning: wineries, theaters, churches, nonprofits, the Ledger Dispatch community calendar and the myMotherLode.com community calendar. Supported feeds: The Events Calendar (WordPress), iCal, schema.org event markup, Squarespace event pages, and the Ledger's calendar page (one page per day; it rate-limits rapid requests). Each event lands in the county whose town list matches its location; events elsewhere are dropped, and so are government and board meetings, support-group meetings, members-only wine club events, closures and canceled events. When the same event is on two calendars on the same day, the county tourism listing wins.

Rows with type `watch` are sources that can't be read automatically (Facebook-only, members-only, sites that block automated readers or show a bot check). They're the list to check by hand; add what you find to `events.csv`. To add a source, add a row; `python scripts/scan_event_sources.py` (run it on GitHub Actions) scans every directory website for readable calendars.

**Event submissions.** The Events page on each county site has an "Add your event" form. It posts to the county's GHL webhook with `type=event`; the GHL workflow tags the contact `event submission` and emails Mindy the details ("Event submission: ..."). A scheduled job reads those emails each evening, checks each event is real, and adds it to `events.csv`. Harrah's Northern California blocks automated reads, so its monthly Louie's lineup goes in `events.csv` by hand. Calaveras County has no casino.

## Facebook and Instagram

`scripts/socials.py` reads each business's own homepage for its Facebook and Instagram links (monthly, or run the "Find Facebook and Instagram" workflow). Handles that appear on several unrelated sites belong to a web designer or platform and are dropped. A listing whose only website is a Facebook or Instagram page shows it as that link instead. Corrections go in `listings.csv`.

## Adding businesses by hand

Some small businesses (often home-based services) have no public listing anywhere: not a chamber, not a state license list, not Google. Add these to `listings.csv` in the repo (GitHub: open the file, click the pencil, add a row, Commit changes). Columns: name, town, category, phone, website, email, address, description. Category is one of: wine, dining, drinks, lodging, shopping, food, attractions, wellness, home, auto, realestate, pro, events, pets, community. The listing appears after the next refresh (or run any workflow).

`lookups.txt` is different: a name and town that Google does have, but the area searches missed. Each line costs one Google search a month.


Rows in `listings.csv` also work as corrections: when a business sends updated details, add a row with the same name as the existing listing and the new category, email, website, phone or description. Those values replace what the public sources say. Optional columns: `aka` (the old name, to rename a listing), `facebook` and `instagram` (a handle like `@name` or a full link) and `counties` (for example `amador, calaveras, tuolumne`) for a business that serves counties beyond its home town; it is listed countywide there, without the street address.

## Running the build locally

```
pip install requests beautifulsoup4 pillow
PYTHONPATH=scripts python scripts/scrape.py events      # or: businesses, icons, enrich
PYTHONPATH=scripts python scripts/build_data.py
PYTHONPATH=scripts python scripts/build_public.py
PYTHONPATH=scripts python scripts/build_preview.py
python scripts/build_ghl.py
```

Contact: mindy@goldcountrylocal.com (each county site uses mindy@amadorlocal.com, mindy@calaveraslocal.com or mindy@tuolumnelocal.com)

## Weekly newsletter (Business Spotlight + events)

Every morning the daily refresh rebuilds this week's issue for each county:

- `newsletter/amador/latest.html` and `newsletter/calaveras/latest.html`: the email, ready to paste. From Saturday on it already shows the next week, so on Monday morning `latest.html` is that Monday's issue.
- `data/<county>/spotlight.json`: the spotlight history the website shows on the Newsletter page.

**Choosing the spotlight business.** By default one is picked automatically: it needs a logo, a real description and a phone or website, and no business repeats until everyone eligible has had a turn. To choose one yourself (for example a business that applied), edit `newsletter/picks.json`:

```json
{"amador": {"2026-12-14": {"id": "cooper-vineyards", "note": "A short line you wrote about them"}}, "calaveras": {}}
```

The date is the Monday of the issue. The `id` is the end of the business page link (`?id=cooper-vineyards`).

**Sending it from GHL each Monday**

1. Open `newsletter/<county>/latest.html` on GitHub, click **Raw**, and copy everything.
2. In GHL go to Marketing, Emails, Campaigns, New, and choose **Custom HTML** (or the HTML block in the builder). Paste.
3. Send to contacts tagged `newsletter-amador` (or `newsletter-calaveras`). GHL adds its own unsubscribe footer.

**Collecting sign-ups in GHL (one-time set-up)**

1. In GHL, Automation, create a workflow with the trigger **Inbound Webhook**. Copy the webhook URL it shows.
2. Send one test sign-up from the site after step 3 so GHL can map the fields: `email`, `first_name`, `county`, `type` (`newsletter` or `advertise`), plus `business`, `phone`, `website`, `interest`, `message` from the Advertise form.
3. The three webhook URLs are already in `HOOK` at the top of `scripts/build_ghl.py`, and the code blocks in `ghl/` include them. If a URL changes, update it there and run `python scripts/build_ghl.py`.
4. Workflow actions: **Create or Update Contact** (email, first name), then **If/Else** on `type`:
   - newsletter: add tags `newsletter` and `newsletter-amador` or `newsletter-calaveras` (branch on `county`).
   - advertise: add tag `advertiser`, create an Opportunity or a Task, and send yourself an internal notification with the message.

Until the webhook is set, the sign-up and Advertise forms open the visitor's email app addressed to the county address (mindy@amadorlocal.com and so on), so nothing is lost.



Links inside the email point to amadorlocal.com, calaveraslocal.com and tuolumnelocal.com (set in `COUNTY` at the top of `scripts/build_newsletter.py`).

## "Your listing is live" email

`scripts/build_email.py` makes the branded email sent to business owners after their form request is added. `python scripts/build_email.py headers` renders the banners in `email/` (rerun only if the look changes). `python scripts/build_email.py make --county amador --kind new --id <business id> --first <first name>` writes `email/out/<id>.html` and `.txt` (not committed). Gmail removes linked images, so the banner `email/header-<county>-<kind>.jpg` is sent as an inline attachment, referenced in the HTML as `cid:att0`.

## Proofreading

Every business description and event passes through `scripts/textfix.py` when the public data is built. It adds missing spaces ("Sacramento.At the" becomes "Sacramento. At the"), splits words glued together by lost line breaks, removes sentences the source cut off mid-word, strips stray web and email addresses from sentences, fixes a business's misspelled name in its own description ("Ok Ridge Inn" becomes "Oak Ridge Inn"), and drops a description that was copied onto unrelated businesses. To fix any other typo for good, add a line `wrong,right` to `typos.csv`; it applies everywhere on the next refresh.
