import struct, re, os, sys
P = 'testings/FunkinFPSPlus.exe'
data = open(P, 'rb').read()
print('size', len(data))
e = struct.unpack_from('<I', data, 0x3C)[0]
machine, nsec, ts = struct.unpack_from('<HHI', data, e + 4)
optsz = struct.unpack_from('<H', data, e + 20)[0]
magic = struct.unpack_from('<H', data, e + 24)[0]
print('machine', hex(machine), 'sections', nsec, 'timestamp', ts, 'pe32+', magic == 0x20b)
sec0 = e + 24 + optsz
for i in range(nsec):
    name, vsz, va, rsz, rptr, _, _, _, _, chars = struct.unpack_from('<8sIIIIIIHHI', data, sec0 + i * 40)
    print(' sec', name.rstrip(b'\0').decode(errors='replace'), 'va', hex(va), 'vsz', hex(vsz), 'chars', hex(chars))
def strings(b, minlen=5):
    out = [m.group().decode('latin1') for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, b)]
    u = [m.group().decode('utf-16le') for m in re.finditer(rb'(?:[\x20-\x7e]\x00){%d,}' % minlen, b)]
    return out, u
a, u = strings(data)
print('ascii strings', len(a), 'utf16 strings', len(u))
keys = ['FPS', 'Psych', 'Conductor', 'songPosition', 'songLength', 'Song', 'PlayState', 'hxcpp', 'lime', 'version', 'Friday', 'FNF', 'mustHit', 'notes', 'Haxe', 'hl', 'alsoft', 'instPlaying', 'Inst', 'vocals', 'PlayState.hx', 'Conductor.hx', 'modsList', 'psych', 'Mod', 'Sustain', 'sustain', 'health']
for k in keys:
    ca = [s for s in a if k in s]
    cu = [s for s in u if k in s]
    if ca or cu:
        print('KEY', repr(k), 'ascii', len(ca), 'utf16', len(cu), '|', '; '.join(sorted(set(ca + cu))[:12])[:400])
