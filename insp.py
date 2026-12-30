import json, collections, os
base = 'testings/assets/data/destruction/'
for fn in ['destruction.json', 'destruction-easy.json', 'destruction-hard.json', 'events.json']:
    p = base + fn
    print('=====', fn, os.path.getsize(p), 'bytes')
    d = json.load(open(p, encoding='utf-8'))
    top = d.get('song', d)
    print('top keys:', list(d.keys())[:10])
    s = top if isinstance(top, dict) else {}
    print('song keys:', list(s.keys())[:30])
    secs = s.get('notes', [])
    print('sections:', len(secs), 'section keys:', list(secs[0].keys()) if secs else None)
    cnt = collections.Counter(); ex = {}
    for sec in secs:
        for n in sec.get('sectionNotes', []):
            key = (n[1] if len(n) > 1 else None, len(n), str(n[3]) if len(n) > 3 else '', str(n[4]) if len(n) > 4 else '')
            cnt[key[:2] + (key[2][:40], key[3][:40])] += 1
            ex.setdefault(key[:2] + (key[2][:40], key[3][:40]), n)
    print('note kinds (type, len, extra3, extra4): count, example')
    for k, v in cnt.most_common(30):
        print(' ', k, v, json.dumps(ex[k][:6]) if k in ex else '')
    if fn == 'events.json':
        print(json.dumps(d)[:800])
