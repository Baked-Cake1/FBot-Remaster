import os, json
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
src = open(os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FridayNightFunkin", "FNFSong.cs"), encoding="utf-8-sig").read().splitlines()
print("\n".join("%d| %s" % (i+1, l.rstrip()[:160]) for i, l in enumerate(src) if 76 <= i+1 <= 92 or 168 <= i+1 <= 200))
chart = os.path.join(ROOT, "testings", "assets", "shared", "data", "bopeebo", "bopeebo-hard.json")
raw = open(chart, encoding="utf-8-sig").read()
j = json.loads(raw)
s = j.get("song", j)
print("TOP KEYS", list(j.keys())[:20])
print("SONG KEYS", list(s.keys())[:30] if isinstance(s, dict) else type(s))
secs = s.get("notes", [])
print("sections", len(secs))
from collections import Counter
for k, sec in enumerate(secs[:6]):
    print("sec", k, "mustHit", sec.get("mustHitSection"), "keys", list(sec.keys())[:8], "notes", [n[:2] + (n[3:] if len(n) > 3 else []) for n in sec.get("sectionNotes", [])][:10])
c = Counter()
for sec in secs:
    for n in sec.get("sectionNotes", []):
        c[(sec.get("mustHitSection"), n[1])] += 1
print("(mustHit, data) counts", sorted(c.items(), key=lambda x: (str(x[0][0]), x[0][1])))
