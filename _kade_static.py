import re, struct, datetime, os
P = 'testings/Kade Engine.exe'
d = open(P, 'rb').read()
out = []
w = out.append
pe = struct.unpack_from('<I', d, 0x3C)[0]
machine, nsec = struct.unpack_from('<HH', d, pe + 4)
ts = struct.unpack_from('<I', d, pe + 8)[0]
optsz = struct.unpack_from('<H', d, pe + 20)[0]
magic = struct.unpack_from('<H', d, pe + 24)[0]
w('size %d machine 0x%04x pe32plus=%s timestamp=%d (%s UTC)' % (len(d), machine, magic == 0x20b, ts, datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat()))
so = pe + 24 + optsz
for i in range(nsec):
    o = so + i * 40
    nm = d[o:o+8].rstrip(b'\0').decode('ascii', 'replace')
    vsize, va, rawsz, rawptr = struct.unpack_from('<IIII', d, o + 8)
    flags = struct.unpack_from('<I', d, o + 36)[0]
    w('  section %-8s va=0x%x vsize=0x%x rawsz=0x%x %s%s%s' % (nm, va, vsize, rawsz, 'R' if flags & 0x40000000 else '-', 'W' if flags & 0x80000000 else '-', 'X' if flags & 0x20000000 else '-'))
strs = set(m.group().decode('ascii') for m in re.finditer(rb'[\x20-\x7e]{4,}', d))
strs |= set(m.group().decode('utf-16-le') for m in re.finditer(rb'(?:[\x20-\x7e]\x00){4,}', d))
w('unique strings %d' % len(strs))
def show(title, pred, limit):
    hits = sorted(s for s in strs if pred(s) and not s.startswith('.?A'))
    w('-- %s (%d)' % (title, len(hits)))
    for s in hits[:limit]:
        w('   ' + s[:150])
show('Kade', lambda s: 'kade' in s.lower(), 80)
show('Conductor / songPosition', lambda s: re.search(r'onductor|ongPosition|songPos', s) is not None, 60)
show('version-like', lambda s: re.fullmatch(r'[vV]?\d+\.\d+(\.\d+)?[a-z]?', s) is not None, 40)
show('stack', lambda s: re.search(r'hxcpp|lime|openfl|flixel|polymod|Haxe|haxe', s) is not None and not s.startswith('.?A'), 25)
show('FNF / Funkin', lambda s: re.search(r'Friday|Funkin|FUNKIN', s) is not None, 25)
show('mania/psych/fps/chart', lambda s: re.search(r'mania|psych|Psych|FPS|sectionNotes|songNotes|mustHit|format', s) is not None, 40)
for needle in [b'Conductor.hx', b'source/Conductor', b'songPosition', b'getSongPosition', b'Kade Engine', b'KadeEngine', b'kadeEngineVer', b'psychEngineVersion', b'FPS Plus']:
    w('needle %-22r count=%d' % (needle, d.count(needle) + d.count(needle.decode().encode('utf-16-le'))))
open('_kade/static_out.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('lines', len(out))
