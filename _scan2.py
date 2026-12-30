import json, sys, os
from collections import Counter

paths = sys.argv[1:]
for p in paths:
    p = p.replace("/", os.sep)
    print("=" * 74)
    print(p, "exists:", os.path.exists(p))
    if not os.path.exists(p):
        continue
    d = json.load(open(p, encoding="utf-8-sig"))
    if "song" not in d:
        print("  keys:", list(d.keys())[:20])
        continue
    secs = d["song"].get("notes", [])
    ann = Counter(); shapes = Counter(); types = Counter(); blocks = []
    for i, sec in enumerate(secs):
        for j, n in enumerate(sec.get("sectionNotes", [])):
            shapes[len(n)] += 1
            if len(n) >= 2:
                types[str(n[1])] += 1
            if len(n) > 3:
                ann[json.dumps(n[3:])] += 1
            if len(n) > 3 and n[3] == "Aflac Attack":
                blocks.append((i, j, n))
    print("  sections:", len(secs))
    print("  lengths:", dict(sorted(shapes.items())))
    print("  types:", dict(sorted(types.items())))
    print("  annotations:", dict(sorted(ann.items())))
    print("  Aflac Attack:", len(blocks))
    for b in blocks[:5]:
        print("    sec%-4d [%3d] %s" % (b[0], b[1], json.dumps(b[2])))
