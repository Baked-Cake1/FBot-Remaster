import re
VER = re.compile(rb'(?<![0-9.])([0-9]{1,3}\.[0-9]{1,3}(?:\.[0-9]{1,3})?[a-z]?)\x00')
for path in ['testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe']:
    d = open(path, 'rb').read()
    lab = b'psychEngineVersion'
    at = d.find(lab)
    while at >= 0:
        m = VER.search(d, at + len(lab), at + len(lab) + 64)
        print(hex(at), '->', m.group(1).decode() if m else None, ('offset ' + str(m.start() - at - len(lab))) if m else '')
        at = d.find(lab, at + 1)
