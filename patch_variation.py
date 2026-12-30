import sys, shutil
ROOT = 'FBot-Remaster/FNFBot20/'

def edit(rel, edits):
    p = ROOT + rel
    raw = open(p, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    t = raw.replace('\r\n', '\n')
    for old, new in edits:
        n = t.count(old)
        if n != 1:
            print('FAILED', rel, 'anchor count', n, '::', old[:80].replace('\n', '|'))
            return None
        t = t.replace(old, new)
    return (p, t, crlf, len(edits))

jobs = []
jobs.append(edit('Bot/MapBot.cs', [
 ("        public string ModName { get; set; }\n",
  "        public string ModName { get; set; }\n        public string Variation { get; set; }\n"),
 ("        public MapBot(string songDir, string parseFormat, string modName)",
  "        public MapBot(string songDir, string parseFormat, string modName, string variation)"),
 ("            ModName = modName;\n",
  "            ModName = modName;\n            Variation = variation;\n"),
 ("return ModFormats.IsBlockNote(n, ParseFormat, ModName);",
  "return ModFormats.IsBlockNote(n, ParseFormat, ModName, Variation);"),
 ("                else if (IsPlayerNote(sect, n))\n                    notes.Add(n);",
  "                else if (IsPlayerNote(sect, n))\n                {\n                    if (!ModFormats.IsHazardNote(n, ParseFormat, ModName, Variation))   // death notes are never pressed\n                        notes.Add(n);\n                }"),
 ("        // Which side a note belongs to.",
  "        // Destruction's death notes on the player's side. Drawn in red on the playfield, never pressed.\n"
  "        public List<FNFSong.FNFNote> GetHazardNotes(FNFSong.FNFSection sect)\n"
  "        {\n"
  "            List<FNFSong.FNFNote> hazards = new List<FNFSong.FNFNote>();\n"
  "            foreach (FNFSong.FNFNote n in sect.Notes)\n"
  "            {\n"
  "                if (!n.IsEvent && ModFormats.IsHazardNote(n, ParseFormat, ModName, Variation) && IsPlayerNote(sect, n))\n"
  "                    hazards.Add(n);\n"
  "            }\n"
  "            return hazards;\n"
  "        }\n\n"
  "        // Which side a note belongs to."),
]))

jobs.append(edit('Bot/Bot.cs', [
 ("        public string ModName { get; set; }\n",
  "        public string ModName { get; set; }\n        public string Variation { get; set; }\n"),
 ("public void SetParseFormat(string parseFormat, string modName)",
  "public void SetParseFormat(string parseFormat, string modName, string variation)"),
 ("            ModName = modName;\n",
  "            ModName = modName;\n            Variation = variation;\n"),
 ('" (" + modName + ")" : ""',
  '" (" + modName + " / " + variation + ")" : ""'),
 ("mBot = new MapBot(songDirectory, ParseFormat, ModName);",
  "mBot = new MapBot(songDirectory, ParseFormat, ModName, Variation);"),
 ("rBot.ListNotes(mBot.GetHitNotes(sect))",
  "rBot.ListNotes(mBot.GetHitNotes(sect), mBot.GetHazardNotes(sect))"),
 ("return ModFormats.IsBlockNote(n, ParseFormat, ModName);",
  "return ModFormats.IsBlockNote(n, ParseFormat, ModName, Variation);"),
]))

jobs.append(edit('Form1.cs', [
 ("            string modName;\n",
  "            string modName;\n            string variation;\n"),
 ("out parseFormat, out modName))",
  "out parseFormat, out modName, out variation))"),
 ("bot.SetParseFormat(parseFormat, modName);",
  "bot.SetParseFormat(parseFormat, modName, variation);"),
]))

jobs.append(edit('UI/Theme.cs', [
 ("        // ---------- controls ----------",
  "        // Destruction's death note: a red rounded tile with a white X. Shape and colour only.\n"
  "        public static void DrawHazard(Graphics g, Rectangle r)\n"
  "        {\n"
  "            g.SmoothingMode = SmoothingMode.AntiAlias;\n"
  "            using (GraphicsPath p = RoundRect(r, 6))\n"
  "            using (SolidBrush fill = new SolidBrush(Danger))\n"
  "                g.FillPath(fill, p);\n"
  "            float m = r.Width * 0.3f;\n"
  "            using (Pen pen = new Pen(Color.White, 2.5f))\n"
  "            {\n"
  "                pen.StartCap = LineCap.Round;\n"
  "                pen.EndCap = LineCap.Round;\n"
  "                g.DrawLine(pen, r.X + m, r.Y + m, r.Right - m, r.Bottom - m);\n"
  "                g.DrawLine(pen, r.Right - m, r.Y + m, r.X + m, r.Bottom - m);\n"
  "            }\n"
  "        }\n\n"
  "        // ---------- controls ----------"),
]))

jobs.append(edit('Bot/RenderBot.cs', [
 ("using FridayNightFunkin;\n",
  "using FridayNightFunkin;\nusing FNFBot20.UI;\n"),
 ("        public void ListNotes(List<FNFSong.FNFNote> notes)",
  "        public void ListNotes(List<FNFSong.FNFNote> notes, List<FNFSong.FNFNote> hazards = null)"),
 ("            }\n            catch (Exception e)",
  "                if (hazards != null)\n                    foreach (FNFSong.FNFNote h in hazards) ListHazard(h);\n            }\n            catch (Exception e)"),
 ("        public static float remapToRange",
  "        // Destruction's death note: a red tile on its lane, so it reads apart from the arrows.\n"
  "        private void ListHazard(FNFSong.FNFNote n)\n"
  "        {\n"
  "            double y = Math.Floor(remapToRange(float.Parse(n.Time.ToString()), 0,\n"
  "                (float)16 * stepCrochet, 0, Form1.pnlField.Height)) % Form1.pnlField.Height;\n"
  "            int lane = (int)n.Type % 4;\n"
  "            Panel mark = new Panel();\n"
  "            mark.Size = new Size(26, 26);\n"
  "            mark.Location = new Point(lane * 32 + 3, (int)y + 3);\n"
  "            mark.BackColor = Theme.Stage;\n"
  "            mark.Paint += (s, e) => Theme.DrawHazard(e.Graphics, new Rectangle(0, 0, mark.Width, mark.Height));\n"
  "            if (Form1.pnlField.InvokeRequired)\n"
  "                Form1.pnlField.BeginInvoke((MethodInvoker)delegate\n"
  "                {\n"
  "                    Form1.pnlField.Controls.Add(mark);\n"
  "                    mark.BringToFront();\n"
  "                });\n"
  "            else\n"
  "            {\n"
  "                Form1.pnlField.Controls.Add(mark);\n"
  "                mark.BringToFront();\n"
  "            }\n"
  "        }\n\n"
  "        public static float remapToRange"),
]))

if any(j is None for j in jobs):
    print('NOTHING WRITTEN: fix anchors first'); sys.exit(2)

for p, t, crlf, n in jobs:
    out = t.replace('\n', '\r\n') if crlf else t
    open(p, 'w', encoding='utf-8', newline='').write(out)
    print('patched', p, 'edits', n, 'crlf', crlf)

raw = open('_variation/new_ModFormats.cs', encoding='utf-8').read().replace('\r\n', '\n')
open(ROOT + 'Bot/ModFormats.cs', 'w', encoding='utf-8', newline='').write(raw.replace('\n', '\r\n'))
print('wrote ModFormats.cs')
