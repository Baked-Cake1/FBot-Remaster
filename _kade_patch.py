import os, shutil, re
BK = '_kade/backup'
os.makedirs(BK, exist_ok=True)
ED = 'FBot-Remaster/FNFBot20/Psych/EngineDetector.cs'
AS = 'FBot-Remaster/FNFBot20/AppSettings.cs'
SF = 'FBot-Remaster/FNFBot20/SettingsForm.cs'
FP = 'FBot-Remaster/FNFBot20/Form1.Psych.cs'
F1 = 'FBot-Remaster/FNFBot20/Form1.cs'

EDITS = {}
EDITS[ED] = [
 ('    public enum EngineKind { Unknown, Psych, FpsPlus }\n',
  '    public enum EngineKind { Unknown, Psych, FpsPlus, Kade }\n'),
 ('            else\n            {\n                info.Summary = "not a supported engine: " + main.Name;\n',
  '''            else if (conductor && (Has(data, "Kade Engine") || Has(data, "KadeEngine")))
            {
                info.Kind = EngineKind.Kade;
                info.Version = KadeVersion(data);
                info.Summary = info.Version != null
                    ? "Kade Engine " + info.Version + ": " + main.Name
                    : "Kade Engine (version not found): " + main.Name;
            }
            else
            {
                info.Summary = "not a supported engine: " + main.Name;
'''),
 ('        private static bool Named(string name, string part)\n',
  '''        // Kade keeps its version in kadeEngineVer. In this build the value literal sits a few KB after the
        // name, so the window is wider than Psych's. Same "x.y(.z)" + NUL rule.
        public static string KadeVersion(byte[] data)
        {
            byte[] label = Encoding.ASCII.GetBytes("kadeEngineVer");
            int at = IndexOf(data, label, 0);
            return at < 0 ? null : VersionAfter(data, at + label.Length, 4096);
        }

        private static bool Named(string name, string part)
'''),
]

EDITS[AS] = [
 ('        public static bool FpsPlusHook { get; set; }   // hook into Friday Night Funkin\' FPS Plus games\n',
  '        public static bool FpsPlusHook { get; set; }   // hook into Friday Night Funkin\' FPS Plus games\n'
  '        public static bool KadeHook { get; set; }      // hook into Kade Engine games\n'),
 ('            FpsPlusHook = false;\n',
  '            FpsPlusHook = false;\n            KadeHook = false;\n'),
 ('                    else if (key.Equals("FpsPlusHook", StringComparison.OrdinalIgnoreCase)) FpsPlusHook = b;\n',
  '                    else if (key.Equals("FpsPlusHook", StringComparison.OrdinalIgnoreCase)) FpsPlusHook = b;\n'
  '                    else if (key.Equals("KadeHook", StringComparison.OrdinalIgnoreCase)) KadeHook = b;\n'),
 ('                    "FpsPlusHook=" + (FpsPlusHook ? "true" : "false") + Environment.NewLine);\n',
  '                    "FpsPlusHook=" + (FpsPlusHook ? "true" : "false") + Environment.NewLine +\n'
  '                    "KadeHook=" + (KadeHook ? "true" : "false") + Environment.NewLine);\n'),
]

EDITS[SF] = [
 ('        private readonly ToggleSwitch fpsSwitch;\n',
  '        private readonly ToggleSwitch fpsSwitch;\n        private readonly ToggleSwitch kadeSwitch;\n'),
 ('        public SettingsForm(bool psychOn, bool fpsOn, Func<string> statusOf,\n                            Action<bool> onPsychChanged, Action<bool> onFpsChanged)\n',
  '        public SettingsForm(bool psychOn, bool fpsOn, bool kadeOn, Func<string> statusOf,\n                            Action<bool> onPsychChanged, Action<bool> onFpsChanged, Action<bool> onKadeChanged)\n'),
 ('            ClientSize = new Size(460, 500);\n',
  '            ClientSize = new Size(460, 640);\n'),
 ('            // status card\n            Theme.Section(this, "STATUS", new Point(16, 326), new Size(300, 16));\n',
  '''            // Kade Engine card
            Theme.Section(this, "KADE ENGINE", new Point(16, 326), new Size(300, 16));
            Panel card4 = new Panel();
            Theme.Card(card4, Theme.Surface, 12);
            card4.Location = new Point(16, 348);
            card4.Size = new Size(428, 100);
            Controls.Add(card4);
            kadeSwitch = EngineRow(card4, "Kade Hook", kadeOn, onKadeChanged,
                "If the game's main .exe is Kade Engine and it is running, the bot follows the engine's song position. " +
                "Read-only. Tracking starts once a song is running.");

            // status card
            Theme.Section(this, "STATUS", new Point(16, 460), new Size(300, 16));
'''),
 ('            card3.Location = new Point(16, 348);\n',
  '            card3.Location = new Point(16, 482);\n'),
 ('new Point(16, 460),\n',
  'new Point(16, 594),\n'),
 ('            done.Location = new Point(348, 456);\n',
  '            done.Location = new Point(348, 590);\n'),
]

