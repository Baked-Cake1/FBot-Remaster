import os, shutil, sys
ROOT = 'FBot-Remaster/FNFBot20/'
BAK = '_79keys/backup/'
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

def slice_replace(text, rel, start_marker, end_marker, new):
    if text.count(start_marker) != 1 or text.count(end_marker) != 1:
        print('SLICE FAIL', rel, repr(start_marker[:60]), text.count(start_marker), text.count(end_marker))
        sys.exit(2)
    s = text.index(start_marker)
    e = text.index(end_marker)
    if e <= s:
        print('SLICE ORDER FAIL', rel)
        sys.exit(2)
    return text[:s] + new + text[e:]

def write(rel, text, crlf):
    out = text.replace('\n', '\r\n') if crlf else text
    open(ROOT + rel, 'w', encoding='utf-8', newline='').write(out)

# ---------- ModFormats.cs ----------
t_mf, crlf_mf = read('Bot/ModFormats.cs')
t_mf = slice_replace(t_mf, 'Bot/ModFormats.cs',
  "        // Shaggy (ShaggyMod): 6-keys is its first variation.",
  "        // Aflac Attack timing.",
  "        // Shaggy (ShaggyMod). The variation is the key count it is meant for; the chart's own\n"
  "        // \"mania\" field decides the lanes it is parsed with (see MapBot).\n"
  "        public const string ModShaggy = \"Shaggy\";\n"
  "        public const string Variation6Keys = \"6-keys\";\n"
  "        public const string Variation7Keys = \"7-keys\";\n"
  "        public const string Variation9Keys = \"9-keys\";\n"
  "        public static readonly string[] ShaggyVariations = { Variation6Keys, Variation7Keys, Variation9Keys };\n\n"
  "        public static string[] VariationsFor(string modName)\n"
  "        {\n"
  "            return modName == ModShaggy ? ShaggyVariations : Variations;\n"
  "        }\n\n"
  "        // Key count a Shaggy variation is for: 6, 7 or 9.\n"
  "        public static int VariationKeys(string variation)\n"
  "        {\n"
  "            if (variation == Variation7Keys) return 7;\n"
  "            if (variation == Variation9Keys) return 9;\n"
  "            return 6;\n"
  "        }\n\n"
  "        // True for any Shaggy chart parse. Lanes come from the chart, keys from the save.\n"
  "        public static bool IsShaggy(string parseFormat, string modName)\n"
  "        {\n"
  "            return parseFormat == \"Mod\" && modName == ModShaggy;\n"
  "        }\n\n")

# ---------- MapBot.cs ----------
t_mb, crlf_mb = read('Bot/MapBot.cs')
t_mb = apply(t_mb, 'Bot/MapBot.cs', [
 ("        // Lanes per side: 4, or 6 for the Shaggy 6-keys variation (chart mania 1).\n",
  "        // Lanes per side: 4 normally; Shaggy charts use the key count of their \"mania\" field (6, 7 or 9).\n", 1),
 ("            KeyCount = ModFormats.IsSixKey(parseFormat, modName, variation) ? ReadKeyCount(songDir) : 4;\n",
  "            KeyCount = ModFormats.IsShaggy(parseFormat, modName) ? ReadChartKeyCount(songDir, variation) : 4;\n", 1),
])
t_mb = slice_replace(t_mb, 'Bot/MapBot.cs',
  "        // Reads the chart's \"mania\" field",
  "        // Reads the chart's \"format\" field.",
  "        // Reads the chart's \"mania\" field: 0 = 4 keys, 1 = 6, 2 = 7, 3 = 9. Warns when the chart\n"
  "        // does not match the variation; the chart's own key count is used either way.\n"
  "        private static int ReadChartKeyCount(string path, string variation)\n"
  "        {\n"
  "            int keys;\n"
  "            try\n"
  "            {\n"
  "                JObject root = JObject.Parse(File.ReadAllText(path).TrimEnd('\\0', ' ', '\\t', '\\r', '\\n'));\n"
  "                JToken mania = root[\"song\"]?[\"mania\"] ?? root[\"mania\"];\n"
  "                keys = ManiaKeys(mania == null ? 0 : (int)mania);\n"
  "            }\n"
  "            catch (Exception)\n"
  "            {\n"
  "                keys = 4;\n"
  "            }\n"
  "            int wanted = ModFormats.VariationKeys(variation);\n"
  "            if (keys != wanted)\n"
  "                Form1.WriteToConsole(\"Chart is \" + keys + \" keys; the \" + variation + \" variation is for \" + wanted + \". Parsed as \" + keys + \" keys.\");\n"
  "            return keys;\n"
  "        }\n\n"
  "        private static int ManiaKeys(int mania)\n"
  "        {\n"
  "            switch (mania)\n"
  "            {\n"
  "                case 1: return 6;\n"
  "                case 2: return 7;\n"
  "                case 3: return 9;\n"
  "                default: return 4;\n"
  "            }\n"
  "        }\n\n")

# ---------- Bot.cs ----------
t_bot, crlf_bot = read('Bot/Bot.cs')
t_bot = apply(t_bot, 'Bot/Bot.cs', [
 ("        private const int MaxLanes = 6;\n", "        private const int MaxLanes = 9;\n", 1),
 ("            LaneKeys = laneCount == 6 ? SixKeyLanes() : FourKeyLanes;\n",
  "            LaneKeys = laneCount == 4 ? FourKeyLanes : ShaggyLanes(laneCount);\n", 1),
])
t_bot = slice_replace(t_bot, 'Bot/Bot.cs',
  "        // 6-key lanes from the keys set in ShaggyMod's Options",
  "        public void HandleNote(FNFSong.FNFNote n)\n",
  "        // Keys for a Shaggy chart with 'count' lanes per side, from the keys set in ShaggyMod's Options.\n"
  "        private Keys[] ShaggyLanes(int count)\n"
  "        {\n"
  "            string source;\n"
  "            Keys[] keys = ShaggyKeys.LoadKeys(count, out source);\n"
  "            Form1.WriteToConsole(count + \"-key lanes (\" + source + \"): \" + string.Join(\" \", keys));\n"
  "            return keys;\n"
  "        }\n\n")

# ---------- all anchors matched: backup, then write ----------
for rel in ['Bot/ModFormats.cs', 'Bot/MapBot.cs', 'Bot/Bot.cs', 'Bot/ShaggyKeys.cs']:
    shutil.copy2(ROOT + rel, BAK + os.path.basename(rel))
write('Bot/ModFormats.cs', t_mf, crlf_mf)
write('Bot/MapBot.cs', t_mb, crlf_mb)
write('Bot/Bot.cs', t_bot, crlf_bot)
src = open('_79keys/ShaggyKeys79.cs', encoding='utf-8').read().replace('\r\n', '\n')
write('Bot/ShaggyKeys.cs', src, True)
print('patched ModFormats.cs, MapBot.cs, Bot.cs; rewrote Bot/ShaggyKeys.cs (backups in ' + BAK + ')')
