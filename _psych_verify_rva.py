import struct
P = 'testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe'
d = open(P, 'rb').read()
pe = struct.unpack_from('<I', d, 0x3C)[0]
ts = struct.unpack_from('<I', d, pe + 8)[0]
nsec = struct.unpack_from('<H', d, pe + 6)[0]
optsz = struct.unpack_from('<H', d, pe + 20)[0]
so = pe + 24 + optsz
target = 0x1BDDD38
print('timestamp', ts, 'target', hex(target), 'aligned8', target % 8 == 0)
for i in range(nsec):
    o = so + i * 40
    name = d[o:o + 8].rstrip(b'\0').decode()
    vsize, va, rawsz, rawptr = struct.unpack_from('<IIII', d, o + 8)
    flags = struct.unpack_from('<I', d, o + 36)[0]
    if va <= target < va + vsize:
        rel = target - va
        print('section', name, 'va', hex(va), 'vsize', hex(vsize), 'rel', hex(rel),
              'W' if flags & 0x80000000 else '-', 'X' if flags & 0x20000000 else '-',
              'inFileData' if rel < rawsz else 'bss-like (zero on disk)')
        if rel < rawsz:
            off = rawptr + rel
            print('file offset', hex(off), 'bytes', d[off:off + 8].hex(), 'as double', struct.unpack_from('<d', d, off)[0])
