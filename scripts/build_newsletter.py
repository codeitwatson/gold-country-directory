"""Weekly newsletter: one Business Spotlight plus this week's and this month's events, per county.

Writes
  data/<county>/spotlight.json   every spotlight so far, newest first (the website reads this)
  newsletter/<county>/latest.html          email-ready HTML for the current week (paste into a GHL email, Custom HTML)
  newsletter/<county>/<monday>.html        the same, kept as an archive

Choosing the spotlight
  To pick the business yourself, add an entry to newsletter/picks.json:
    {"amador": {"2026-12-14": {"id": "cooper-vineyards", "note": "Optional sentence you wrote yourself"}}}
  The key is the Monday the issue covers. Otherwise a business is chosen automatically: it must have a logo,
  a real description and a way to reach it, and it is never repeated until every eligible business has had a turn."""
import json, os, re, html, hashlib, datetime as dt

COUNTY = {
    'amador': {'name': 'Amador County', 'brand': 'Amador Local', 'dom': '#6b1734', 'acc': '#d4a23c', 'night': '#1b0c11', 'soft': '#f6ebee',
               'site': 'https://amadorlocal.com'},
    'calaveras': {'name': 'Calaveras County', 'brand': 'Calaveras Local', 'dom': '#2f5a3c', 'acc': '#c98a4b', 'night': '#0e1913', 'soft': '#ebf1e9',
                  'site': 'https://calaveraslocal.com'},
    'tuolumne': {'name': 'Tuolumne County', 'brand': 'Tuolumne Local', 'dom': '#24506e', 'acc': '#d97b54', 'night': '#0c1620', 'soft': '#e8eff4',
                 'site': 'https://tuolumnelocal.com'},
}
CATN = {'wine': 'Winery & Tasting Room', 'dining': 'Restaurant & Cafe', 'lodging': 'Lodging', 'shopping': 'Shopping', 'attractions': 'Attraction',
        'drinks': 'Brewery & Bar', 'food': 'Specialty Food', 'wellness': 'Health & Wellness', 'home': 'Home & Trade Services',
        'pro': 'Professional Services', 'realestate': 'Real Estate', 'auto': 'Auto & Transportation', 'events': 'Events & Weddings',
        'pets': 'Pets & Animals', 'community': 'Community & Nonprofit'}
PRIORITY = {'wine', 'dining', 'lodging', 'shopping', 'attractions', 'drinks', 'food', 'events', 'wellness', 'pets'}
RAW_LOGO = 'https://cdn.jsdelivr.net/gh/codeitwatson/gold-country-directory@main/'
e = lambda s: html.escape(str(s or ''), quote=True)

def monday(d): return d - dt.timedelta(days=d.weekday())

NOTBIZ = re.compile(r'fair|faire|festival|jubilee|show\b|parade|derby|rodeo|association|chamber|committee|council|district|club\b', re.I)
def eligible(r, need_logo=True):
    return not NOTBIZ.search(r['name']) and (r.get('logo') is not None or not need_logo) and len(r.get('about') or r.get('intro') or '') >= 160 and (r.get('phone') or r.get('website')) and r['town'] != 'Countywide'

def pick(county, biz, history, week):
    picks = json.load(open('newsletter/picks.json')) if os.path.exists('newsletter/picks.json') else {}
    manual = picks.get(county, {}).get(week)
    byid = {r['id']: r for r in biz}
    if manual and manual.get('id') in byid: return byid[manual['id']], manual.get('note', ''), 'chosen'
    used = {h['id'] for h in history}
    pool = [r for r in biz if eligible(r)] or [r for r in biz if eligible(r, False)]
    fresh = [r for r in pool if r['id'] not in used] or pool
    fresh.sort(key=lambda r: (r['cat'] not in PRIORITY, hashlib.md5((week + r['id']).encode()).hexdigest()))
    return fresh[0], '', 'auto'

