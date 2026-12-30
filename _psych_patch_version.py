import os, shutil

BK = '_psych/backup_version'
DET = 'FBot-Remaster/FNFBot20/Psych/EngineDetector.cs'
FRM = 'FBot-Remaster/FNFBot20/Form1.Psych.cs'

def load(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    crlf = '\r\n' in text
    return bom, crlf, text.replace('\r\n', '\n')

def save(path, bom, crlf, text):
    if crlf:
        text = text.replace('\n', '\r\n')
    data = ('\ufeff' if bom else '') + text
    open(path, 'wb').write(data.encode('utf-8'))

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit('ANCHOR FAIL %s: count=%d' % (label, n))
    return text.replace(old, new)

os.makedirs(BK, exist_ok=True)
for p in (DET, FRM):
    shutil.copy(p, os.path.join(BK, os.path.basename(p)))
helpers = open('_psych/helpers.cs.txt', encoding='utf-8').read().replace('\r\n', '\n')

bom, crlf, t = load(DET)
print('EngineDetector bom=%s crlf=%s' % (bom, crlf))
t = once(t, '    public sealed class EngineInfo\n    {\n',
    '    public sealed class EngineInfo\n    {\n'
    '        public string Version { get; set; }     // Psych only: "1.0.4" read from the exe; null when not found\n',
    'EngineInfo')
t = once(t,
    '                bool v104 = Has(data, "1.0.4");\n'
    '                info.Summary = "Psych Engine: " + main.Name + (v104 ? " (binary contains 1.0.4)" : " (version not confirmed)");\n',
    '                info.Version = PsychVersion(data);\n'
    '                info.Summary = info.Version != null\n'
    '                    ? "Psych Engine " + info.Version + ": " + main.Name\n'
    '                    : "Psych Engine (version not found): " + main.Name;\n',
    'psych branch')
t = once(t, '        private static bool Named(string name, string part)\n',
    helpers + '        private static bool Named(string name, string part)\n', 'helpers')
save(DET, bom, crlf, t)

bom, crlf, t = load(FRM)
print('Form1.Psych bom=%s crlf=%s' % (bom, crlf))
t = once(t,
    '            string engineName = engine.Kind == EngineKind.Psych ? "Psych Engine" : "FPS Plus";\n',
    '            string engineName = engine.Kind == EngineKind.Psych\n'
    '                ? (engine.Version != null ? "Psych Engine " + engine.Version : "Psych Engine")\n'
    '                : "FPS Plus";\n',
    'engineName')
save(FRM, bom, crlf, t)
print('patched OK')
