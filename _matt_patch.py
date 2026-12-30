import os, shutil
BK = '_kade/backup5'
os.makedirs(BK, exist_ok=True)
MF = 'FBot-Remaster/FNFBot20/Bot/ModFormats.cs'
MB = 'FBot-Remaster/FNFBot20/Bot/MapBot.cs'
MATT_METHODS = r'''        // Shaggy x Matt: the variation sets the key count (6 or 9). The chart's own "mania" field is only
        // checked, not used: final-destination says 7 but its notes sit in lanes 0-8, so it is a 9-key chart.
        private static int MattKeyCount(string path, string variation)
        {
            int keys = ModFormats.VariationKeys(variation);
            int chart = ChartManiaKeys(path);
            if (chart != keys)
                Form1.WriteToConsole("Chart's mania field says " + chart + " keys; parsed as the " + variation + " variation (" + keys + " keys).");
            return keys;
        }

        private static int ChartManiaKeys(string path)
        {
            try
            {
                JObject root = JObject.Parse(File.ReadAllText(path).TrimEnd('\0', ' ', '\t', '\r', '\n'));
                JToken mania = root["song"]?["mania"] ?? root["mania"];
                return ManiaKeys(mania == null ? 0 : (int)mania);
            }
            catch (Exception)
            {
                return 4;
            }
        }

'''
EDITS = {
 MF: [
  ('        public const string ModShaggy = "Shaggy";\n',
   '        public const string ModShaggy = "Shaggy";\n'
   '        public const string ModShaggyMatt = "Shaggy x Matt";   // same Options save as ShaggyMod, 6 and 9 keys only\n'),
  ('        public static readonly string[] ShaggyVariations = { Variation6Keys, Variation7Keys, Variation9Keys };\n',
   '        public static readonly string[] ShaggyVariations = { Variation6Keys, Variation7Keys, Variation9Keys };\n'
   '        public static readonly string[] ShaggyMattVariations = { Variation6Keys, Variation9Keys };\n'),
  ('            return modName == ModShaggy ? ShaggyVariations : Variations;\n',
   '            if (modName == ModShaggyMatt) return ShaggyMattVariations;\n'
   '            return modName == ModShaggy ? ShaggyVariations : Variations;\n'),
  ('            return parseFormat == "Mod" && modName == ModShaggy;\n        }\n',
   '            return parseFormat == "Mod" && (modName == ModShaggy || modName == ModShaggyMatt);\n        }\n\n'
   '        public static bool IsShaggyMatt(string parseFormat, string modName)\n'
   '        {\n'
   '            return parseFormat == "Mod" && modName == ModShaggyMatt;\n'
   '        }\n'),
  ('            cmbMod.Items.Add(ModFormats.ModShaggy);\n',
   '            cmbMod.Items.Add(ModFormats.ModShaggy);\n'
   '            cmbMod.Items.Add(ModFormats.ModShaggyMatt);\n'),
 ],
 MB: [
  ('            KeyCount = ModFormats.IsShaggy(parseFormat, modName) ? ReadChartKeyCount(songDir, variation) : 4;\n',
   '            if (ModFormats.IsShaggyMatt(parseFormat, modName)) KeyCount = MattKeyCount(songDir, variation);\n'
   '            else KeyCount = ModFormats.IsShaggy(parseFormat, modName) ? ReadChartKeyCount(songDir, variation) : 4;\n'),
  ('        // Reads the chart\'s "mania" field: 0 = 4 keys, 1 = 6, 2 = 7, 3 = 9. Warns when the chart\n',
   MATT_METHODS + '        // Reads the chart\'s "mania" field: 0 = 4 keys, 1 = 6, 2 = 7, 3 = 9. Warns when the chart\n'),
 ],
}
def load(p):
    raw = open(p, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    crlf = '\r\n' in text
    return bom, crlf, text.replace('\r\n', '\n')
results = {}
for p, pairs in EDITS.items():
    bom, crlf, t = load(p)
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit('ANCHOR FAIL %s count=%d: %r' % (p, n, old[:70]))
        t = t.replace(old, new)
    results[p] = (bom, crlf, t)
print('anchors ok')
for p, (bom, crlf, t) in results.items():
    shutil.copy(p, os.path.join(BK, os.path.basename(p)))
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
    print('wrote', p, 'bom=%s crlf=%s' % (bom, crlf))
