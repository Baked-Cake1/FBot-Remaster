import json, sys, collections
def load(f):
    raw = open(f, encoding='utf-8-sig').read()
    return json.loads(raw.rstrip('\x00 \t\r\n'))
for f in sys.argv[1:]:
    j = load(f); r = j['song']
    print('==', f)
    print('  song keys:', sorted(r.keys()), ' mania', r.get('mania'), ' speed', r.get('speed'), ' bpm', r.get('bpm'))
    tl = collections.Counter(); four = collections.Counter(); lanes = collections.Counter()
    lanes_must = {True: collections.Counter(), False: collections.Counter()}
    dtype = collections.Counter(); sec_extra = collections.Counter(); nonnum = []
    for si, s in enumerate(r['notes']):
        must = s.get('mustHitSection')
        dtype[str(s.get('dType'))] += 1
        for k in s:
            if k not in ('sectionNotes','lengthInSteps','typeOfSection','mustHitSection','dType','changeBPM','bpm','altAnim'):
                sec_extra[k] += 1
        for n in s.get('sectionNotes', []):
            tl[len(n)] += 1
            lanes[n[1]] += 1
            lanes_must[bool(must)][n[1]] += 1
            if len(n) > 3:
                four[json.dumps(n[3])] += 1
                if len(nonnum) < 8: nonnum.append((si, n))
            if not isinstance(n[0], (int, float)) or not isinstance(n[1], (int, float)):
                nonnum.append(('BAD', si, n))
    print('  sections', len(r['notes']), ' tuple lens', dict(tl))
    print('  lanes all', dict(sorted(lanes.items())))
    print('  lanes when mustHit', dict(sorted(lanes_must[True].items())))
    print('  lanes when not mustHit', dict(sorted(lanes_must[False].items())))
    print('  4th field values', dict(four.most_common(20)))
    print('  section dType', dict(dtype))
    print('  section extra keys', dict(sec_extra))
    print('  samples', nonnum[:8])
