import sys
ROOT = 'FBot-Remaster/FNFBot20/'

def load(rel):
    raw = open(ROOT + rel, encoding='utf-8', newline='').read()
    return raw.replace('\r\n', '\n'), ('\r\n' in raw)

def apply(t, rel, edits):
    for old, new, want in edits:
        n = t.count(old)
        if n != want:
            print('FAILED', rel, 'anchor count', n, 'want', want, '::', old[:90].replace('\n', '|'))
            sys.exit(2)
        t = t.replace(old, new)
    return t

out = []

t, crlf = load('Psych/PsychHook.cs')
t = apply(t, 'Psych/PsychHook.cs', [
    ("        private readonly Action<string> log;\n",
     "        private readonly Action<string> log;\n        private readonly string engineName;\n", 1),
    ("public PsychHook(string exePath, Action<string> log)",
     "public PsychHook(string exePath, Action<string> log, string engineName)", 1),
    ("            this.log = log;\n",
     "            this.log = log;\n            this.engineName = engineName;\n", 1),
    ('"searching engine memory. Enter a song in Psych Engine."',
     '"searching engine memory. Enter a song in " + engineName + "."', 2),
    ('log("Psych Hook: " + text)',
     'log(engineName + " hook: " + text)', 1),
])
out.append(('Psych/PsychHook.cs', t, crlf))

t, crlf = load('Form1.cs')
t = apply(t, 'Form1.cs', [
    ("                if (AppSettings.PsychHook) ApplyPsychHook();",
     "                if (AppSettings.PsychHook || AppSettings.FpsPlusHook) ApplyPsychHook();", 1),
    ("                    if (Path.GetFileName(file).Equals(\"events.json\", StringComparison.OrdinalIgnoreCase))\n"
     "                        continue;   // event data, not a chart\n",
     "                    if (!IsChartFile(file))\n"
     "                        continue;   // event, meta and cutscene data, not charts\n", 1),
    ("        // Song folders under one data folder as tree nodes",
     "        // Chart files only. Song folders also hold meta, event and cutscene data (FPS Plus, Psych).\n"
     "        private static bool IsChartFile(string file)\n"
     "        {\n"
     "            string name = Path.GetFileName(file);\n"
     "            if (!name.EndsWith(\".json\", StringComparison.OrdinalIgnoreCase)) return false;\n"
     "            return !name.Equals(\"events.json\", StringComparison.OrdinalIgnoreCase)\n"
     "                && !name.Equals(\"meta.json\", StringComparison.OrdinalIgnoreCase)\n"
     "                && !name.Equals(\"cutscene.json\", StringComparison.OrdinalIgnoreCase);\n"
     "        }\n\n"
     "        // Song folders under one data folder as tree nodes", 1),
])
# 1.8 layout branch: list through ListSongs (chart files only, Tag = full path) instead of every file in the folder
marker = "                // 1.8\n"
s = t.index(marker)
first = t.index("                else if (Directory.Exists($@", s)
after = t.index("\n", first) + 1
end = t.index("                else if (Directory.Exists($@", after)
new_branch = (
    "                // 1.8 (FPS Plus, Psych 0.7+): assets\\data\\songs\\<song>\\<chart>.json, listed by ListSongs\n"
    "                else if (Directory.Exists($@\"{txtbxDir.Text}\\assets\\data\\songs\"))\n"
    "                {\n"
    "                    foreach (TreeNode song in ListSongs($@\"{txtbxDir.Text}\\assets\\data\"))\n"
    "                        treSngSelect.Nodes.Add(song);\n"
    "                }\n")
t = t[:s] + new_branch + t[end:]
out.append(('Form1.cs', t, crlf))

t, crlf = load('Psych/EngineDetector.cs')  # written from new file below
out.append(None)

for item in out:
    if item is None:
        continue
    rel, text, crlf = item
    final = text.replace('\n', '\r\n') if crlf else text
    open(ROOT + rel, 'w', encoding='utf-8', newline='').write(final)
    print('patched', rel, 'crlf', crlf)

# whole-file replacements (new content written by the workspace step)
for rel, src in [('Psych/EngineDetector.cs', '_fps/new_EngineDetector.cs'),
                 ('AppSettings.cs', '_fps/new_AppSettings.cs'),
                 ('Form1.Psych.cs', '_fps/new_Form1Psych.cs'),
                 ('SettingsForm.cs', '_fps/new_SettingsForm2.cs')]:
    text = open(src, encoding='utf-8').read().replace('\r\n', '\n')
    open(ROOT + rel, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n'))
    print('wrote', rel)
