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
print("Form1.cs crlf=%s bom=%s" % (crlf, bom))

# 1. scan mods after the base songs are added
t = rep(t,
"""            }
            catch (Exception ee)
""",
"""                AddModSongs(txtbxDir.Text);
            }
            catch (Exception ee)
""", "scan call")

# 2. new helpers, placed before LeadingPath
t = rep(t,
"        private string LeadingPath(string path)",
r'''        // Folders inside mods\ that are Psych's stock template folders, not mods
        private static readonly string[] ModsReserved =
            { "characters", "custom_events", "custom_notetypes", "data", "images", "songs", "stages", "videos", "weeks" };

        // Psych Engine 0.4+ mods: mods\<mod>\data\<song>\<chart>.json, the same layout as assets\data.
        // mods\data is the global data folder of the mods root.
        private void AddModSongs(string gameDir)
        {
            string modsDir = Path.Combine(gameDir, "mods");
            treSngSelect.Nodes.RemoveByKey("mods");
            if (!Directory.Exists(modsDir))
                return;

            List<TreeNode> modNodes = new List<TreeNode>();
            TreeNode global = ModSongNodes(Path.Combine(modsDir, "data"), "(mods root)");
            if (global != null)
                modNodes.Add(global);

            foreach (string modDir in Directory.GetDirectories(modsDir))
            {
                string name = LeadingPath(modDir);
                if (ModsReserved.Contains(name, StringComparer.OrdinalIgnoreCase))
                    continue;
                TreeNode modNode = ModSongNodes(Path.Combine(modDir, "data"), name);
                if (modNode != null)
                    modNodes.Add(modNode);
            }

            if (modNodes.Count > 0)
                treSngSelect.Nodes.Add(new TreeNode("Mods", modNodes.ToArray()) { Name = "mods" });
        }

        // One data folder as tree nodes: dataDir\songs\<song>\ if present, else dataDir\<song>\.
        // Each chart keeps its full path in Tag so Play() loads that exact file.
        private TreeNode ModSongNodes(string dataDir, string label)
        {
            if (!Directory.Exists(dataDir))
                return null;

            string songsDir = Directory.Exists(Path.Combine(dataDir, "songs")) ? Path.Combine(dataDir, "songs") : dataDir;
            List<TreeNode> songs = new List<TreeNode>();
            foreach (string s in Directory.GetDirectories(songsDir))
            {
                List<TreeNode> charts = new List<TreeNode>();
                foreach (string file in Directory.GetFiles(s))
                    charts.Add(new TreeNode(LeadingPath(file)) { Tag = file });
                songs.Add(new TreeNode(LeadingPath(s), charts.ToArray()));
            }

            return songs.Count > 0 ? new TreeNode(label, songs.ToArray()) : null;
        }

        private string LeadingPath(string path)''', "helpers")

# 3. double-click: a song folder is not a chart
t = rep(t,
"""            WriteToConsole("Selecting " + treSngSelect.SelectedNode.Text);
""",
"""            if (treSngSelect.SelectedNode == null || treSngSelect.SelectedNode.Nodes.Count > 0)
                return;   // a song or mod folder, not a chart
            WriteToConsole("Selecting " + treSngSelect.SelectedNode.Text);
""", "dblclick")

# 4. Play(): mod charts use Tag; base-game charts keep the assets\data path
pat = r'            bot\.Load\(txtbxDir\.Text \+\n.*?SelectedNode\.Text\}"\);\n'
new_play = r'''            // mod charts store their full path in Tag; base-game charts use the assets\data layout
            string chartPath = treSngSelect.SelectedNode.Tag as string;
            if (chartPath == null)
                chartPath = txtbxDir.Text +
                     $@"\assets\data\{(Directory.Exists(txtbxDir.Text + @"\assets\data\songs") ? "songs\\" : "")}{treSngSelect.SelectedNode.Parent?.Text}\{treSngSelect.SelectedNode.Text}";
            bot.Load(chartPath);
'''
t, n = re.subn(pat, lambda m: new_play, t, count=1, flags=re.S)
assert n == 1, "Play() not found"

wr(FORM, t, bom, crlf)
print("Form1.cs patched")

# ---- build (Release) ----
r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "mods_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in out.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:240])
