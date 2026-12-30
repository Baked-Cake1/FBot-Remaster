import re
data = open('testings/ShaggyMod.exe', 'rb').read()
pat = re.compile(rb'[\x20-\x7e]{4,}')
keys = re.compile(r'(?i)(mania|customControls|keyCount|keyAmount|keyCnt|6K|7K|9K|\bkeys\b)')
seen = {}
for m in pat.finditer(data):
    s = m.group().decode('ascii', 'ignore')
    if keys.search(s):
        seen[s] = seen.get(s, 0) + 1
print('distinct matches', len(seen))
for s, c in list(seen.items())[:80]:
    print(c, s[:120])