EDITS[FP] = [
 ('            using (SettingsForm form = new SettingsForm(AppSettings.PsychHook, AppSettings.FpsPlusHook,\n'
  '                       EngineStatusText, OnPsychToggled, OnFpsToggled))\n',
  '            using (SettingsForm form = new SettingsForm(AppSettings.PsychHook, AppSettings.FpsPlusHook, AppSettings.KadeHook,\n'
  '                       EngineStatusText, OnPsychToggled, OnFpsToggled, OnKadeToggled))\n'),
 ('            if (!AppSettings.PsychHook && !AppSettings.FpsPlusHook)\n',
  '            if (!AppSettings.PsychHook && !AppSettings.FpsPlusHook && !AppSettings.KadeHook)\n'),
 ('                        : engine.Kind == EngineKind.FpsPlus ? AppSettings.FpsPlusHook\n'
  '                        : false;\n',
  '                        : engine.Kind == EngineKind.FpsPlus ? AppSettings.FpsPlusHook\n'
  '                        : engine.Kind == EngineKind.Kade ? AppSettings.KadeHook\n'
  '                        : false;\n'),
 ('                    WriteToConsole("Turn on FPS+ Hook in Settings to sync to this game.");\n',
  '                    WriteToConsole("Turn on FPS+ Hook in Settings to sync to this game.");\n'
  '                else if (engine.Kind == EngineKind.Kade)\n'
  '                    WriteToConsole("Turn on Kade Hook in Settings to sync to this game.");\n'),
 ('            string engineName = engine.Kind == EngineKind.Psych\n'
  '                ? (engine.Version != null ? "Psych Engine " + engine.Version : "Psych Engine")\n'
  '                : "FPS Plus";\n',
  '            string engineName = engine.Kind == EngineKind.Psych\n'
  '                ? (engine.Version != null ? "Psych Engine " + engine.Version : "Psych Engine")\n'
  '                : engine.Kind == EngineKind.Kade\n'
  '                ? (engine.Version != null ? "Kade Engine " + engine.Version : "Kade Engine")\n'
  '                : "FPS Plus";\n'),
 ('AppSettings.PsychHook || AppSettings.FpsPlusHook ? "not running" : "off"',
  'AppSettings.PsychHook || AppSettings.FpsPlusHook || AppSettings.KadeHook ? "not running" : "off"'),
 ('        private void OnFpsToggled(bool on)\n',
  '        private void OnKadeToggled(bool on)\n'
  '        {\n'
  '            AppSettings.KadeHook = on;\n'
  '            AppSettings.Save();\n'
  '            ApplyPsychHook();\n'
  '        }\n\n'
  '        private void OnFpsToggled(bool on)\n'),
]

EDITS[F1] = [
 ('if (AppSettings.PsychHook || AppSettings.FpsPlusHook) ApplyPsychHook();',
  'if (AppSettings.PsychHook || AppSettings.FpsPlusHook || AppSettings.KadeHook) ApplyPsychHook();'),
]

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
            raise SystemExit('ANCHOR FAIL in %s count=%d: %r' % (p, n, old[:70]))
        t = t.replace(old, new)
    results[p] = (bom, crlf, t)
print('all anchors matched')
for p, (bom, crlf, t) in results.items():
    shutil.copy(p, os.path.join(BK, p.replace('/', '__')))
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
    print('wrote', p, 'bom=%s crlf=%s' % (bom, crlf))
