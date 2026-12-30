import json, os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "testings", "the-end")

def hittable(sec):
    mh = sec.get("mustHitSection", False)
    out = []
    for j, n in enumerate(sec.get("sectionNotes", [])):
        t = n[1]
        block = len(n) > 3 and n[3] == "Aflac Attack"
        if block:
            out.append((j, n, True))
        elif mh and 0 <= t < 4:
            out.append((j, n, False))
        elif (not mh) and 4 <= t < 8:
            out.append((j, n, False))
    return out

def run(fn):
    d = json.load(open(os.path.join(root, fn), encoding="utf-8-sig"))
    secs = d["song"]["notes"]
    offset = 25
    t = 0.0
    current = 0
    notesPPlayed = 0
    played = set()
    blocks = []
    guard = 0
    while current < len(secs):
        guard += 1
        if guard > 500000:
            print("  GUARD TRIPPED"); break
        sec = secs[current]
        hit = hittable(sec)
        if len(hit) == 0:
            current += 1; notesPPlayed = 0; continue
        if notesPPlayed >= len(hit):
            current += 1; notesPPlayed = 0; continue
        for j, n, is_block in hit:
            if (current, j) in played:
                continue
            target = n[0] - 22 - offset
            if t < target:
                t = target
            played.add((current, j))
            notesPPlayed += 1
            if is_block:
                blocks.append((current, j, n[0], t, t - n[0]))
    print("=" * 72)
    print(fn, "| block notes fired:", len(blocks))
    late = [b for b in blocks if b[4] > 5]
    print("  fired late (>5ms):", len(late))
    for b in blocks[:8]:
        print("    sec%-4d [%3d] chart=%12.3f  fired=%12.3f  delta=%+9.3f" % b)
    if len(blocks) > 8:
        print("    ...")
        for b in blocks[-3:]:
            print("    sec%-4d [%3d] chart=%12.3f  fired=%12.3f  delta=%+9.3f" % b)

run("the-end.json")
run("the-end-hard.json")
