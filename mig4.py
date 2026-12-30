import os, re, collections
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
for f in ["restore.log", "build_Debug.log", "build_Release.log"]:
    t = open(os.path.join(ROOT, f), encoding="utf-8", errors="replace").read()
    print("=====", f)
    for l in t.splitlines():
        if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\)|Time Elapsed|error NU|error CS|error MSB|error NETSDK|restored|Restored|Failed)", l):
            print("  ", l.strip()[:220])
    codes = collections.Counter(re.findall(r"warning (\w+):", t))
    print("   warning codes:", dict(codes))
