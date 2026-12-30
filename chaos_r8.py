import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
base = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FridayNightFunkin")
for rel in ["FNFSong.cs", r"Json\Note.cs", r"Json\Song.cs"]:
    p = os.path.join(base, rel)
    print("==== %s" % rel)
    print(open(p, encoding="utf-8-sig", errors="replace").read())
