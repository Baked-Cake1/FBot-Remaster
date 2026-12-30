import json, glob, sys, collections
root_dir = sys.argv[1]
files = [f for f in glob.glob(root_dir + '/**/*.json', recursive=True) if not f.endswith('_meta.json')]
top = collections.Counter(); sec = collections.Counter(); ntuple = collections.Counter()
lane = collections.Counter(); mania = collections.Counter(); bad = 0; n_notes = 0
samples = {}
for f in files:
    try:
        j = json.load(open(f, encoding='utf-8-sig'))
    except Exception as ex:
        bad += 1; print('PARSE ERR', f, ex); continue
    r = j.get('song', j) if isinstance(j, dict) else None
    if not isinstance(r, dict):
        print('NOT OBJ', f); continue
    top.update(r.keys())
    if 'mania' in r: mania[str(r['mania'])] += 1
    notes = r.get('notes')
    if not isinstance(notes, list):
        print('NO notes list', f, sorted(r.keys())[:15]); continue
    for s in notes:
        if not isinstance(s, dict): print('sect not dict', f); continue
        sec.update(s.keys())
        for n in s.get('sectionNotes', []):
            n_notes += 1
            ntuple[len(n)] += 1
            if len(n) > 1: lane[n[1]] += 1
            if len(n) > 3: samples.setdefault('note4', (f, n))
            samples.setdefault('note0', (f, n))
        if 'sectionNotes' in s and s['sectionNotes'] and 'sec0' not in samples:
            samples['sec0'] = (f, {k: v for k, v in s.items() if k != 'sectionNotes'})
print('FILES', len(files), 'bad', bad, 'notes', n_notes)
print('TOP', dict(top))
print('SECTION KEYS', dict(sec))
print('NOTE TUPLE LEN', dict(ntuple))
print('LANES', dict(sorted(lane.items(), key=lambda x: str(x[0]))))
print('MANIA', dict(mania))
for k, v in samples.items(): print('SAMPLE', k, v)
