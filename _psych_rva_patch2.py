import os, shutil
P = 'FBot-Remaster/FNFBot20/Psych/PsychHook.cs'
BK = '_psych/backup_rva102h'
os.makedirs(BK, exist_ok=True)
shutil.copy(P, os.path.join(BK, 'PsychHook.cs'))
raw = open(P, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
crlf = '\r\n' in text
t = text.replace('\r\n', '\n')
old = '            { 1739383922u, 0x1BDDD38u },\n'
new = old + ('            // Psych Engine 1.0.2h (PsychEngine.exe, TimeDateStamp 1738692551): found by the runtime scan\n'
             '            { 1738692551u, 0x1C27940u },\n')
n = t.count(old)
if n != 1:
    raise SystemExit('ANCHOR FAIL count=%d' % n)
t = t.replace(old, new)
if crlf:
    t = t.replace('\n', '\r\n')
open(P, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
print('patched PsychHook.cs bom=%s crlf=%s' % (bom, crlf))
