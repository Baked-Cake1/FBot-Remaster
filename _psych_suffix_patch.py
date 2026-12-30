import os, shutil
P = 'FBot-Remaster/FNFBot20/Psych/EngineDetector.cs'
BK = '_psych/backup_suffix'
os.makedirs(BK, exist_ok=True)
shutil.copy(P, os.path.join(BK, 'EngineDetector.cs'))
raw = open(P, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
crlf = '\r\n' in text
t = text.replace('\r\n', '\n')
pairs = [
    ('        // The first "x.y.z" followed by a NUL byte, starting inside the window, or null.\n',
     '        // The first "x.y.z" (optionally with one lowercase build letter, as in "1.0.2h") followed by a NUL byte,\n'
     '        // starting inside the window, or null.\n'),
    ('                if (parts == 3 && p < data.Length && data[p] == 0)\n',
     '                if (parts == 3 && p < data.Length && data[p] >= (byte)\'a\' && data[p] <= (byte)\'z\')\n'
     '                    p++;\n'
     '                if (parts == 3 && p < data.Length && data[p] == 0)\n'),
]
for old, new in pairs:
    n = t.count(old)
    if n != 1:
        raise SystemExit('ANCHOR FAIL count=%d: %r' % (n, old[:60]))
    t = t.replace(old, new)
if crlf:
    t = t.replace('\n', '\r\n')
open(P, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
print('patched EngineDetector.cs bom=%s crlf=%s' % (bom, crlf))
