import json, statistics, bisect, collections
raw = open('testings/assets/data/final-destination/final-destination-god.json', encoding='utf-8-sig').read()
r = json.loads(raw.rstrip('\x00 \t\r\n'))['song']
def block(t):
    return 'B0' if t <= 8 else ('B2' if 18 <= t <= 26 else ('B4' if 36 <= t <= 44 else 'X'))
notes = []
for i, s in enumerate(r['notes']):
    for n in s['sectionNotes']:
        notes.append((n[0], n[1], block(n[1]), i))
notes.sort()
b0 = sorted(t for t, l, b, i in notes if b == 'B0')
print('first 12 sections: (idx m d) B0/B2/B4 counts')
for i, s in enumerate(r['notes'][:12]):
    c = collections.Counter(block(n[1]) for n in s['sectionNotes'])
    print(i, 1 if s.get('mustHitSection') else 0, s.get('dType'), dict(c), 'len', s.get('lengthInSteps'))
for k in ('B2', 'B4'):
    offs = []; exact = 0; lanes = collections.Counter(); lane_match = 0; tot = 0
    for t, l, b, i in notes:
        if b != k: continue
        tot += 1
        j = bisect.bisect_left(b0, t)
        cands = [b0[x] for x in (j - 1, j) if 0 <= x < len(b0)]
        near = min(cands, key=lambda x: abs(x - t))
        d = t - near
        offs.append(d)
        if d == 0: exact += 1
        lanes[l - (18 if k == 'B2' else 36)] += 1
    ab = sorted(abs(x) for x in offs)
    print(k, 'n', tot, 'exact-with-B0', exact, 'median |offset|', statistics.median(ab), 'p90', ab[int(len(ab)*0.9)], 'lanes', dict(sorted(lanes.items())))
    print(k, 'offset histogram (ms, bucket 100):', dict(sorted(collections.Counter(int(x // 100) * 100 for x in offs).items())))
# time gaps between consecutive B2 vs B4 notes in same section (pairing)
pairs = collections.Counter()
for i, s in enumerate(r['notes']):
    t2 = sorted(n[0] for n in s['sectionNotes'] if block(n[1]) == 'B2')
    t4 = sorted(n[0] for n in s['sectionNotes'] if block(n[1]) == 'B4')
    for a in t2:
        for b2 in t4:
            if a == b2: pairs['same time B2+B4'] += 1
print('pairs', dict(pairs))