def week_events(events, start, end):
    s, en = start.isoformat(), end.isoformat()
    return sorted([x for x in events if x['date'] <= en and (x.get('end') or x['date']) >= s], key=lambda x: (x['date'], x['title']))

def fmt_day(x, start):
    d = max(dt.date.fromisoformat(x['date']), start)
    return d.strftime('%a %b ') + str(d.day)

def email_html(c, r, note, wk, mon, sun, this_week, later):
    C = COUNTY[c]
    about = re.sub(r'([a-z])\.(?=[A-Z])', r'\1. ', (r.get('about') or r.get('intro') or '').strip())
    if len(about) > 520: about = about[:520].rsplit(' ', 1)[0] + '...'
    logo_note = ''
    rows = lambda evs: ''.join(f'''<tr><td style="padding:12px 0;border-bottom:1px solid #eee;vertical-align:top;width:92px;font:600 12px Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:{C['dom']}">{e(fmt_day(x, mon))}</td>
      <td style="padding:12px 0;border-bottom:1px solid #eee;vertical-align:top"><a href="{e(x.get('url') or C['site'] + '/events')}" style="font:700 16px Georgia,serif;color:#17120f;text-decoration:none">{e(x['title'])}</a>
      <div style="font:13px Arial,sans-serif;color:#7a716b;margin-top:3px">{e(' · '.join(v for v in [x.get('time'), x.get('venue'), x.get('town')] if v and v != 'See details'))}</div></td></tr>''' for x in evs)
    contact = ' &nbsp;·&nbsp; '.join(v for v in [
        f'<a href="tel:+1{"".join(ch for ch in r["phone"] if ch.isdigit())}" style="color:{C["dom"]}">{e(r["phone"])}</a>' if r.get('phone') else '',
        f'<a href="{e(r["website"])}" style="color:{C["dom"]}">Website</a>' if r.get('website') else '',
        e(r.get('address') or r['town'])] if v)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(C['brand'])} Weekly, {e(mon.strftime('%B %-d'))}</title></head>
<body style="margin:0;background:#f2eee6"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f2eee6"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;border-radius:14px;overflow:hidden">
<tr><td style="background:{C['night']};padding:34px 36px 30px;color:#fff">
  <div style="font:italic 30px Georgia,serif;color:#fff">{e(C['brand'].split()[0])} <span style="font:600 11px Arial,sans-serif;letter-spacing:.3em;color:{C['acc']}">LOCAL WEEKLY</span></div>
  <div style="font:13px Arial,sans-serif;color:rgba(255,255,255,.7);margin-top:10px">Week of {e(mon.strftime('%B %-d'))} to {e(sun.strftime('%B %-d, %Y'))}</div></td></tr>
<tr><td style="padding:34px 36px 8px">
  <div style="font:600 11px Arial,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:{C['dom']}">Business Spotlight</div>
  <h1 style="font:400 34px/1.1 Georgia,serif;color:#17120f;margin:12px 0 6px">{e(r['name'])}</h1>
  <div style="font:13px Arial,sans-serif;color:#7a716b">{e(CATN.get(r['cat'], ''))} &nbsp;·&nbsp; {e(r['town'])}</div>
  {f'<p style="font:italic 18px/1.5 Georgia,serif;color:#17120f;margin:18px 0 0">{e(note)}</p>' if note else ''}
  <p style="font:16px/1.65 Arial,sans-serif;color:#4d4540;margin:16px 0">{e(about)}</p>
  <div style="font:14px Arial,sans-serif;color:#4d4540;margin:0 0 20px">{contact}</div>
  <a href="{e(C['site'])}/business?id={e(r['id'])}" style="display:inline-block;background:{C['dom']};color:#fff;font:700 14px Arial,sans-serif;padding:13px 22px;border-radius:99px;text-decoration:none">See their full listing</a>
