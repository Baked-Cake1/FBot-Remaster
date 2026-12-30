import re
d = open('testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe', 'rb').read()
VER = re.compile(rb'(?<![0-9.])([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}[a-z]?)\x00')
lab = b'psychEngineVersion'
at = d.find(lab)
while at >= 0:
    for W in (24, 64):
        m = VER.search(d, at + len(lab), at + len(lab) + W)
        print(hex(at), 'window', W, '->', m.group(1).decode() if m else None, ('offset ' + str(m.start() - at - len(lab))) if m else '')
    at = d.find(lab, at + 1)
for m in re.finditer(rb'[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}[a-z]?\x00', d):
    if m.group().startswith(b'1.0.'):
        print('all 1.0.x NUL strings', hex(m.start()), m.group())
