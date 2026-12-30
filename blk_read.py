import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
def show(path, a, b):
    L = open(path, encoding="utf-8-sig").read().splitlines()
    print("==== %s" % os.path.basename(path))
    for i in range(a - 1, min(b, len(L))):
        print("%d: %s" % (i + 1, L[i]))
show(os.path.join(APP, "Bot", "ModFormats.cs"), 1, 60)
bot = os.path.join(APP, "Bot", "Bot.cs")
L = open(bot, encoding="utf-8-sig").read().splitlines()
hits = [i + 1 for i, l in enumerate(L) if any(k in l for k in ["offset", "watch ", "watch=", "Stopwatch", "blockClock", "Block(", "BlockRelease", "BlockLeadMs", "FireBiasMs", "blockReleaseAt", "blockDown", "IsBlockNote(n)"])]
print("hits:", hits)
