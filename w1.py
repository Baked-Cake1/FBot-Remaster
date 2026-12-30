import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
SKIP = {"bin", "obj", "_migration_backup_net8", "packages", ".git", ".vs", ".idea"}
print("## every mention of OnKeyUnpressed / OnKeyPressed / catch (Exception")
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith(".cs"): continue
        p = os.path.join(dp, f)
        for i, line in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            if re.search(r"OnKeyUnpressed|OnKeyPressed|catch \(Exception", line):
                print("%s:%d: %s" % (os.path.relpath(p, ROOT), i, line.strip()))
print("## KeyBot.cs lines 1-40")
L = open(os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "Bot", "KeyBot.cs"), encoding="utf-8-sig").read().splitlines()
for i in range(0, 40): print("%d: %s" % (i + 1, L[i]))
print("## KeyBot.cs lines 98-145")
for i in range(97, 145): print("%d: %s" % (i + 1, L[i]))
