# Gold Country Directory

Local business directories for **Amador County** and **Calaveras County**, California. Built by CoreMap Builds.

- `data/<county>/`: what the live site reads (businesses, events, logo sprite, meta). Updated automatically.
- `site/gcd.js`, `site/gcd.css`, `site/fonts/`: the whole front end (fonts are bundled, no Google Fonts needed).
- `photos/`: area photographs from Wikimedia Commons (list in `photos/photos.json`, credits in `photos/credits.json`, shown on each About page). Add a row to photos.json and push; the "Fetch photos" Action downloads and optimizes it.
- `ghl/<county>/<page>.html`: paste-ready code for each GHL page.
- `scripts/`: scrapers and build steps. `raw/` holds scraped source data, `logos/` the downloaded logos.
- `preview/`: static multi-page preview of each site.

## Automatic refresh

| Workflow | When | What it does |
|---|---|---|
| Daily events refresh | Every day, about 5:17 am Pacific | Pulls new and changed events from Visit Amador and GoCalaveras, rebuilds `data/`, commits. |
| Monthly full refresh | 1st of the month, about 2:43 am Pacific | Re-scrapes all four business sources (Amador Chamber, Visit Amador, GoCalaveras, Calaveras Chamber), new logos and site icons, storefront addresses from business websites, events, then rebuilds and commits. |

Both can be run by hand: **Actions** tab, pick the workflow, **Run workflow**.

If a source site is down or returns too few results, the scraper keeps last month's data instead of wiping it.

## Installing in GHL

Make 9 pages per county in your GHL website. Default slugs (change them in `scripts/build_ghl.py` and rerun it if yours differ):

| Page | Amador slug | Calaveras slug |
|---|---|---|
| Home | `/amador` | `/calaveras` |
| Directory (search and filters) | `/amador-directory` | `/calaveras-directory` |
| Business detail | `/amador-business` | `/calaveras-business` |
| Towns | `/amador-towns` | `/calaveras-towns` |
| Single town | `/amador-town` | `/calaveras-town` |
| Categories | `/amador-categories` | `/calaveras-categories` |
| Single category | `/amador-category` | `/calaveras-category` |
| Events | `/amador-events` | `/calaveras-events` |
| About and contact | `/amador-about` | `/calaveras-about` |

On each page:

1. Remove GHL's default header and footer sections (the directory draws its own header, footer and navigation).
2. Add one full-width section with one row and one column, set padding to 0.
3. Add a **Custom JS/HTML** (code) element and paste the matching file from `ghl/<county>/<page>.html`.
4. Set the page title and SEO description in GHL page settings.

Detail pages use `?id=` in the URL, for example `/amador-business?id=andis-bakery` or `/amador-town?id=sutter-creek`. GHL passes these through untouched.

## Running the build locally

```
pip install requests beautifulsoup4 pillow
PYTHONPATH=scripts python scripts/scrape.py events      # or: businesses, icons, enrich
PYTHONPATH=scripts python scripts/build_data.py
PYTHONPATH=scripts python scripts/build_public.py
PYTHONPATH=scripts python scripts/build_preview.py
python scripts/build_ghl.py
```

Contact: mindy@coremapbuilds.com
