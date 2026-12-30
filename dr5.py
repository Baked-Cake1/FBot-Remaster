import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
p = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FridayNightFunkin", "FNFSong.cs")
L = open(p, encoding="utf-8-sig").read().splitlines()
for i, l in enumerate(L[:60], 1): print("%d: %s" % (i, l))
print("... total", len(L))
print("== Song.cs LoadSong line:")
for i, l in enumerate(open(os.path.join(os.path.dirname(p), "Json", "Song.cs"), encoding="utf-8-sig").read().splitlines(), 1):
    if "ReadAllText" in l: print(i, l)
