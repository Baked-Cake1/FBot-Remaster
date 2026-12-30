import os, shutil, sys
ROOT = 'FBot-Remaster/FNFBot20/'
BAK = '_6keys/backup/'
os.makedirs(BAK, exist_ok=True)

def read(rel):
    raw = open(ROOT + rel, encoding='utf-8', newline='').read()
    return raw.replace('\r\n', '\n'), ('\r\n' in raw)

def apply(text, rel, edits):
    for old, new, want in edits:
        n = text.count(old)
        if n != want:
            print('ANCHOR FAIL', rel, 'found', n, 'want', want, repr(old[:90]))
            sys.exit(2)
        text = text.replace(old, new)
    return text

def write(rel, text, crlf):
    out = text.replace('\n', '\r\n') if crlf else text
    open(ROOT + rel, 'w', encoding='utf-8', newline='').write(out)

# ---- compute every edit in memory first; nothing is written until all anchors match ----
t_mf, crlf_mf = read('Bot/ModFormats.cs')
t_mf = apply(t_mf, 'Bot/ModFormats.cs', [
 ("        public static readonly string[] Variations = { VariationTheEnd, VariationDestruction };\n",
  "        public static readonly string[] Variations = { VariationTheEnd, VariationDestruction };\n\n"
  "        // Shaggy (ShaggyMod): 6-keys is its first variation. It parses the 6-lane charts (chart mania 1).\n"
  "        public const string ModShaggy = \"Shaggy\";\n"
  "        public const string Variation6Keys = \"6-keys\";\n"
  "        public static readonly string[] ShaggyVariations = { Variation6Keys };\n\n"
  "        public static string[] VariationsFor(string modName)\n"
  "        {\n"
  "            return modName == ModShaggy ? ShaggyVariations : Variations;\n"
  "        }\n\n"
  "        // True when the 6-key lanes apply: a Shaggy chart parsed with the 6-keys variation.\n"
  "        public static bool IsSixKey(string parseFormat, string modName, string variation)\n"
  "        {\n"
  "            return parseFormat == \"Mod\" && modName == ModShaggy && variation == Variation6Keys;\n"
  "        }\n", 1),
 ("            cmbMod.Items.Add(ModFormats.AflacRemastered);\n",
  "            cmbMod.Items.Add(ModFormats.AflacRemastered);\n            cmbMod.Items.Add(ModFormats.ModShaggy);\n", 1),
 ("            foreach (string v in ModFormats.Variations) cmbVariation.Items.Add(v);\n",
  "            FillVariations(cmbVariation, LastMod);\n", 1),
 ("            cmbVariation.SelectedItem = LastVariation;\n",
  "            cmbVariation.SelectedItem = LastVariation;\n"
  "            if (cmbVariation.SelectedIndex < 0) cmbVariation.SelectedIndex = 0;\n"
  "            cmbMod.SelectedIndexChanged += (s, e) => FillVariations(cmbVariation, (string)cmbMod.SelectedItem);\n", 1),
 ("        public static bool Ask(IWin32Window owner,",
  "        // Each mod has its own variation list. Keeps the current variation when the mod has it.\n"
  "        private static void FillVariations(ComboBox box, string mod)\n"
  "        {\n"
  "            string keep = box.SelectedItem as string;\n"
  "            box.Items.Clear();\n"
  "            foreach (string v in ModFormats.VariationsFor(mod)) box.Items.Add(v);\n"
  "            box.SelectedIndex = keep != null && box.Items.Contains(keep) ? box.Items.IndexOf(keep) : 0;\n"
  "        }\n\n"
  "        public static bool Ask(IWin32Window owner,", 1),
])

