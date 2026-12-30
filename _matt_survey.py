import json, sys, collections
for f in sys.argv[1:]:
    raw = open(f, encoding='utf-8-sig').read()
    try:
        j = json.loads(raw.rstrip('\x00 \t\r\n'))
    except Exception as ex:
        print('PARSE ERR', f, ex); continue
    r = j.get('song', j) if isinstance(j, dict) else {}
    print('==', f)
    print('  song-level keys:', sorted(r.keys()) if isinstance(r, dict) else type(r).__name__)
    if not isinstance(r, dict): continue
    print('  mania:', r.get('mania'), ' format:', r.get('format'), ' speed:', r.get('speed'), ' bpm:', r.get('bpm'), ' song:', r.get('song'))
    notes = r.get('notes') or []
    lanes = collections.Counter(); tup = collections.Counter(); sec_keys = collections.Counter(); must = collections.Counter()
    mx = -1; tmin = None; tmax = None; types = collections.Counter()
    for s in notes:
        sec_keys.update(s.keys())
        must[str(s.get('mustHitSection'))] += 1
        for n in s.get('sectionNotes', []):
            tup[len(n)] += 1
            lanes[n[1]] += 1
            mx = max(mx, n[1])
            if len(n) > 3: types[str(n[3])] += 1
    print('  sections:', len(notes), ' notes:', sum(lanes.values()), ' tuple lens:', dict(tup))
    print('  lanes:', dict(sorted(lanes.items())), ' max lane:', mx)
    print('  mustHitSection:', dict(must))
    print('  section keys:', dict(sec_keys))
    if types: print('  note types (4th field):', dict(types.most_common(10)))
    for s in notes[:1]: print('  sample section:', {k: v for k, v in s.items() if k != 'sectionNotes'}, s.get('sectionNotes', [])[:3])
