import os, json, collections
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
S = os.path.join(ROOT, "testings", "assets", "songs")
dec = json.JSONDecoder()
nul_files = 0; other = []
for dp, dn, fn in os.walk(S):
    for f in fn:
        if not f.endswith(".json") or "events" in f: continue
        raw = open(os.path.join(dp, f), encoding="utf-8-sig").read()
        try:
            json.loads(raw); continue
        except json.JSONDecodeError:
            pass
        obj, end = dec.raw_decode(raw)
        rest = raw[end:]
        if rest.strip("\x00 \r\n\t") == "":
            nul_files += 1
        else:
            other.append((f, rest[:60]))
print("files with only NUL padding after valid JSON:", nul_files, "| other trailing junk:", other)
cnt = collections.Counter()
for dp, dn, fn in os.walk(S):
    for f in fn:
        if not f.endswith(".json") or "events" in f: continue
        try: d = json.load(open(os.path.join(dp, f), encoding="utf-8-sig"))
        except Exception:
            try: d, _ = dec.raw_decode(open(os.path.join(dp, f), encoding="utf-8-sig").read())
            except Exception: continue
        for sec in d.get("song", d).get("notes", []):
            must = sec.get("mustHitSection")
            for n in sec.get("sectionNotes", []):
                if len(n) == 4 and isinstance(n[3], str) and n[3] in ("Shoot Note", "gf note", "Hey!", "Alt Animation"):
                    cnt[(n[3], "player-side(mustHit)" if must else "opponent-side")] += 1
for k, v in sorted(cnt.items()): print(k, v)
