import json, statistics, collections
raw = open('testings/assets/data/final-destination/final-destination-god.json', encoding='utf-8-sig').read()
r = json.loads(raw.rstrip('\x00 \t\r\n'))['song']
def block(t):
    return 'B0' if t <= 8 else ('B2' if 18 <= t <= 26 else ('B4' if 36 <= t <= 44 else 'X%d' % t))
rows = []
allsec = []
t0 = None
for i, s in enumerate(r['notes']):
    b = collections.Counter(); times = {'B0': [], 'B2': [], 'B4': []}; lens = {'B0': [], 'B2': [], 'B4': []}
    for n in s['sectionNotes']:
        k = block(n[1]); b[k] += 1
        if k in times: times[k].append(n[0]); lens[k].append(n[2])
    allsec.append((i, s.get('mustHitSection'), s.get('dType'), s.get('altAnim'), b, times, lens, s.get('lengthInSteps'), s.get('bpm'), s.get('changeBPM')))
# per-section table, compact
out = []
for (i, m, d, a, b, times, lens, L, bpm, cb) in allsec:
    tt = [t for k in times for t in times[k]]
    first = min(tt) if tt else None
    out.append('%3d m=%d d=%s a=%s B0=%2d B2=%2d B4=%2d t0=%s' % (i, 1 if m else 0, d, 1 if a else 0, b['B0'], b['B2'], b['B4'], '%.0f' % first if first is not None else '-'))
print('\n'.join(out))
print('--- X lanes present:', sorted({block(n[1]) for s in r['notes'] for n in s['sectionNotes'] if block(n[1]).startswith('X')}))
for k in ('B2', 'B4'):
    L = [l for (_, _, _, _, _, _, lens, _, _, _) in allsec for l in lens[k]]
    print(k, 'count', len(L), 'hold(len>0)', sum(1 for x in L if x > 0), 'lens sample', L[:12])
    T = sorted(t for (_, _, _, _, _, times, _, _, _, _) in allsec for t in times[k])
    gaps = [b - a for a, b in zip(T, T[1:]) if b - a > 0]
    print(k, 'first', T[:3], 'last', T[-3:], 'median gap', statistics.median(gaps) if gaps else None)
