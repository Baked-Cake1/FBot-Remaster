import re, os
def scan(path):
    data = open(path, 'rb').read()
    pat = re.compile(rb'[\x20-\x7e]{4,}')
    keys = re.compile(r'(?i)(keybind|keybinds|binds?\b|controls|NOTE_(LEFT|DOWN|UP|RIGHT)|keyCode|keysArray|saveData|FlxSave|gamepad|keyboard)')
    seen = {}
    for m in pat.finditer(data):
        s = m.group().decode('ascii', 'ignore')
        if keys.search(s):
            seen[s] = seen.get(s, 0) + 1
    print('==', path, len(data), 'bytes,', len(seen), 'distinct matches')
    for s, c in list(seen.items())[:90]:
        print(c, s[:150])
for p in ['testings/FunkinFPSPlus.exe', 'testings/VAR.exe']:
    if os.path.exists(p):
        scan(p)
    else:
        print('missing', p)
