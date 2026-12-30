import os, shutil
P = 'FBot-Remaster/FNFBot20/Bot/Bot.cs'
BK = '_kade/backup4'
os.makedirs(BK, exist_ok=True)
raw = open(P, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
crlf = '\r\n' in text
t = text.replace('\r\n', '\n')
pairs = [
 ('            playCts = new CancellationTokenSource();\n',
  '            // The stopwatch must exist before the play thread starts: PlayThread reads it straight away.\n'
  '            watch = new Stopwatch();\n'
  '            playCts = new CancellationTokenSource();\n'),
 ('            watch = new Stopwatch();\n            \n            Form1.offset.Text', '            \n            Form1.offset.Text'),
]
for old, new in pairs:
    n = t.count(old)
    if n != 1:
        raise SystemExit('ANCHOR FAIL count=%d: %r' % (n, old[:60]))
    t = t.replace(old, new)
shutil.copy(P, os.path.join(BK, 'Bot.cs'))
if crlf:
    t = t.replace('\n', '\r\n')
open(P, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
print('patched; bom=%s crlf=%s' % (bom, crlf))
