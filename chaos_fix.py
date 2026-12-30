import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
SONG = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FridayNightFunkin", "FNFSong.cs")
CHK = os.path.join(ROOT, "fnfbot_chart_check.py")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")

def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf
def wr(p, t, bom, crlf):
    if crlf: t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))
def rep(t, old, new, label):
    c = t.count(old)
    assert c == 1, "%s: expected 1 match, got %d" % (label, c)
    return t.replace(old, new)

# ---- 1. FNFDataAPI: event notes ----
t, bom, crlf = rd(SONG)
t = rep(t,
"""                Time = ToDecimal(data[0]);
                Type = (NoteType)Convert.ToInt32(ToDecimal(data[1]));
                Length = ToDecimal(data[2]);
                Raw = data;
""",
"""                Time = ToDecimal(data[0]);
                Type = (NoteType)Convert.ToInt32(ToDecimal(data[1]));
                Raw = data;
                if (IsEventName(data[2]))
                {
                    // Psych event note, e.g. [time, -1, "Hey!", "2", ""]. Not a playable note.
                    Length = 0m;
                    IsEvent = true;
                    EventName = (string)data[2];
                }
                else
                {
                    Length = ToDecimal(data[2]);
                }
""", "ctor")
t = rep(t,
"""            public static decimal ToDecimal(object value)
""",
"""            // Slot 2 is a length for normal notes; text that is not a number is an event name.
            private static bool IsEventName(object value)
            {
                string s = value as string;
                if (s == null) return false;
                decimal ignored;
                return !decimal.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out ignored);
            }

            public static decimal ToDecimal(object value)
""", "helper")
t = rep(t,
"""            public string Annotation { get; set; } // Mod annotation, e.g. "Aflac Attack".
""",
"""            public string Annotation { get; set; } // Mod annotation, e.g. "Aflac Attack".
            public bool IsEvent { get; set; }      // Psych event note (text in slot 2), never a hit.
            public string EventName { get; set; }  // Event name for IsEvent notes, e.g. "Hey!".
""", "props")
wr(SONG, t, bom, crlf)
print("FNFSong.cs: event notes handled")

# ---- 2. checker: mirror the C# reader ----
t, bom, crlf = rd(CHK)
t = rep(t,
"""def classify_bad_note(note, bad_index, bad_value):
""",
"""def is_event_name(value):
    \"\"\"Slot 2 text that is not a number is a Psych event name (FNFNote.IsEvent).\"\"\"
    if not isinstance(value, str):
        return False
    try:
        float(value)
        return False
    except ValueError:
        return True


def classify_bad_note(note, bad_index, bad_value):
""", "checker helper")
t, n = re.subn(r"            vals = \[\]\n            for k, elem in enumerate\(note\):.*?            length = vals\[2\]\n",
'''            vals = []
            # C# reads only slots 0-2. Slot 3+ is the annotation string and is not converted.
            for k, elem in enumerate(note[:3]):
                if k == 2 and is_event_name(elem):
                    vals.append(None)
                    continue
                try:
                    vals.append(to_decimal(elem))
                except ValueError as e:
                    return {"ok": False,
                            "where": "$.song.notes[%d].sectionNotes[%d][%d]" % (i, j, k),
                            "error": str(e),
                            "kind": classify_bad_note(note, k, elem)}
            stats["notes"] += 1
            if vals[2] is None:
                # Psych event note: not a playable note, the bot never presses for it
                stats["event_notes"] += 1
                continue
            t = int(vals[1])
            length = vals[2]
''', t, flags=re.S)
assert n == 1, "checker loop not found"
t = rep(t,
"Deserialization rules were validated against the real FNFDataAPI.dll (v1.0)\nand Newtonsoft.Json 12.x that FNFBot20 ships with.",
"Matches the patched FNFDataAPI FNFNote: slot 2 text = event (skipped),\nslots 3+ = annotation (not converted).", "docstring")
wr(CHK, t, bom, crlf)
print("checker: updated")

# ---- 3. verify ----
r = subprocess.run(["python", "fnfbot_chart_check.py", os.path.join(ROOT, "testings")],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "_checker_after.txt"), "w", encoding="utf-8").write(out)
lines = out.splitlines()
for i, l in enumerate(lines):
    if l.startswith("[") and ("UNSUPPORTED" in l or "PARTIAL" in l):
        reason = next((x.strip() for x in lines[i+1:i+4] if x.strip().startswith("error")), "")
        print(l, "|", reason[:150])
    if "chaos" in l.lower() and l.startswith("["):
        print(l)
    if l.startswith("charts checked"):
        print(l)
print("checker exit", r.returncode)

r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
bo = r.stdout + r.stderr
open(os.path.join(ROOT, "chaos_build_Release.log"), "w", encoding="utf-8").write(bo)
summary = [l.strip() for l in bo.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in bo.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:240]); break
