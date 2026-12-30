import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
p = os.path.join(APP, "Bot", "MapBot.cs")
print("==== MapBot.cs")
L = open(p, encoding="utf-8-sig").read().splitlines()
for i, l in enumerate(L, 1): print("%d: %s" % (i, l))
print("==== checker head")
c = open(os.path.join(ROOT, "fnfbot_chart_check.py"), encoding="utf-8").read().splitlines()
for i, l in enumerate(c[:60], 1): print("%d: %s" % (i, l))
print("==== usages of GetHitNotes / Notes")
for dp, dn, fn in os.walk(APP):
    if "\\obj" in dp or "\\bin" in dp: continue
    for f in fn:
        if f.endswith(".cs"):
            q = os.path.join(dp, f)
            for i, l in enumerate(open(q, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
                if "GetHitNotes" in l or ".Notes" in l or "IsEvent" in l:
                    print("  %s:%d: %s" % (os.path.relpath(q, APP), i, l.strip()[:160]))
