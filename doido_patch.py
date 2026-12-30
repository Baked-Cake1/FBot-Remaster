import os, re, json, subprocess, collections
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
DATA = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FridayNightFunkin")
SLN = os.path.join(APP, "..", "FNFBot20.sln")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")
SONGDIR = os.path.join(ROOT, "testings", "assets", "songs")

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

# ---- FNFDataAPI: trailing NUL padding, event-like markers ----
p = os.path.join(DATA, "FNFSong.cs")
t, bom, crlf = rd(p)
t = rep(t, "            dataRoot = JsonConvert.DeserializeObject<Song.Root>(File.ReadAllText(songPath));\n",
"""            // Doido charts can end with \\0 padding after the JSON; strip it (and trailing whitespace) first.
            dataRoot = JsonConvert.DeserializeObject<Song.Root>(File.ReadAllText(songPath).TrimEnd('\\0', ' ', '\\t', '\\r', '\\n'));
""", "fnfsong read")
t = rep(t, "                Annotation = data.Count > 3 && data[3] is string ? (string)data[3] : null;\n",
"""                Annotation = data.Count > 3 && data[3] is string ? (string)data[3] : null;
                // Doido marker notes; they are events, not player notes.
                if (Annotation == "Shoot Note" || Annotation == "gf note")
                    IsEvent = true;
""", "annotation event")
wr(p, t, bom, crlf)
p = os.path.join(DATA, "Json", "Song.cs")
t, bom, crlf = rd(p)
t = rep(t, "            return JsonConvert.DeserializeObject<Root>(File.ReadAllText(filePath));\n",
"            return JsonConvert.DeserializeObject<Root>(File.ReadAllText(filePath).TrimEnd('\\0', ' ', '\\t', '\\r', '\\n'));\n", "song.cs")
wr(p, t, bom, crlf)
print("FNFDataAPI patched")

# ---- MapBot: skip event-like notes ----
p = os.path.join(APP, "Bot", "MapBot.cs")
t, bom, crlf = rd(p)
t = rep(t, "                if (IsBlockNote(n))\n                    notes.Add(n);\n",
"""                if (n.IsEvent)
                    continue;   // Psych event lines and Doido Shoot Note / gf note markers
                if (IsBlockNote(n))
                    notes.Add(n);
""", "mapbot")
wr(p, t, bom, crlf)
print("MapBot patched")

# ---- Form1: Doido scan, events.json skipped, missing assets\data no longer throws ----
p = os.path.join(APP, "Form1.cs")
t, bom, crlf = rd(p)
t = rep(t, r'''                else
                    foreach (string s in Directory.GetDirectories($@"{txtbxDir.Text}\assets\data"))''',
r'''                else if (Directory.Exists($@"{txtbxDir.Text}\assets\data"))
                    foreach (string s in Directory.GetDirectories($@"{txtbxDir.Text}\assets\data"))''', "legacy guard")
t = rep(t, "                AddModSongs(txtbxDir.Text);\n",
r'''                // Doido engine: assets\songs\<song>\chart\<difficulty>.json (audio lives in audio\)
                string doidoSongs = Path.Combine(txtbxDir.Text, "assets", "songs");
                if (Directory.Exists(doidoSongs))
                {
                    foreach (TreeNode song in ListDoidoSongs(doidoSongs))
                        treSngSelect.Nodes.Add(song);
                }
                AddModSongs(txtbxDir.Text);
''', "doido call")
t = rep(t, "                foreach (string file in Directory.GetFiles(s))\n                    charts.Add(new TreeNode(LeadingPath(file)) { Tag = file });\n",
r'''                foreach (string file in Directory.GetFiles(s))
                {
                    if (Path.GetFileName(file).Equals("events.json", StringComparison.OrdinalIgnoreCase))
                        continue;   // event data, not a chart
                    charts.Add(new TreeNode(LeadingPath(file)) { Tag = file });
                }
''', "events skip")
t = rep(t, "        // Song folders under one data folder as tree nodes:",
r'''        // Doido engine: songs\<song>\chart\*.json. Folders without a chart\ subfolder (audio-only) are skipped.
        private List<TreeNode> ListDoidoSongs(string songsDir)
        {
            List<TreeNode> songs = new List<TreeNode>();
            foreach (string s in Directory.GetDirectories(songsDir))
            {
                string chartDir = Path.Combine(s, "chart");
                if (!Directory.Exists(chartDir))
                    continue;
                List<TreeNode> charts = new List<TreeNode>();
                foreach (string file in Directory.GetFiles(chartDir, "*.json"))
                {
                    if (Path.GetFileName(file).Equals("events.json", StringComparison.OrdinalIgnoreCase))
                        continue;
                    charts.Add(new TreeNode(LeadingPath(file)) { Tag = file });
                }
                if (charts.Count > 0)
                    songs.Add(new TreeNode(LeadingPath(s), charts.ToArray()));
            }
            return songs;
        }

        // Song folders under one data folder as tree nodes:''', "doido helper")
