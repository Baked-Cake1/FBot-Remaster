import os, json, collections
root = 'testings/assets/data/songs'
NON = {'meta.json', 'events.json', 'cutscene.json'}
files = []
for s in sorted(os.listdir(root)):
    for f in sorted(os.listdir(os.path.join(root, s))):
        if f.endswith('.json'):
            files.append((s, f))
print('json files', len(files), 'non-chart names', collections.Counter(f for _, f in files if f in NON))
ann = collections.Counter(); types = collections.Counter(); lens = collections.Counter()
keys = collections.Counter(); ex = {}; bad = []
for s, f in files:
    if f in NON: continue
    try:
        d = json.load(open(os.path.join(root, s, f), encoding='utf-8-sig'))
    except Exception as e:
        bad.append((s, f, str(e)[:60])); continue
    song = d.get('song', d)
    keys.update(song.keys()) if isinstance(song, dict) else None
    for sec in song.get('notes', []):
        for n in sec.get('sectionNotes', []):
            if len(n) >= 4 and isinstance(n[3], str):
                ann[n[3]] += 1
                ex.setdefault(n[3], [s, f, n])
            if len(n) >= 2 and isinstance(n[1], int):
                types[n[1]] += 1
print('bad', bad[:5], len(bad))
print('song keys (all charts, count):', keys.most_common(40))
print('lane values:', sorted(types.items())[:20])
print('string annotations (4th elem):')
for k, v in ann.most_common(40):
    print('  ', repr(k), v, ex[k])
meta = json.load(open(os.path.join(root, 'bopeebo', 'meta.json'), encoding='utf-8-sig'))
print('meta.json keys', list(meta.keys())[:20])
print('events keys', list(json.load(open(os.path.join(root, 'bopeebo', 'events.json'), encoding='utf-8-sig')).keys())[:10])
print('notetypes dir:', sorted(os.listdir('testings/assets/data/notetypes'))[:40])
