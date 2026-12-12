"""One-off check of the community calendars: reads them like the daily refresh does and prints what would be added. Changes nothing."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scrape import get
from extra_events import community_events, dedupe

today = datetime.date.today().isoformat()
horizon = (datetime.date.today() + datetime.timedelta(days=200)).isoformat()
for c in ('amador', 'calaveras', 'tuolumne'):
    have = json.load(open(f'data/{c}/events.json'))
    have = [dict(e, src=e.get('src')) for e in have]
    new = community_events(c, get, today, horizon)
    merged = dedupe(have + new)
    added = [e for e in merged if e.get('src') in ('amadorwine', 'suttercreektheatre', 'visitmurphys', 'mymotherlode')]
    print(f'==== {c}: site has {len(have)}, community calendars gave {len(new)}, {len(added)} new after removing duplicates')
    by = {}
    for e in added:
        by[e['src']] = by.get(e['src'], 0) + 1
    print('    by source', by)
    for e in added[:45]:
        print(f"    {e['date']} {e['time']:>8} | {e['title'][:60]} | {e['venue'][:30]} | {e['town']}")
