import os, json
from collections import Counter
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
chart = os.path.join(ROOT, "testings", "assets", "shared", "data", "bopeebo", "bopeebo-hard.json")
j = json.load(open(chart, encoding="utf-8-sig"))
s = j["song"]
print("format", s.get("format"), "p1", s.get("player1"), "p2", s.get("player2"), "gf", s.get("gfVersion"), "speed", s.get("speed"), "bpm", s.get("bpm"))
print("events", len(s.get("events", [])), str(s.get("events", [])[:3])[:300])
secs = s["notes"]
print("sections", len(secs), "sectionBeats sample", [sec.get("sectionBeats") for sec in secs[:5]])
allnotes = [(k, sec.get("mustHitSection"), n) for k, sec in enumerate(secs) for n in sec.get("sectionNotes", [])]
print("total entries", len(allnotes))
print("lens", Counter(len(n) for _, _, n in allnotes))
print("data>7", sum(1 for _, _, n in allnotes if n[1] > 7), "strings in slot2", sum(1 for _, _, n in allnotes if isinstance(n[2], str)))
print("first 12 sections:")
for k, sec in enumerate(secs[:12]):
    print(k, sec.get("mustHitSection"), sec.get("sectionBeats"), [n for n in sec.get("sectionNotes", [])][:8])
