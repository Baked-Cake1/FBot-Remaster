import os, re
B = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\FBot-Remaster\FNFBot20"
pat = re.compile(r"Stopwatch|watch|Elapsed|Ticks|Time\b|time|offset|Offset|Timer|Thread|Task|Sleep|Play\(|CheckDirectory|button2_Click|keyBot|KeyBot|class |public .*\(|private .*\(|Keys\.F", re.I)
for root, _, files in os.walk(B):
    if "obj" in root.split(os.sep) or "bin" in root.split(os.sep): continue
    for f in files:
        if not f.endswith(".cs"): continue
        p = os.path.join(root, f)
        lines = open(p, encoding="utf-8-sig", errors="replace").read().splitlines()
        print("=====", p.replace(B, "."), len(lines), "lines")
        for i, l in enumerate(lines, 1):
            if pat.search(l) and len(l) < 220:
                print("%4d| %s" % (i, l.rstrip()))
