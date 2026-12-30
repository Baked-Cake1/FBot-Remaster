import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
API = os.path.join(ROOT, "FNFDataAPI")
for dp, dn, fn in os.walk(API):
    if any(x in dp for x in ("bin", "obj")): continue
    for f in fn:
        if f.endswith(".cs"):
            p = os.path.join(dp, f)
            lines = open(p, encoding="utf-8-sig", errors="replace").read().splitlines()
            for i, l in enumerate(lines, 1):
                if re.search(r"mustHit|MustHit|sectionNotes|NoteType|Type\s*=|\"type\"|\"noteType\"|% ?4|Psych|psych|JsonProperty|class FNF", l):
                    print("%s:%d| %s" % (os.path.relpath(p, ROOT), i, l.rstrip()[:170]))
# sample chart
for dp, dn, fn in os.walk(os.path.join(ROOT, "FBot-Remaster", "FNFBot20")):
    pass
for dp, dn, fn in os.walk(os.path.join(ROOT, "testings")):
    for f in fn:
        if f.lower() == "bopeebo-hard.json":
            print("CHART", os.path.join(dp, f), os.path.getsize(os.path.join(dp, f)))
