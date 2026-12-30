import os, re, json
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
T = os.path.join(ROOT, "testings")
print("== string tokens per chart (slot2/slot3 non-numeric)")
for f in ["chaos/chaos.json", "chaos/chaos-easy.json", "chaos/chaos-hard.json", "tutorial/events.json"]:
    s = open(os.path.join(T, f), encoding="utf-8-sig").read()
    print(f, "Hey!:", s.count('"Hey!"'), "Alt Animation:", s.count('"Alt Animation"'), "flip:", s.count('"flip"'))
base = os.path.join(ROOT, "FBot-Remaster", "FNFDataAPI", "FNFDataAPI")
for rel in [r"FridayNightFunkin\FNFSong.cs", r"Json\Note.cs"]:
    p = os.path.join(base, rel)
    print("==== %s (%d bytes)" % (rel, os.path.getsize(p)))
    txt = open(p, encoding="utf-8-sig", errors="replace").read()
    print(txt[:7000])