t_mb, crlf_mb = read('Bot/MapBot.cs')
t_mb = apply(t_mb, 'Bot/MapBot.cs', [
 ("        public string Variation { get; set; }\n        private bool warnedUnblockable = false;\n",
  "        public string Variation { get; set; }\n        private bool warnedUnblockable = false;\n\n"
  "        // Lanes per side: 4, or 6 for the Shaggy 6-keys variation (chart mania 1).\n"
  "        public int KeyCount { get; private set; } = 4;\n", 1),
 ("            PsychV1 = IsPsychV1Chart(songDir);\n",
  "            PsychV1 = IsPsychV1Chart(songDir);\n"
  "            KeyCount = ModFormats.IsSixKey(parseFormat, modName, variation) ? ReadKeyCount(songDir) : 4;\n", 1),
 ("            int type = (int)n.Type;\n            if (type < 0 || type > 7) return false;\n            bool low = type < 4;\n",
  "            int type = (int)n.Type;\n            if (type < 0 || type >= KeyCount * 2) return false;\n            bool low = type < KeyCount;\n", 1),
 ("        // Reads the chart's \"format\" field. Charts without it are legacy.\n",
  "        // Reads the chart's \"mania\" field: 1 = 6 keys. Other values stay on 4 keys, with a console warning.\n"
  "        private static int ReadKeyCount(string path)\n"
  "        {\n"
  "            try\n"
  "            {\n"
  "                JObject root = JObject.Parse(File.ReadAllText(path).TrimEnd('\\0', ' ', '\\t', '\\r', '\\n'));\n"
  "                JToken mania = root[\"song\"]?[\"mania\"] ?? root[\"mania\"];\n"
  "                int value = mania == null ? 0 : (int)mania;\n"
  "                if (value == 1) return 6;\n"
  "                if (value != 0) Form1.WriteToConsole(\"This chart has mania \" + value + \" (not 6 keys): parsed as 4 keys.\");\n"
  "                return 4;\n"
  "            }\n"
  "            catch (Exception)\n"
  "            {\n"
  "                return 4;\n"
  "            }\n"
  "        }\n\n"
  "        // Reads the chart's \"format\" field. Charts without it are legacy.\n", 1),
])

t_bot, crlf_bot = read('Bot/Bot.cs')
t_bot = apply(t_bot, 'Bot/Bot.cs', [
 ("        private readonly bool[] laneDown = new bool[4];\n"
  "        private readonly double[] laneReleaseAt = new double[4];\n"
  "        private readonly List<double>[] laneTimes = new List<double>[4];\n"
  "        private static readonly Keys[] LaneKeys = { Keys.Left, Keys.Down, Keys.Up, Keys.Right };\n",
  "        private const int MaxLanes = 6;\n"
  "        private readonly bool[] laneDown = new bool[MaxLanes];\n"
  "        private readonly double[] laneReleaseAt = new double[MaxLanes];\n"
  "        private readonly List<double>[] laneTimes = new List<double>[MaxLanes];\n"
  "        private static readonly Keys[] FourKeyLanes = { Keys.Left, Keys.Down, Keys.Up, Keys.Right };\n"
  "        private Keys[] LaneKeys = FourKeyLanes;\n"
  "        private int laneCount = 4;   // 4 normally, 6 for Shaggy 6-keys charts\n", 1),
 ("            mBot = new MapBot(songDirectory, ParseFormat, ModName, Variation);\n",
  "            mBot = new MapBot(songDirectory, ParseFormat, ModName, Variation);\n"
  "            laneCount = mBot.KeyCount;\n"
  "            LaneKeys = laneCount == 6 ? SixKeyLanes() : FourKeyLanes;\n", 1),
 ("        public void HandleNote(FNFSong.FNFNote n)\n",
  "        // 6-key lanes from the keys set in ShaggyMod's Options (see ShaggyKeys).\n"
  "        private Keys[] SixKeyLanes()\n"
  "        {\n"
  "            string source;\n"
  "            Keys[] keys = ShaggyKeys.Load6K(out source);\n"
  "            Form1.WriteToConsole(\"6-key lanes (\" + source + \"): \" + string.Join(\" \", keys));\n"
  "            return keys;\n"
  "        }\n\n"
  "        public void HandleNote(FNFSong.FNFNote n)\n", 1),
 ("            if (type < 0 || type > 7)\n            {\n                notesPlayed++;\n",
  "            if (type < 0 || type >= laneCount * 2)\n            {\n                notesPlayed++;\n", 1),
 ("            int lane = type % 4;\n", "            int lane = type % laneCount;\n", 1),
 ("                    if (type < 0 || type > 7) continue;\n                    laneTimes[type % 4].Add((double)n.Time);\n",
  "                    if (type < 0 || type >= laneCount * 2) continue;\n                    laneTimes[type % laneCount].Add((double)n.Time);\n", 1),
 ("for (int l = 0; l < 4; l++)", "for (int l = 0; l < laneCount; l++)", 5),
])

# new file: ShaggyKeys.cs
shaggy_src = open('_6keys/ShaggyKeys.cs', encoding='utf-8').read().replace('\r\n', '\n')

# ---- all anchors matched: backup, then write ----
for rel in ['Bot/ModFormats.cs', 'Bot/MapBot.cs', 'Bot/Bot.cs']:
    shutil.copy2(ROOT + rel, BAK + os.path.basename(rel))
write('Bot/ModFormats.cs', t_mf, crlf_mf)
write('Bot/MapBot.cs', t_mb, crlf_mb)
write('Bot/Bot.cs', t_bot, crlf_bot)
write('Bot/ShaggyKeys.cs', shaggy_src, True)
print('patched ModFormats.cs, MapBot.cs, Bot.cs; wrote Bot/ShaggyKeys.cs (backups in ' + BAK + ')')