wr(p, t, bom, crlf)
print("Form1 patched")

# ---- checker: same rules as the reader ----
p = os.path.join(ROOT, "fnfbot_chart_check.py")
t, bom, crlf = rd(p)
t = rep(t, "            data = json.load(fh)\n",
        r'''            data = json.loads(fh.read().rstrip("\x00 \t\r\n"))   # Doido \0 padding
''', "checker trim")
t = rep(t, "            if vals[2] is None:\n",
r'''            if len(note) > 3 and note[3] in ("Shoot Note", "gf note"):
                stats["event_notes"] += 1   # Doido marker notes: not player notes
                continue
            if vals[2] is None:
''', "checker markers")
wr(p, t, bom, crlf)
print("checker patched")

# ---- static parse check of the Doido charts (read-only) ----
dec = json.JSONDecoder()
def load(path):
    raw = open(path, encoding="utf-8-sig").read().rstrip("\x00 \t\r\n")
    return json.loads(raw)
NUM = (int, float); problems = collections.Counter(); files = 0; bad = []
for dp, dn, fn in os.walk(SONGDIR):
    if os.sep + "chart" not in dp: continue
    for f in fn:
        if not f.endswith(".json") or f.lower() == "events.json": continue
        path = os.path.join(dp, f); files += 1
        try:
            root = load(path)
        except Exception as e:
            bad.append((path, str(e))); continue
        song = root.get("song") if isinstance(root, dict) else None
        if not isinstance(song, dict):
            bad.append((path, "no song object")); continue
        spec = {"player1": "str", "player2": "str", "speed": "num", "needsVoices": "bool",
                "song": "str", "notes": "list", "bpm": "num"}
        for k, kind in spec.items():
            if k not in song: continue
            v = song[k]
            if v is None: problems["null " + k] += 1
            elif kind == "num" and not isinstance(v, NUM): problems["non-number " + k] += 1
            elif kind == "str" and not isinstance(v, str): problems["non-string " + k] += 1
            elif kind == "list" and not isinstance(v, list): problems["non-list " + k] += 1
            elif kind == "bool" and not isinstance(v, (bool, int, str)): problems["non-bool " + k] += 1
        for sec in song.get("notes", []):
            if not isinstance(sec, dict): problems["section not object"] += 1; continue
            for k, kind in {"mustHitSection": "bool", "typeOfSection": "num", "lengthInSteps": "num", "sectionNotes": "list"}.items():
                if k in sec:
                    v = sec[k]
                    if v is None and k != "typeOfSection": problems["null section." + k] += 1
                    elif kind == "num" and v is not None and not isinstance(v, NUM): problems["non-number section." + k] += 1
                    elif kind == "list" and not isinstance(v, list): problems["non-list section." + k] += 1
            for n in sec.get("sectionNotes", []):
                if not isinstance(n, list) or len(n) < 3: problems["short note"] += 1; continue
                if not isinstance(n[0], NUM) or not isinstance(n[1], NUM) or not isinstance(n[2], NUM):
                    problems["non-numeric note slot 0-2"] += 1
report = ["doido chart files (non-events): %d" % files, "load failures: %d" % len(bad)]
report += ["  " + b[0] + " :: " + b[1] for b in bad]
report += ["type problems: " + (json.dumps(dict(problems)) if problems else "none")]
open(os.path.join(ROOT, "doido_parse_check.txt"), "w", encoding="utf-8").write("\n".join(report) + "\n")
print("\n".join(report))

r = subprocess.run(["python", "fnfbot_chart_check.py", SONGDIR], capture_output=True, text=True, cwd=ROOT)
cout = r.stdout + r.stderr
open(os.path.join(ROOT, "_doido_checker_after.txt"), "w", encoding="utf-8").write(cout)
print([l for l in cout.splitlines() if l.startswith("charts checked")])
print("unsupported:", [l for l in cout.splitlines() if l.startswith("[UNSUPPORTED]")])

r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
bo = r.stdout + r.stderr
open(os.path.join(ROOT, "doido_build_Release.log"), "w", encoding="utf-8").write(bo)
summary = [l.strip() for l in bo.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in bo.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:260])
