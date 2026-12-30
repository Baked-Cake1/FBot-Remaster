import os, json, subprocess, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
T = os.path.join(ROOT, "testings")
r = subprocess.run(["python", "fnfbot_chart_check.py", T], capture_output=True, text=True, cwd=ROOT)
open(os.path.join(ROOT, "_chaos_checker.txt"), "w", encoding="utf-8").write(r.stdout + "\n[stderr]\n" + r.stderr)
print("checker exit", r.returncode, "lines", len((r.stdout).splitlines()))
print("== checker lines mentioning chaos/hey/unsupported:")
for l in (r.stdout + r.stderr).splitlines():
    if re.search(r"chaos|hey|unsupp|summary|total|supported", l, re.I):
        print("  " + l[:260])
print("== Hey! event notes in chaos chart")
d = json.load(open(os.path.join(T, "chaos", "chaos.json"), encoding="utf-8"))["song"]
for si, sec in enumerate(d["notes"]):
    for n in sec.get("sectionNotes", []):
        if n[1] == -1 or (len(n) > 2 and isinstance(n[2], str)):
            print("  sec", si, "mustHit", sec.get("mustHitSection"), "raw", json.dumps(n))
            break
print("== C# references to Hey / event / -1 handling")
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
for dp, dn, fn in os.walk(os.path.join(ROOT, "FBot-Remaster")):
    if "Resources.Designer" in dp or "\\obj" in dp or "\\bin" in dp: continue
    for f in fn:
        if not f.endswith(".cs"): continue
        p = os.path.join(dp, f)
        for i, l in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            if re.search(r"Hey|Play Animation|Event|-1|Unsupported|not supported|Exception\(", l):
                print("  %s:%d: %s" % (os.path.relpath(p, ROOT), i, l.strip()[:200]))
