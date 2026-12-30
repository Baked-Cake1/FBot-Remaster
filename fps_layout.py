import os, json
root = 'testings'
print('--- assets top:', sorted(os.listdir(os.path.join(root, 'assets'))))
for sub in ['data', 'songs']:
    p = os.path.join(root, 'assets', sub)
    if os.path.isdir(p):
        items = sorted(os.listdir(p))
        print('---', sub, 'count', len(items), items[:60])
d = os.path.join(root, 'assets', 'data')
cnt = 0
for name in sorted(os.listdir(d)):
    sp = os.path.join(d, name)
    if os.path.isdir(sp) and cnt < 4:
        cnt += 1
        print('SONG DIR', name, sorted(os.listdir(sp))[:20])
s = os.path.join(root, 'assets', 'songs')
if os.path.isdir(s):
    for name in sorted(os.listdir(s))[:4]:
        print('SONGS DIR', name, sorted(os.listdir(os.path.join(s, name)))[:10])
print('--- mods', os.listdir(os.path.join(root, 'mods')), 'plugins', os.listdir(os.path.join(root, 'plugins'))[:10])
for dp, dn, fn in os.walk(os.path.join(root, 'assets', 'data')):
    if any(f.endswith('.json') for f in fn):
        print('json dir', dp.replace(os.sep, '/'), [f for f in fn if f.endswith('.json')][:6])
        break
