import os
root = 'testings/assets/data/songs'
print('data/songs count', len(os.listdir(root)))
for name in sorted(os.listdir(root))[:3]:
    print(name, sorted(os.listdir(os.path.join(root, name))))
name = 'bopeebo'
for cand in ['bopeebo', 'Bopeebo']:
    p = os.path.join(root, cand)
    if os.path.isdir(p): print('FOUND', cand, sorted(os.listdir(p)))
print('songs/Bopeebo', sorted(os.listdir('testings/assets/songs/Bopeebo')))
print('mods/', os.listdir('testings/mods'))
