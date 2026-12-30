import os, json, collections
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\testings"
S = os.path.join(ROOT, "assets", "songs")
print("== per song: files")
for name in sorted(os.listdir(S)):
    d = os.path.join(S, name)
    if not os.path.isdir(d): continue
    files = []
    for dp, dn, fn in os.walk(d):
        for f in fn:
            files.append(os.path.relpath(os.path.join(dp, f), d).replace("\\", "/"))
    print(name, len(files), sorted(files)[:14])
print("== top-level keys of each json (first 2 per song)")
for name in sorted(os.listdir(S)):
    d = os.path.join(S, name)
    if not os.path.isdir(d): continue
    js = [os.path.join(dp, f) for dp, dn, fn in os.walk(d) for f in fn if f.endswith(".json")]
    for p in sorted(js)[:2]:
        try:
            data = json.load(open(p, encoding="utf-8-sig"))
        except Exception as e:
            print("  BAD", os.path.relpath(p, S), e); continue
        keys = list(data.keys()) if isinstance(data, dict) else type(data).__name__
        print("  ", os.path.relpath(p, S), "keys:", keys)
print("== sample: useless/chart/normal.json head")
txt = open(os.path.join(S, "useless", "chart", "normal.json"), encoding="utf-8-sig").read()
print(txt[:700])
