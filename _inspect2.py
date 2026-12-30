import json, glob, collections
f = 'testings/assets/data/songs/ridge/ridge.json'
raw = open(f, encoding='utf-8-sig').read()
dec = json.JSONDecoder()
o, end = dec.raw_decode(raw.lstrip('\ufeff'))
print('first object ends at', end, 'of', len(raw))
print('AFTER:', repr(raw[end:end+600]))
print('keys of first object:', {k: (type(v).__name__) for k, v in o.items()})
print('song sub keys:', list(o['song'].keys())[:30] if isinstance(o.get('song'), dict) else o.get('song'))
print('---- per-file top keys (non-meta):')
c = collections.Counter()
for p in sorted(glob.glob('testings/assets/data/songs/**/*.json', recursive=True)):
    if p.endswith('_meta.json'): continue
    try:
        j = json.load(open(p, encoding='utf-8-sig'))
    except Exception:
        c['<unparseable>'] += 1; print('  unparseable', p); continue
    if isinstance(j, dict) and isinstance(j.get('song'), dict):
        sig = 'wrapped:' + ','.join(sorted(j['song'].keys()))
    else:
        sig = 'flat:' + ','.join(sorted(j.keys())) if isinstance(j, dict) else type(j).__name__
    c[sig] += 1
for k, v in c.most_common(): print(v, k[:300])
