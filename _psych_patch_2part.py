import os, shutil
P = 'FBot-Remaster/FNFBot20/Psych/EngineDetector.cs'
BK = '_psych/backup_2part'
os.makedirs(BK, exist_ok=True)
shutil.copy(P, os.path.join(BK, 'EngineDetector.cs'))
raw = open(P, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
crlf = '\r\n' in text
t = text.replace('\r\n', '\n')
pairs = [
    ('                if (parts == 3 && p < data.Length && data[p] == 0)\n',
     '                if (parts >= 2 && p < data.Length && data[p] == 0)\n'),
    ('        // The first "x.y.z" (optionally with one lowercase build letter, as in "1.0.2h") followed by a NUL byte,\n',
     '        // The first "x.y" or "x.y.z" (optionally with one lowercase build letter, as in "1.0.2h") followed by a NUL byte,\n'),
]
for old, new in pairs:
    n = t.count(old)
    if n != 1:
        raise SystemExit('ANCHOR FAIL count=%d: %r' % (n, old[:60]))
    t = t.replace(old, new)
if crlf:
    t = t.replace('\n', '\r\n')
open(P, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
print('patched 2-part bom=%s crlf=%s' % (bom, crlf))
