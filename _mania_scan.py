import json, os, collections
names = {'where-are-you','eruption','kaio-ken','whats-new','blast','super-saiyan','god-eater',
         'soothing-power','thunderstorm','dissasembler','astral-calamity','talladega'}
rows = []
for dp, dn, fn in os.walk('testings/assets'):
    base = os.path.basename(dp).lower()
    if base not in names: continue
    for f in sorted(fn):
        if not f.endswith('.json') or f in ('meta.json','events.json','cutscene.json'): continue
        d = json.load(open(os.path.join(dp, f), encoding='utf-8'))
        song = d.get('song', d)
        mania = song.get('mania') if isinstance(song, dict) else None
        secs = song.get('notes', [])
        lanes = set()
        for sec in secs:
            for n in sec.get('sectionNotes', []):
                lanes.add(int(n[1]))
        rows.append('%-40s mania=%s maxLane=%d lanes=%d' % (os.path.join(dp, f).replace('\\','/'), mania, max(lanes) if lanes else -1, len(lanes)))
print('\n'.join(rows))
print('total', len(rows))
