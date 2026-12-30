import re
d = open('testings/Kade Engine.exe', 'rb').read()
for needle in [b'1.8.1', b'1.8', b'1.8.0', b'nightly']:
    print(needle, 'count', d.count(needle))
lab = b'kadeEngineVer'
at = d.find(lab)
print('label', hex(at))
for m in re.finditer(rb'1\.8(\.\d)?', d):
    print('  1.8 at', hex(m.start()), 'dist from label', m.start() - at, d[m.start()-6:m.start()+10])
