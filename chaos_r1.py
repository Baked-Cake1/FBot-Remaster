import os, json, glob
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
T = os.path.join(ROOT, "testings")
for dp, dn, fn in os.walk(T):
    for f in sorted(fn):
        p = os.path.join(dp, f)
        print(os.path.relpath(p, T), os.path.getsize(p))
