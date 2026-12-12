"""Branded "your listing is live" email for business owners who used the Add or update a listing form.

Two jobs:
  python scripts/build_email.py headers
      Renders the header banners email/header-<county>-<kind>.jpg (kind: new, update).
      Gmail strips linked images, so the banner is sent as an inline attachment (cid:att0).

  python scripts/build_email.py make --county amador --kind new --id <business id> --first "Ann"
      Looks the business up in data/<county>/businesses.json and writes
      email/out/<id>.html (rich version) and email/out/<id>.txt (plain text version),
      then prints the subject line and the banner path to attach.
"""
import argparse, html, json, os, re, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_og as og

ROOT = og.ROOT
OUT = os.path.join(ROOT, 'email')
W, H = 1200, 420
ADDRESS = 'CoreMap Builds · 2108 N Street, Ste N · Sacramento, CA 95816'
# HTML version: zero-width joiners stop Gmail and Apple Mail turning the street address into a blue link
ADDRESS_HTML = '<a href="https://maps.google.com/?q=2108+N+Street+Ste+N+Sacramento+CA+95816" style="color:#a99f97;text-decoration:none">CoreMap Builds &middot; 2108 N Street, Ste N &middot; Sacramento, CA 95816</a>'

C = {
    'amador': {'name': 'Amador', 'brand': 'Amador Local', 'domain': 'amadorlocal.com', 'dom': '#6b1734', 'acc': '#d4a23c', 'soft': '#f6ebee', 'night': '#1b0c11'},
    'calaveras': {'name': 'Calaveras', 'brand': 'Calaveras Local', 'domain': 'calaveraslocal.com', 'dom': '#2f5a3c', 'acc': '#c98a4b', 'soft': '#ebf1e9', 'night': '#0e1913'},
    'tuolumne': {'name': 'Tuolumne', 'brand': 'Tuolumne Local', 'domain': 'tuolumnelocal.com', 'dom': '#24506e', 'acc': '#d97b54', 'soft': '#e8eff4', 'night': '#0c1620'},
}


def cats():
    src = open(os.path.join(ROOT, 'site', 'gcd.js'), encoding='utf-8').read()
    block = src[src.index('const CATS'):src.index('const CATMAP')]
    return dict(re.findall(r"\['(\w+)','([^']+)'", block))


