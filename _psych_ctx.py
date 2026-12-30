import re
d = open('testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe', 'rb').read()
for lab in [b'psychEngineVersion', b'Psych Engine v']:
    at = d.find(lab)
    while at >= 0:
        seg = d[at + len(lab): at + len(lab) + 40]
        print(lab.decode(), hex(at), seg)
        at = d.find(lab, at + 1)
for m in re.finditer(rb'[0-9]+\.[0-9]+\.[0-9]+[a-z]?\x00', d):
    s = m.group()
    if s.startswith(b'1.0') or s.startswith(b'0.') :
        print('ver-like', hex(m.start()), s)
