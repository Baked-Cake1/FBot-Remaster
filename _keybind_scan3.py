import re
data = open('testings/ShaggyMod.exe', 'rb').read()
pat = re.compile(rb'[\x20-\x7e]{4,}')
keys = re.compile(r'(?i)(ninjamuffin|appdata|roaming|localappdata|\.sol|funkin|keybinds?|NOTE_|FlxSave|SharedObject|getenv|USERPROFILE|userprofile|Key[0-9]|key[0-9]|six|6key|6-key|keyCount|keyNum|laneCount|numKeys|\bbind\b|bind\(|save\.bind|\.bind\b|default.*key|keyBinds)')
seen = {}
for m in pat.finditer(data):
    s = m.group().decode('ascii', 'ignore')
    if keys.search(s):
        seen[s] = seen.get(s, 0) + 1
print('distinct matches', len(seen))
for s, c in list(seen.items())[:120]:
    print(c, s[:140])