def banner(key, kind):
    c = og.COUNTIES[key]
    og.W, og.H = W, H
    im = og.shade(og.cover(c['photo'], c['focus']), c['night'], left=0.95, reach=0.85, bottom=0.5)
    d = ImageDraw.Draw(im)
    X = 64
    og.wordmark(d, X, 44, c['name'])
    if kind == 'welcome':
        top, big = 'Welcome to the', f"{c['name']} Local Weekly"
    elif kind == 'new':
        top, big = "You're on", f"{c['name']} Local"
    else:
        top, big = 'Your listing is', 'up to date'
    d.text((X, 172), top, font=og.font('Fraunces', 54), fill=(255, 255, 255))
    size = 84
    while d.textlength(big, font=og.font('FrauncesItalic', size)) > W - X - 60:
        size -= 2
    d.text((X, 236 + (84 - size) // 2), big, font=og.font('FrauncesItalic', size), fill=og.GOLD)
    d.line((X, 362, X + 40, 362), fill=og.GOLD2, width=3)
    og.tracked(d, (X + 54, 351), c['domain'].upper(), og.font('InterSemi', 16), (255, 255, 255), 3)
    return og.grain(im).convert('RGB')


def headers():
    os.makedirs(OUT, exist_ok=True)
    for k in C:
        for kind in ('new', 'update', 'welcome'):
            p = os.path.join(OUT, f'header-{k}-{kind}.jpg')
            banner(k, kind).save(p, quality=84, optimize=True, progressive=True)
            print(p, os.path.getsize(p) // 1024, 'KB')


SERIF = "Georgia,'Times New Roman',serif"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def row(label, value, href=None):
    if not value:
        return ''
    v = html.escape(value)
    if href:
        v = f'<a href="{html.escape(href)}" style="color:#17120f;text-decoration:underline">{v}</a>'
    return (f'<tr><td style="padding:7px 0;font:600 12px/1.4 {SANS};letter-spacing:.08em;text-transform:uppercase;color:#6f655e;width:92px;padding-right:14px;vertical-align:top;white-space:nowrap">{label}</td>'
            f'<td style="padding:7px 0;font:15px/1.5 {SANS};color:#17120f">{v}</td></tr>')


def share(county, who='subscriber'):
    """Subscribe / share band that goes in every email we send (welcome, listing live, and the weekly newsletter).
    who='subscriber': reader is already signed up, so lead with forwarding; who='owner': invite them to subscribe too.
    Returns (html_row, plain_text)."""
    from urllib.parse import quote
    c = C[county]
    signup = f"https://{c['domain']}/newsletter"
    body = (f"I thought you'd like this: the free {c['brand']} Weekly. One local business spotlight and everything "
            f"happening in {c['name']} County, every Monday morning. Sign up here: {signup}")
    mailto = f"mailto:?subject={quote('You might like the ' + c['brand'] + ' Weekly')}&body={quote(body)}"
    if who == 'owner':
        head, lead = (f"Get the {c['brand']} Weekly",
                      f"One local business spotlight and everything happening in {c['name']} County, free every Monday. Your customers will like it too.")
        b1, l1, b2, l2 = 'Subscribe free', signup, 'Tell a friend', mailto
        plain = f"Get the free {c['brand']} Weekly: {signup}"
    else:
        head, lead = ("Know someone who'd love this?",
                      f"The {c['brand']} Weekly is free. Forward this email, or send a friend the sign-up link. It's the best way to help it grow.")
        b1, l1, b2, l2 = 'Share with a friend', mailto, 'Get your own copy', signup
        plain = f"Know someone who'd love this? Forward this email, or share the sign-up link: {signup}"
    btn = lambda t, h, solid: (f'<td style="border-radius:999px;{"background:" + c["dom"] if solid else "border:1.5px solid " + c["dom"]}">'
                               f'<a href="{html.escape(h)}" style="display:inline-block;padding:12px 22px;font:600 14px/1 {SANS};'
                               f'color:{"#ffffff" if solid else c["dom"]};text-decoration:none;border-radius:999px">{t}</a></td>')
    row_ = f'''<tr><td style="background:{c['soft']};padding:28px 40px;text-align:center">
  <p style="margin:0 0 8px;font:italic 22px/1.3 {SERIF};color:#17120f">{head}</p>
  <p style="margin:0 0 18px;font:15px/1.6 {SANS};color:#4d4540">{lead}</p>
  <table role="presentation" cellpadding="0" cellspacing="0" align="center" style="margin:0 auto"><tr>{btn(b1, l1, True)}<td style="width:10px">&nbsp;</td>{btn(b2, l2, False)}</tr></table>
</td></tr>'''
    return row_, plain


def make(county, kind, bid, first):
    c = C[county]
    biz = json.load(open(os.path.join(ROOT, 'data', county, 'businesses.json'), encoding='utf-8'))
    r = next((b for b in biz if b['id'] == bid), None)
    if not r:
        sys.exit(f'No business with id {bid} in data/{county}/businesses.json yet (wait for the refresh to finish).')
    link = f"https://{c['domain']}/business?id={bid}"
    about_link = f"https://{c['domain']}/about#add"
    name = html.escape(r['name'])
    hi = f'Hi {html.escape(first)},' if first else 'Hi there,'
    cat = cats().get(r.get('cat', ''), '')
    if kind == 'new':
        subject = f"{r['name']} is now listed on {c['brand']}"
        lead = (f'Good news: <strong>{name}</strong> is now listed on {c["brand"]}, the free, independent guide to local businesses '
                f'and events in {c["name"]} County. Thank you for adding it.')
    else:
        subject = f"Your {c['brand']} listing for {r['name']} is updated"
        lead = f'Thanks for the update. The changes you sent for <strong>{name}</strong> are now live on {c["brand"]}.'
    town = r.get('town', '')
    meta = ' &middot; '.join(html.escape(x) for x in (cat, town) if x and x != 'Countywide')
    card_rows = ''.join([
        row('Phone', r.get('phone', ''), 'tel:' + re.sub(r'[^\d+]', '', r.get('phone', '')) if r.get('phone') else None),
        row('Website', re.sub(r'^https?://(www\.)?', '', r.get('website', '')).rstrip('/'), r.get('website')),
        row('Email', r.get('email', ''), 'mailto:' + r['email'] if r.get('email') else None),
        row('Address', r.get('address', '')),
    ])
    blurb = html.escape(r.get('about') or r.get('intro') or '')
    share_html, share_txt = share(county, 'owner')
    page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{html.escape(subject)}</title></head>
<body style="margin:0;padding:0;background:#f2eee6">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">See your listing and share the link with your customers.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f2eee6"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff;border-radius:18px;overflow:hidden;border:1px solid #e6dfd5">
<tr><td style="padding:0;background:{c['night']}"><img src="cid:att0" width="600" alt="{html.escape(c['brand'])}" style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>
<tr><td style="height:5px;background:{c['acc']};font-size:0;line-height:0">&nbsp;</td></tr>
<tr><td style="padding:36px 40px 8px">
  <p style="margin:0 0 16px;font:21px/1.4 {SERIF};color:#17120f">{hi}</p>
  <p style="margin:0 0 26px;font:16px/1.65 {SANS};color:#4d4540">{lead}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{c['soft']};border-radius:14px;border-left:4px solid {c['dom']}"><tr><td style="padding:22px 24px">
    <p style="margin:0 0 4px;font:600 11px/1.4 {SANS};letter-spacing:.14em;text-transform:uppercase;color:{c['dom']}">Your listing</p>
    <p style="margin:0 0 4px;font:italic 26px/1.25 {SERIF};color:#17120f">{name}</p>
    <p style="margin:0 0 12px;font:14px/1.5 {SANS};color:#6f655e">{meta}</p>
    {f'<p style="margin:0 0 12px;font:15px/1.6 {SANS};color:#4d4540">{blurb}</p>' if blurb else ''}
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{card_rows}</table>
  </td></tr></table>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:28px 0 8px"><tr><td style="border-radius:999px;background:{c['dom']}">
    <a href="{html.escape(link)}" style="display:inline-block;padding:15px 30px;font:600 16px/1 {SANS};color:#ffffff;text-decoration:none;border-radius:999px">See your listing &rarr;</a>
  </td></tr></table>
  <p style="margin:0 0 28px;font:13px/1.5 {SANS};color:#6f655e">Or copy this link to share: <a href="{html.escape(link)}" style="color:{c['dom']}">{html.escape(link)}</a></p>
</td></tr>
<tr><td style="padding:0 40px"><div style="border-top:1px solid #e6dfd5;font-size:0;line-height:0">&nbsp;</div></td></tr>
<tr><td style="padding:24px 40px 8px">
  <p style="margin:0 0 12px;font:italic 19px/1.4 {SERIF};color:#17120f">Make it shine</p>
  <p style="margin:0 0 10px;font:15px/1.6 {SANS};color:#4d4540"><strong style="color:#17120f">Send us your logo.</strong> Just reply to this email with it attached and we will add it to your listing.</p>
  <p style="margin:0 0 10px;font:15px/1.6 {SANS};color:#4d4540"><strong style="color:#17120f">Something not right?</strong> Reply with the fix, or use the <a href="{html.escape(about_link)}" style="color:{c['dom']}">update form</a> any time. Listings are always free.</p>
  <p style="margin:0 0 26px;font:15px/1.6 {SANS};color:#4d4540"><strong style="color:#17120f">Share it.</strong> Post the link on your Facebook or Instagram so neighbors can find you.</p>
  <p style="margin:0 0 2px;font:15px/1.5 {SANS};color:#17120f">Warmly,</p>
  <p style="margin:0 0 30px;font:italic 20px/1.4 {SERIF};color:#17120f">Mindy Compton Sideris<br><span style="font:13px/1.5 {SANS};font-style:normal;color:#6f655e">{html.escape(c['brand'])} &middot; mindy@{county}local.com</span></p>
</td></tr>
{share_html}
<tr><td style="background:{c['night']};padding:26px 40px">
  <p style="margin:0 0 6px;font:italic 22px/1.2 {SERIF};color:#ffffff">{html.escape(c['name'])} <span style="font:600 12px/1 {SANS};font-style:normal;letter-spacing:.3em;color:{c['acc']}">&nbsp;LOCAL</span></p>
  <p style="margin:0 0 14px;font:13px/1.6 {SANS};color:#d9d2cc">The free, independent guide to the businesses and events of {html.escape(c['name'])} County, California.</p>
  <p style="margin:0;font:12px/1.6 {SANS};color:#a99f97"><a href="https://{c['domain']}/" style="color:#ffffff">{c['domain']}</a> &middot; <a href="https://goldcountrylocal.com/" style="color:#a99f97">Gold Country Local</a> &middot; Built by <a href="https://www.coremapbuilds.com/" style="color:#a99f97">CoreMap Builds</a><br>You are getting this one-time email because you sent us a listing request.<br>{ADDRESS_HTML}</p>
</td></tr>
</table></td></tr></table></body></html>'''
    plain_lead = re.sub('<[^>]+>', '', lead)
    text = '\n'.join(x for x in [
        hi.replace('&#x27;', "'"), '', html.unescape(plain_lead), '',
        r['name'], ' / '.join(x for x in (cat, town) if x and x != 'Countywide'),
        r.get('phone', ''), r.get('website', ''), '', 'See your listing: ' + link, '',
        'Send us your logo: reply to this email with it attached and we will add it.',
        'Something not right? Reply with the fix, or use the form at ' + about_link + '. Listings are always free.', '',
        'Warmly,', 'Mindy Compton Sideris', c['brand'] + f' · mindy@{county}local.com', '', share_txt, '', ADDRESS] if x is not None)
    os.makedirs(os.path.join(OUT, 'out'), exist_ok=True)
    hp = os.path.join(OUT, 'out', bid + '.html')
    open(hp, 'w', encoding='utf-8').write(page)
    open(os.path.join(OUT, 'out', bid + '.txt'), 'w', encoding='utf-8').write(text)
    print('subject:', subject)
    print('html:', hp)
    print('text:', hp[:-5] + '.txt')
    print('banner:', os.path.join(OUT, f'header-{county}-{kind}.jpg'))


def welcome(county):
    """The welcome email HighLevel sends each new newsletter subscriber. Paste email/welcome-<county>.html into the
    workflow's Send Email step (code view). {{contact.first_name}} is filled in by HighLevel; the banner is hosted on
    goldcountrylocal.com because HighLevel emails can show linked images."""
    c = C[county]
    base = f"https://{c['domain']}"
    banner = f"https://goldcountrylocal.com/email/header-{county}-welcome.jpg"
    link = lambda href, label: f'<a href="{href}" style="color:{c["dom"]};font-weight:600;text-decoration:none">{label} &rarr;</a>'
    item = lambda title, text: (f'<tr><td style="padding:0 0 16px;vertical-align:top;width:22px"><div style="width:8px;height:8px;border-radius:50%;background:{c["acc"]};margin-top:8px"></div></td>'
                                f'<td style="padding:0 0 16px;font:15px/1.6 {SANS};color:#4d4540"><strong style="color:#17120f">{title}</strong> {text}</td></tr>')
    share_html, _ = share(county, 'subscriber')
    html_ = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Welcome to the {c['brand']} Weekly</title></head>
<body style="margin:0;padding:0;background:#f2eee6">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f2eee6"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff;border-radius:18px;overflow:hidden;border:1px solid #e6dfd5">
<tr><td style="padding:0;background:{c['night']}"><a href="{base}/"><img src="{banner}" width="600" alt="Welcome to the {c['brand']} Weekly" style="display:block;width:100%;max-width:600px;height:auto;border:0"></a></td></tr>
<tr><td style="height:5px;background:{c['acc']};font-size:0;line-height:0">&nbsp;</td></tr>
<tr><td style="padding:36px 40px 6px">
  <p style="margin:0 0 16px;font:21px/1.4 {SERIF};color:#17120f">Hi {{{{contact.first_name}}}},</p>
  <p style="margin:0 0 24px;font:16px/1.65 {SANS};color:#4d4540">Thanks for signing up! Every Monday morning the {c['brand']} Weekly lands in your inbox with one local business in the spotlight and everything happening around {c['name']} County that week.</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 28px"><tr><td style="background:#faf6ee;border-left:4px solid {c['acc']};border-radius:0 12px 12px 0;padding:20px 22px">
    <p style="margin:0 0 8px;font:600 11px/1.4 {SANS};letter-spacing:.14em;text-transform:uppercase;color:{c['dom']}">One quick favor</p>
    <p style="margin:0 0 12px;font:16px/1.6 {SANS};color:#17120f">I want to make sure your favorite places are on {c['brand']}. <strong>Just hit reply and tell me: what's your favorite small business around here?</strong> It takes ten seconds, and every answer helps build this guide for all of us.</p>
    <p style="margin:0;font:15px/1.6 {SANS};color:#4d4540">And please add <a href="mailto:mindy@{county}local.com" style="color:{c['dom']};font-weight:600;text-decoration:none">mindy@{county}local.com</a> to your contacts so Monday's issue lands in your inbox, not your spam folder. It helps me more than you'd think!</p>
  </td></tr></table>
  <p style="margin:0 0 14px;font:600 11px/1.4 {SANS};letter-spacing:.14em;text-transform:uppercase;color:{c['dom']}">What you'll get</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
    {item('A Business Spotlight.', 'The story behind one local shop, winery, kitchen or trade, and why it is worth a visit.')}
    {item("This week's events.", 'Live music, markets, theater, festivals and community gatherings, all in one place.')}
    {item('Local of the month.', 'A neighbor whose milestone deserves a little celebration.')}
  </table>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:14px 0 30px"><tr><td style="border-radius:999px;background:{c['dom']}">
    <a href="{base}/" style="display:inline-block;padding:15px 30px;font:600 16px/1 {SANS};color:#ffffff;text-decoration:none;border-radius:999px">Explore {c['brand']} &rarr;</a>
  </td></tr></table>
</td></tr>
<tr><td style="padding:0 40px"><div style="border-top:1px solid #e6dfd5;font-size:0;line-height:0">&nbsp;</div></td></tr>
<tr><td style="padding:24px 40px 8px">
  <p style="margin:0 0 14px;font:italic 19px/1.4 {SERIF};color:#17120f">While you wait for Monday</p>
  <p style="margin:0 0 10px;font:15px/1.6 {SANS}">{link(base + '/events', "See what's happening this month")}</p>
  <p style="margin:0 0 10px;font:15px/1.6 {SANS}">{link(base + '/directory', 'Browse every local business')}</p>
  <p style="margin:0 0 10px;font:15px/1.6 {SANS}">{link(base + '/#lx-h', 'Nominate a Local of the month')}</p>
  <p style="margin:0 0 26px;font:15px/1.6 {SANS}">{link(base + '/about#add', 'Add your business (always free)')}</p>
  <p style="margin:0 0 2px;font:15px/1.5 {SANS};color:#17120f">Glad you're here,</p>
  <p style="margin:0 0 30px;font:italic 20px/1.4 {SERIF};color:#17120f">Mindy Compton Sideris<br><span style="font:13px/1.5 {SANS};font-style:normal;color:#6f655e">{c['brand']} &middot; <a href="mailto:mindy@{county}local.com" style="color:#6f655e">mindy@{county}local.com</a></span></p>
</td></tr>
{share_html}
<tr><td style="background:{c['night']};padding:26px 40px">
  <p style="margin:0 0 6px;font:italic 22px/1.2 {SERIF};color:#ffffff">{c['name']} <span style="font:600 12px/1 {SANS};font-style:normal;letter-spacing:.3em;color:{c['acc']}">&nbsp;LOCAL</span></p>
  <p style="margin:0 0 14px;font:13px/1.6 {SANS};color:#d9d2cc">The free, independent guide to the businesses and events of {c['name']} County, California.</p>
  <p style="margin:0;font:12px/1.6 {SANS};color:#a99f97"><a href="{base}/" style="color:#ffffff">{c['domain']}</a> &middot; <a href="https://goldcountrylocal.com/" style="color:#a99f97">Gold Country Local</a> &middot; Built by <a href="https://www.coremapbuilds.com/" style="color:#a99f97">CoreMap Builds</a><br>You're getting this because you signed up at <a href="{base}/" style="color:#a99f97;text-decoration:none">{c['domain']}</a>. You can unsubscribe anytime with the link below.<br>{ADDRESS_HTML}</p>
</td></tr>
</table></td></tr></table></body></html>'''
    p = os.path.join(OUT, f'welcome-{county}.html')
    open(p, 'w', encoding='utf-8').write(html_)
    print(p, f"subject: Welcome to the {c['brand']} Weekly")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('job', choices=['headers', 'make', 'welcome'])
    ap.add_argument('--county', choices=list(C))
    ap.add_argument('--kind', choices=['new', 'update'], default='new')
    ap.add_argument('--id')
    ap.add_argument('--first', default='')
    a = ap.parse_args()
    if a.job == 'headers':
        headers()
    elif a.job == 'welcome':
        for k in ([a.county] if a.county else C):
            welcome(k)
    else:
        make(a.county, a.kind, a.id, a.first)
