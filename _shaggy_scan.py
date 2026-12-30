import json, os, collections
names = {'where-are-you','eruption','kaio-ken','whats-new','blast','super-saiyan','god-eater',
         'soothing-power','thunderstorm','dissasembler','astral-calamity','talladega'}
found = []
for dp, dn, fn in os.walk('testings/assets'):
    base = os.path.basename(dp).lower()
    for f in fn:
        if f.endswith('.json') and f.lower() not in ('meta.json','events.json','cutscene.json'):
            if base in names or base.replace('_','-') in names:
                found.append(os.path.join(dp, f))
print('song chart files matched:', len(found))
for p in sorted(found):
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        print('ERR', p, e); continue
    song = d.get('song', d) if isinstance(d, dict) else {}
    secs = song.get('notes', []) if isinstance(song, dict) else []
    lanes = collections.Counter()
    anns = collections.Counter()
    total = 0
    for sec in secs:
        for n in sec.get('sectionNotes', []):
            total += 1
            lanes[int(n[1])] += 1
            anns[str(n[3]) if len(n) > 3 else ''] += 1
    print('%s | notes %d | lanes %s | annotations %s | keys %s' % (p, total, dict(sorted(lanes.items())), dict(anns.most_common(4)), list(song.keys())[:12] if isinstance(song, dict) else ''))
print('\nsong folders found:', sorted({os.path.basename(os.path.dirname(p)) for p in found}))
