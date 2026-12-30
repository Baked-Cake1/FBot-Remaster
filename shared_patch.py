import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
FORM = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "Form1.cs")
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

t, bom, crlf = rd(FORM)

# 1. base-game scan: assets\shared\data first (Psych 1.0), then the old layouts
t = rep(t,
"""                // 1.8
                if (Directory.Exists($@"{txtbxDir.Text}\\assets\\data\\songs"))
""",
"""                // Psych 1.0+: assets\\shared\\data\\<song>\\ (flat)
                string sharedData = Path.Combine(txtbxDir.Text, "assets", "shared", "data");
                if (Directory.Exists(sharedData))
                {
                    foreach (TreeNode song in ListSongs(sharedData))
                        treSngSelect.Nodes.Add(song);
                }
                // 1.8
                else if (Directory.Exists($@"{txtbxDir.Text}\\assets\\data\\songs"))
""", "base scan")

# 2. shared helper for song folders; mods reuse it
t, n = re.subn(r"        // One data folder as tree nodes.*?return songs\.Count > 0 \? new TreeNode\(label, songs\.ToArray\(\)\) : null;\n        \}\n",
lambda m: r'''        // Song folders under one data folder as tree nodes: dataDir\songs\<song>\ if present, else dataDir\<song>\.
        // Each chart keeps its full path in Tag so Play() loads that exact file.
        private List<TreeNode> ListSongs(string dataDir)
        {
            List<TreeNode> songs = new List<TreeNode>();
            string songsDir = Directory.Exists(Path.Combine(dataDir, "songs")) ? Path.Combine(dataDir, "songs") : dataDir;
            foreach (string s in Directory.GetDirectories(songsDir))
            {
                List<TreeNode> charts = new List<TreeNode>();
                foreach (string file in Directory.GetFiles(s))
                    charts.Add(new TreeNode(LeadingPath(file)) { Tag = file });
                songs.Add(new TreeNode(LeadingPath(s), charts.ToArray()));
            }
            return songs;
        }

        // One mod's data folder as a single labelled node, or null if it has no songs.
        private TreeNode ModSongNodes(string dataDir, string label)
        {
            if (!Directory.Exists(dataDir))
                return null;
            List<TreeNode> songs = ListSongs(dataDir);
            return songs.Count > 0 ? new TreeNode(label, songs.ToArray()) : null;
        }
''', t, count=1, flags=re.S)
assert n == 1, "helper block not found"

wr(FORM, t, bom, crlf)
print("Form1.cs patched")

r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "shared_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in out.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:240])