</td></tr>
<tr><td style="padding:30px 36px 6px"><div style="height:1px;background:#eee"></div>
  <div style="font:600 11px Arial,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:{C['dom']};margin-top:30px">This week</div>
  <h2 style="font:400 28px Georgia,serif;color:#17120f;margin:10px 0 6px">{len(this_week)} things to do</h2>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows(this_week) or '<tr><td style="font:14px Arial,sans-serif;color:#7a716b;padding:12px 0">A quiet week. Check the calendar for what is coming up.</td></tr>'}</table></td></tr>
{f"""<tr><td style="padding:26px 36px 6px"><div style="font:600 11px Arial,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:{C['dom']}">Later this month</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows(later)}</table></td></tr>""" if later else ''}
<tr><td style="padding:26px 36px 36px" align="center"><a href="{e(C['site'])}/events" style="display:inline-block;border:1px solid #17120f;color:#17120f;font:700 13px Arial,sans-serif;letter-spacing:.06em;padding:12px 22px;border-radius:99px;text-decoration:none">FULL EVENTS CALENDAR</a></td></tr>
<tr><td style="background:{C['soft']};padding:22px 36px;font:13px/1.6 Arial,sans-serif;color:#4d4540">Own a business in {e(C['name'])}? <a href="{e(C['site'])}/advertise" style="color:{C['dom']};font-weight:700">Get your business featured</a>. Spotlights are free while we grow.</td></tr>
<tr><td style="padding:18px 36px 0;font:13px/1.6 Arial,sans-serif;color:#4d4540">Next door: {' &nbsp;·&nbsp; '.join(f'<a href="{e(COUNTY[k]["site"])}" style="color:{C["dom"]};font-weight:700">{e(COUNTY[k]["brand"])}</a>' for k in COUNTY if k != c)}</td></tr>
<tr><td style="padding:20px 36px 28px;font:12px/1.6 Arial,sans-serif;color:#857b74">You are receiving this because you signed up at {e(C['brand'])}. Event details come from each organizer's public listing; please confirm before you go. You can unsubscribe at any time with the link below.</td></tr>
</table></td></tr></table></body></html>'''

def build(today=None):
    today = today or dt.date.today()
    mon = monday(today) if today.weekday() < 5 else monday(today) + dt.timedelta(days=7)  # from Saturday on, prepare next week's issue
    sun = mon + dt.timedelta(days=6)
    wk = mon.isoformat()
    for c in COUNTY:
        biz = json.load(open(f'data/{c}/businesses.json'))
        events = json.load(open(f'data/{c}/events.json'))
        sp_path = f'data/{c}/spotlight.json'
        history = json.load(open(sp_path)) if os.path.exists(sp_path) else []
        cur = next((h for h in history if h['week'] == wk), None)
        r, note, how = pick(c, biz, [h for h in history if h['week'] != wk], wk)
        if cur and cur.get('how') == 'chosen' and how == 'auto':
            r = next((b for b in biz if b['id'] == cur['id']), r); note, how = cur.get('note', ''), 'chosen'
        entry = {'week': wk, 'id': r['id'], 'note': note, 'how': how}
        history = [entry] + [h for h in history if h['week'] != wk]
        history.sort(key=lambda h: h['week'], reverse=True)
        json.dump(history, open(sp_path, 'w'), ensure_ascii=False, indent=1)
        this_week = week_events(events, mon, sun)
        month_end = (mon.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        if month_end <= sun: month_end = (month_end + dt.timedelta(days=1) + dt.timedelta(days=31)).replace(day=1) - dt.timedelta(days=1)
        later = [x for x in week_events(events, sun + dt.timedelta(days=1), month_end) if x['date'] > sun.isoformat()][:12]
        os.makedirs(f'newsletter/{c}', exist_ok=True)
        out = email_html(c, r, note, wk, mon, sun, this_week, later)
        open(f'newsletter/{c}/latest.html', 'w').write(out)
        open(f'newsletter/{c}/{wk}.html', 'w').write(out)
        print(c, wk, r['name'], how, len(this_week), 'this week,', len(later), 'later')

if __name__ == '__main__':
    build()
