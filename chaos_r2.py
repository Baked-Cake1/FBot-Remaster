import os, json, subprocess, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
T = os.path.join(ROOT, "testings")
print("== checker")
r = subprocess.run(["python", "fnfbot_chart_check.py", T], capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
for l in out.splitlines():
    if re.search(r"chaos|Chaos|Total|supported|unsupported|Summary", l, re.I): print(l[:300])
print("== hey grep")
for dp, dn, fn in os.walk(T):
    for f in fn:
        p = os.path.join(dp, f)
        try: s = open(p, encoding="utf-8", errors="replace").read()
        except Exception: continue
        for m in re.finditer(r"Hey", s):
            print(os.path.relpath(p, T), s[max(0,m.start()-120):m.end()+80].replace("\n"," "))
            break
print("== chaos.json keys/shape")
d = json.load(open(os.path.join(T, "chaos", "chaos.json"), encoding="utf-8"))
s = d.get("song", d)
print("top keys:", list(d.keys())[:10])
print("song keys:", list(s.keys()) if isinstance(s, dict) else type(s))
secs = s.get("notes") if isinstance(s, dict) else None
print("sections:", len(secs) if secs else None)
types = {}
samples = []
for sec in secs or []:
    for n in sec.get("sectionNotes", []):
        t = type(n[1]).__name__ + ":" + str(n[1])
        types[str(type(n[1]).__name__) + ":" + str(n[1])[:30]] = types.get(str(type(n[1]).__name__) + ":" + str(n[1])[:30], 0) + 1
        if len(n) != 4 or not isinstance(n[1], (int, float)) or n[1] >= 8:
            if len(samples) < 12: samples.append(n)
print("note type counts (first 30):", sorted(types.items(), key=lambda x:-x[1])[:30])
print("odd notes:", samples)
print("== script.lua head")
print(open(os.path.join(T, "chaos", "script.lua"), encoding="utf-8", errors="replace").read()[:2500])
