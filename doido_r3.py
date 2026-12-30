import os, json, collections
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
S = os.path.join(ROOT, "testings", "assets", "songs")
dec = json.JSONDecoder()
for rel in [r"bopeebo\chart\easy.json", r"roses\chart\hard.json", r"dadbattle\chart\normal.json"]:
    raw = open(os.path.join(S, rel), encoding="utf-8-sig").read()
    obj, end = dec.raw_decode(raw)
    rest = raw[end:]
    print("==", rel, "len", len(raw), "first obj ends at", end, "rest length", len(rest))
    print("   rest starts:", repr(rest[:160]))
    print("   top keys:", list(obj.keys()))
    print("   rest contains '\"song\"':", '"song"' in rest, "| count of '\"notes\"' in rest:", rest.count('"notes"'))
print("== 4-element note arrays: 4th element values")
vals = collections.Counter(); ex = []
for dp, dn, fn in os.walk(S):
    for f in fn:
        if not f.endswith(".json") or "events" in f: continue
        try: d = json.load(open(os.path.join(dp, f), encoding="utf-8-sig"))
        except Exception: continue
        for sec in d.get("song", d).get("notes", []):
            for n in sec.get("sectionNotes", []):
                if len(n) == 4:
                    vals[repr(n[3])[:40]] += 1
                    if len(ex) < 3: ex.append(n)
print(vals.most_common(10))
print("examples:", ex)
