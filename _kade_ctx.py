import re
d = open('testings/Kade Engine.exe', 'rb').read()
def ctx(lab, n=3, span=120):
    at = d.find(lab); k = 0
    while at >= 0 and k < n:
        seg = d[max(0, at - 40): at + len(lab) + span]
        print(lab.decode(), hex(at), [s.decode() for s in re.findall(rb'[\x20-\x7e]{2,}', seg)][:14])
        at = d.find(lab, at + 1); k += 1
for lab in [b'kadeEngineVer', b'KadeEngine version', b'songPosition', b'Conductor']:
    ctx(lab)
print('version-looking NUL strings:')
for m in re.finditer(rb'[0-9]{1,2}\.[0-9]{1,2}(\.[0-9]{1,2})?[a-z]?\x00', d):
    s = m.group()
    if len(s) >= 4:
        print('  ', hex(m.start()), s)
