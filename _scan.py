import json, os
from collections import Counter

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "testings", "the-end")
for f in ["the-end.json", "the-end-hard.json", "the-end-easy.json"]:
    p = os.path.join(root, f)
    d = json.load(open(p, encoding="utf-8-sig"))
    secs = d["song"]["notes"]
    print("=" * 72)
    print(f, "| sections", len(secs))
    ann = Counter()
    shapes = Counter()
    types = Counter()
    aflac = []
    for i, sec in enumerate(secs):
        for j, n in enumerate(sec.get("sectionNotes", [])):
            shapes[len(n)] += 1
            if len(n) >= 2:
                types[str(n[1])] += 1
            if len(n) > 3:
                ann[json.dumps(n[3:])] += 1
            if len(n) > 3 and n[3] == "Aflac Attack":
                aflac.append((i, j, n, sec.get("mustHitSection")))
    print("  note array lengths:", dict(sorted(shapes.items())))
    print("  note types:", dict(sorted(types.items())))
    print("  annotations:", dict(sorted(ann.items())))
    print("  Aflac Attack count:", len(aflac))
    for i, j, n, mh in aflac[:6]:
        print("    sec%-3d [%d] mustHit=%s  %s" % (i, j, mh, json.dumps(n)))
    if len(aflac) > 6:
        print("    ...")
        for i, j, n, mh in aflac[-3:]:
            print("    sec%-3d [%d] mustHit=%s  %s" % (i, j, mh, json.dumps(n)))
    # show the section around the first Aflac note in full
    if aflac:
        i0 = aflac[0][0]
        print("  --- section %d full ---" % i0)
        for j, n in enumerate(secs[i0].get("sectionNotes", [])):
            print("    [%d] mustHit=%s %s" % (j, secs[i0].get("mustHitSection"), json.dumps(n)))
