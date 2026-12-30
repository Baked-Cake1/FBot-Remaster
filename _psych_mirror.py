import re
d = open('testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe', 'rb').read()
VER = re.compile(rb'(?<![0-9.])([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}[a-z]?)\x00')
lab = b'psychEngineVersion'
at = d.find(lab)
while at >= 0:
    m = VER.search(d, at + len(lab), at + len(lab) + 24)
    print('mirror', hex(at), m.group(1).decode() if m else None)
    at = d.find(lab, at + 1)
