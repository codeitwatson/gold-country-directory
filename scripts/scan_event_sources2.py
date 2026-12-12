"""Dry run of the community calendars (event_sources.csv): what each source gives and what would be new. Changes nothing."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scrape import get
from extra_events import community_events, dedupe
today = datetime.date.today().isoformat(); horizon = (datetime.date.today() + datetime.timedelta(days=200)).isoformat()
for c in ('amador', 'calaveras', 'tuolumne'):
    have = [dict(e, src=e.get('src')) for e in json.load(open(f'data/{c}/events.json'))]
    new = community_events(c, get, today, horizon)
    merged = dedupe(have + new)
    keys = {(e['date'], e['title']) for e in have}
    added = [e for e in merged if (e['date'], e['title']) not in keys]
    print(f'==== {c}: site has {len(have)}, sources gave {len(new)}, {len(added)} new after duplicates; total would be {len(merged)}')
    by = {}
    for e in added:
        by[e['src']] = by.get(e['src'], 0) + 1
    print('    new by source', by)
    for e in added[:60]:
        print(f"    {e['date']} {e['time']:>8} | {e['title'][:58]} | {e['venue'][:26]} | {e['town']} | {e['src']}")
