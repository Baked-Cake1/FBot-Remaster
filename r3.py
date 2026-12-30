import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
L = open(os.path.join(APP, "Bot", "Bot.cs"), encoding="utf-8-sig").read().splitlines()
for i in range(122, len(L)):
    print("%d: %s" % (i + 1, L[i]))
print("==== ModFormats")
print(open(os.path.join(APP, "Bot", "ModFormats.cs"), encoding="utf-8-sig").read())
print("==== holdTimes / Human / BlockHoldMs / BlockLeadMs usage across repo")
for dp, dn, fn in os.walk(APP):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj")]
    for f in fn:
        if f.endswith(".cs"):
            p = os.path.join(dp, f)
            for i, line in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
                if re.search(r"holdTimes|Human|BlockHoldMs|BlockLeadMs|Random", line):
                    print("%s:%d %s" % (os.path.relpath(p, APP), i, line.strip()))
