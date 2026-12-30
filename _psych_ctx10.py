import re
d = open('testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe', 'rb').read()
lab = b'psychEngineVersion'
at = d.find(lab)
while at >= 0:
    seg = d[at: at + 200]
    print('label', hex(at), [s.decode() for s in re.findall(rb'[\x20-\x7e]{2,}', seg)][:12])
    print('   raw', seg[:80])
    at = d.find(lab, at + 1)
for m in re.finditer(rb'1\.0(\.\d+)?[a-z]?\x00', d):
    print('1.0 NUL string', hex(m.start()), m.group())
for m in re.finditer(rb'1\.0[^\x00-\x7f ]{0,2}', d):
    pass
print('count psych version label near 1.0 ascii:', len(re.findall(rb'Psych Engine v', d)))
