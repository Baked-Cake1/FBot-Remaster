import struct
p = 'testings/Kade Engine.exe'
d = open(p, 'rb').read()
e = struct.unpack_from('<I', d, 0x3c)[0]
assert d[e:e+4] == b'PE\0\0'
ts = struct.unpack_from('<I', d, e+8)[0]
nsec = struct.unpack_from('<H', d, e+6)[0]
optsz = struct.unpack_from('<H', d, e+20)[0]
magic = struct.unpack_from('<H', d, e+24)[0]
print('size', len(d), 'magic', hex(magic), 'TimeDateStamp', ts)
base = struct.unpack_from('<Q', d, e+24+24)[0]
print('ImageBase', hex(base))
secs = []
off = e+24+optsz
for i in range(nsec):
    s = d[off+i*40: off+i*40+40]
    name = s[:8].rstrip(b'\0').decode('ascii', 'replace')
    vsz, va, rsz, rptr = struct.unpack_from('<IIII', s, 8)
    ch = struct.unpack_from('<I', s, 36)[0]
    secs.append((name, vsz, va, rsz, rptr, ch))
    print('%-9s VA=%08x VSz=%08x RawSz=%08x RawPtr=%08x Ch=%08x W=%d X=%d' % (name, va, vsz, rsz, rptr, ch, bool(ch & 0x80000000), bool(ch & 0x20000000)))
RVA = 0xAA3DA0
print('RVA', hex(RVA), 'aligned8', RVA % 8 == 0, 'abs', hex(base+RVA))
hit = None
for name, vsz, va, rsz, rptr, ch in secs:
    span = max(vsz, rsz)
    if va <= RVA < va + span:
        hit = (name, vsz, va, rsz, rptr, ch)
        break
if not hit:
    print('NOT IN ANY SECTION'); raise SystemExit
name, vsz, va, rsz, rptr, ch = hit
rel = RVA - va
print('section', name, 'rel', hex(rel), 'fits 8 bytes', rel + 8 <= max(vsz, rsz))
writable = bool(ch & 0x80000000); exe = bool(ch & 0x20000000)
raw_bytes = None
if rel + 8 <= rsz:
    raw_bytes = d[rptr+rel: rptr+rel+8]
    print('on-disk bytes', raw_bytes.hex(), 'zero', raw_bytes == b'\0'*8)
else:
    print('beyond raw data -> zero-initialised on disk')
print('writable', writable, 'executable', exe)
ok = writable and not exe and RVA % 8 == 0 and (raw_bytes is None or raw_bytes == b'\0'*8) and ts == 1635117948
print('VERIFY', 'PASS' if ok else 'FAIL')
