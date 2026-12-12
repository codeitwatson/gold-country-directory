"""One-off probe round 2 for news, chamber and city calendars. Prints status codes and what the pages contain. Changes nothing."""
import re, requests, datetime
BOT = {'User-Agent': 'GoldCountryDirectoryBot/1.0 (+https://goldcountrylocal.com)'}
today = datetime.date.today(); d2 = today + datetime.timedelta(days=60)
urls = [
 'https://www.ledger.news/calendar/', 'https://www.ledger.news/local-events/', f'https://www.ledger.news/calendar/search/?l=100&unrolled=1&s=start_time&sd=asc&d1={today}&d2={d2}&f=html',
 'https://www.ledger.news/search/?f=rss&t=event&l=50', 'https://www.ledger.news/local-events/?f=rss', f'https://www.ledger.news/calendar/search/?l=50&d1={today}&d2={d2}&f=rss',
 'https://www.uniondemocrat.com/calendar/', 'https://www.uniondemocrat.com/search/?f=rss&t=event&l=50', 'https://www.calaverasenterprise.com/events/', 'https://www.calaverasenterprise.com/search/?f=rss&t=event&l=50',
 'https://directory.myione.com/calendar', 'https://directory.myione.com/events', 'https://business.amadorchamber.com/events', 'https://amadorchamber.com/events/',
 'https://www.ci.jackson.ca.us/events/index.php', 'https://www.eventbrite.com/d/ca--ione/all-events/', 'https://www.eventbrite.com/d/ca--sonora/all-events/',
 'https://www.calaverasenterprise.com/events/?ical=1', 'https://www.calaverasenterprise.com/wp-json/tribe/events/v1/events?per_page=3']
for u in urls:
    try:
        r = requests.get(u, headers=BOT, timeout=25)
    except Exception as e:
        print('ERR', u, type(e).__name__); continue
    t = r.text
    gen = re.findall(r'<meta name="generator" content="([^"]+)"', t)[:2]
    ev = re.findall(r'href="([^"]*/(?:local-events|calendar|events?)/[^"]+?(?:event_[0-9a-f-]+\.html|/[a-z0-9-]{6,}/?))"', t)
    ld = t.count('"@type":"Event"') + t.count('"@type": "Event"')
    ics = sorted(set(re.findall(r'href="([^"]*(?:\.ics|ical|icalendar|webcal)[^"]*)"', t, re.I)))[:4]
    print(f'{r.status_code} {len(t)//1024}KB {u}\n    gen={gen} ld={ld} items={len(set(ev))} ics={ics} ctype={r.headers.get("content-type","")[:30]}')
    for x in list(dict.fromkeys(ev))[:4]:
        print('      ', x[:120])
    if 'rss' in u and r.status_code == 200:
        print('      ', re.findall(r'<title>(.*?)</title>', t)[:5])
    if r.status_code != 200:
        print('      body:', re.sub(r'\s+', ' ', t[:200]))
