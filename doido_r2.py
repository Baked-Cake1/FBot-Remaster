import os, json, subprocess, collections, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
S = os.path.join(ROOT, "testings", "assets", "songs")
r = subprocess.run(["python", "fnfbot_chart_check.py", S], capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "_doido_checker.txt"), "w", encoding="utf-8").write(out)
print("== checker verdicts")
lines = out.splitlines()
for i, l in enumerate(lines):
    if l.startswith("["):
        reason = next((x.strip() for x in lines[i+1:i+3] if x.strip().startswith(("error", "warn", "note"))), "")
        print(l, "|", reason[:140])
print([l for l in lines if l.startswith("charts checked")])
print("== trailing text after JSON in the bad files")
for dp, dn, fn in os.walk(S):
    for f in fn:
        if not f.endswith(".json"): continue
        p = os.path.join(dp, f)
        raw = open(p, encoding="utf-8-sig").read()
        try:
            json.loads(raw)
        except json.JSONDecodeError as e:
            tail = raw[e.pos:e.pos + 120].replace("\n", "\\n").replace("\t", "\\t")
            print(os.path.relpath(p, S), "| err:", e.msg, "| at", e.pos, "| tail:", tail[:120])
print("== note type / field summary, normal charts")
types = collections.Counter(); extra_len = collections.Counter(); keys = collections.Counter()
for dp, dn, fn in os.walk(S):
    for f in fn:
        if not f.endswith(".json") or "events" in f: continue
        try: d = json.load(open(os.path.join(dp, f), encoding="utf-8-sig"))
        except Exception: continue
        song = d.get("song", d)
        for k in song.keys(): keys[k] += 1
        for sec in song.get("notes", []):
            for n in sec.get("sectionNotes", []):
                extra_len[len(n)] += 1
                types[str(n[1]) if len(n) > 1 else "?"] += 1
print("note array lengths:", dict(extra_len))
print("note types:", sorted(types.items(), key=lambda x: -x[1])[:20])
print("song keys:", dict(keys))
print("== events.json sample")
print(open(os.path.join(S, "useless", "chart", "events.json"), encoding="utf-8-sig").read()[:400])
