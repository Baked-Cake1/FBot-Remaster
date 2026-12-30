import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
pat = re.compile(r"pnlField|pnlPlayField|Rendering|\.offset\b|watchTime|\bconsole\b|lblVer|label1|label2|Form1\.instance|Keys\.F\d|CreateGraphics|Graphics\.|\.Invalidate|Paint|checkBox1|currentThreads|WriteToConsole")
out = []
for dp, dn, fn in os.walk(APP):
    if os.sep + "obj" in dp or os.sep + "bin" in dp or "Properties" in dp or "Input" in dp: continue
    for f in fn:
        if not f.endswith(".cs") or f.endswith(".Designer.cs"): continue
        p = os.path.join(dp, f)
        for i, l in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            if pat.search(l) and "WriteToConsole" not in l:
                out.append("%s:%d: %s" % (os.path.relpath(p, APP), i, l.strip()[:150]))
print("\n".join(out))
print("WriteToConsole callers:", sum(1 for l in out if "WriteToConsole" in l))
