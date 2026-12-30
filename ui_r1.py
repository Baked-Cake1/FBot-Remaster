import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
pat = re.compile(r"pnlField|pnlPlayField|Rendering|\.offset|watchTime|console\b|rchConsole|lblVer|label1|label2|Form1\.instance|KeyDown|KeyUp|Keys\.F\d|\bF[123]\b|CreateGraphics|Graphics|\.Invalidate|Paint|checkBox1|offset\s*=|currentThreads")
for dp, dn, fn in os.walk(APP):
    if os.sep + "obj" in dp or os.sep + "bin" in dp or "Properties" in dp: continue
    for f in fn:
        if not f.endswith(".cs") or f.endswith(".Designer.cs"): continue
        p = os.path.join(dp, f)
        for i, l in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            if pat.search(l):
                print("%s:%d: %s" % (os.path.relpath(p, APP), i, l.strip()[:170]))
print("==== Form1.cs 160-end")
L = open(os.path.join(APP, "Form1.cs"), encoding="utf-8-sig").read().splitlines()
for i in range(159, len(L)):
    print("%d: %s" % (i + 1, L[i]))
