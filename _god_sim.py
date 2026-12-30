import json, collections
raw = open('testings/assets/data/final-destination/final-destination-god.json', encoding='utf-8-sig').read()
r = json.loads(raw.rstrip('\x00 \t\r\n'))['song']
K = 9
press = collections.Counter(); skipped = collections.Counter(); lanes = collections.Counter()
for s in r['notes']:
    must = s['mustHitSection']
    for n in s['sectionNotes']:
        t = n[1]
        if 4*K <= t < 5*K:
            press['warning'] += 1; lanes[t - 4*K] += 1
        elif 2*K <= t < 3*K:
            skipped['fire'] += 1
        elif t < 2*K:
            low = t < K
            if (low if must else not low): press['normal'] += 1
            else: skipped['opponent normal'] += 1
        else:
            skipped['other %d' % t] += 1
print('presses', dict(press), 'total', sum(press.values()))
print('skipped', dict(skipped))
print('warning lanes', dict(sorted(lanes.items())))
