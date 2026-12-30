import os, shutil
P = 'FBot-Remaster/FNFBot20/Psych/EngineDetector.cs'
BK = '_psych/backup_window64'
os.makedirs(BK, exist_ok=True)
shutil.copy(P, os.path.join(BK, 'EngineDetector.cs'))
raw = open(P, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
crlf = '\r\n' in text
t = text.replace('\r\n', '\n')
pairs = [
    ('                string v = VersionAfter(data, at + label.Length, 24);\n',
     '                string v = VersionAfter(data, at + label.Length, 64);\n'),
    ('string a few\n        // bytes after the name.',
     'string up to 64\n        // bytes after the name.'),
]
for old, new in pairs:
    n = t.count(old)
    if n != 1:
        raise SystemExit('ANCHOR FAIL count=%d: %r' % (n, old[:60]))
    t = t.replace(old, new)
if crlf:
    t = t.replace('\n', '\r\n')
open(P, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
print('patched window bom=%s crlf=%s' % (bom, crlf))
