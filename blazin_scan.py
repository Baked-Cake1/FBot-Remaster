import json, os, re, collections
ROOT = 'testings/assets/data/songs'
SKIP = {'meta.json', 'events.json', 'cutscene.json'}
print('== chart scan (read-only)')
for dp, dn, fn in os.walk(ROOT):
    for f in sorted(fn):
        if not f.endswith('.json') or f in SKIP:
            continue
        p = os.path.join(dp, f)
        try:
            d = json.load(open(p, encoding='utf-8'))
        except Exception as e:
            print('ERR', p, e)
            continue
        song = d.get('song', d) if isinstance(d, dict) else {}
        secs = song.get('notes', []) if isinstance(song, dict) else []
        total = 0
        anns = collections.Counter()
        w = collections.Counter()
        first = {}
        for si, sec in enumerate(secs):
            must = bool(sec.get('mustHitSection', False))
            for n in sec.get('sectionNotes', []):
                total += 1
                lane = int(n[1])
                ann = str(n[3]) if len(n) > 3 else ''
                anns[ann] += 1
                if ann.startswith('weekend-1-'):
                    side = 'player' if ((lane < 4) == must) else 'opp'
                    key = (ann, side, lane)
                    w[key] += 1
                    first.setdefault(key, (si, n[0]))
        if w:
            print('\n##', p, 'notes', total, 'weekend-1', sum(w.values()))
            for (ann, side, lane), c in sorted(w.items()):
                print('  %-32s %-6s lane %d  x%d  first(sec,time)=%s' % (ann, side, lane, c, first[(ann, side, lane)]))
            print('  other annotations:', dict(anns.most_common(12)))
print('\n== FunkinFPSPlus.exe strings (read-only)')
data = open('testings/FunkinFPSPlus.exe', 'rb').read()
pat = re.compile(rb'[\x20-\x7e]{4,}')
keys = re.compile(r'(?i)(notetype|addnotetype|definetypes|ignorenote|mustpress|hitcausesmiss|noanim|blazin|weekend|dodge|block|punch|fakeout|mustHit|gfnote|isnote)')
seen = collections.Counter()
for m in pat.finditer(data):
    s = m.group().decode('ascii', 'ignore')
    if keys.search(s):
        seen[s] += 1
for s, c in list(seen.items())[:120]:
    print(c, s[:160])
print('total matching strings', len(seen))
