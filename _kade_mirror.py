import re
d = open('testings/Kade Engine.exe', 'rb').read()
checks = {'Conductor': b'Conductor' in d, 'songPosition': b'songPosition' in d,
          'Kade Engine': b'Kade Engine' in d or b'KadeEngine' in d, 'FPS Plus': b'FPS Plus' in d, 'Psych Engine': b'Psych Engine' in d or b'PsychEngine' in d}
print('detector checks', checks)
kind = 'FpsPlus' if checks['Conductor'] and checks['songPosition'] and checks['FPS Plus'] else ('Psych' if checks['Conductor'] and checks['songPosition'] and checks['Psych Engine'] else ('Kade' if checks['Conductor'] and checks['songPosition'] and checks['Kade Engine'] else 'Unknown'))
print('kind', kind)
VER = re.compile(rb'(?<![0-9.])([0-9]{1,3}\.[0-9]{1,3}(?:\.[0-9]{1,3})?[a-z]?)\x00')
at = d.find(b'kadeEngineVer')
print('label', hex(at), 'occurrences', d.count(b'kadeEngineVer'))
end = min(len(d), at + 13 + 4096)
cands = [(m.start(), m.group(1).decode()) for m in VER.finditer(d, at + 13, end)]
print('candidates within 4096:', cands[:10])
print('first version:', cands[0][1] if cands else None)
