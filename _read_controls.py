import struct, sys
path = sys.argv[1]
b = open(path, 'rb').read()
print('bytes', len(b), 'head', b[:6].hex())
pos = 0
def u16(): 
    global pos; v = struct.unpack('>H', b[pos:pos+2])[0]; pos += 2; return v
def u32():
    global pos; v = struct.unpack('>I', b[pos:pos+4])[0]; pos += 4; return v
def utf():
    n = u16(); global pos; s = b[pos:pos+n].decode('utf-8', 'replace'); pos += n; return s
def val():
    global pos
    t = b[pos]; pos += 1
    if t == 0:
        v = struct.unpack('>d', b[pos:pos+8])[0]; pos += 8; return v
    if t == 1:
        v = b[pos] != 0; pos += 1; return v
    if t == 2: return utf()
    if t == 3: return obj()
    if t in (5, 6): return None
    if t == 8:
        u32(); return obj()
    if t == 10:
        n = u32(); return [val() for _ in range(n)]
    raise ValueError('amf type %d at %d' % (t, pos))
def obj():
    d = {}
    while True:
        if b[pos:pos+3] == b'\x00\x00\x09':
            pos += 3; return d
        k = utf(); d[k] = val()
try:
    pos = 6
    total = u32()
    pos = 10
    magic = b[pos:pos+4]
    pos = 16
    name = utf()
    pos += 6
    print('sol name', name, 'magic', magic)
    while pos < len(b) - 3:
        if b[pos:pos+3] == b'\x00\x00\x00':
            pos += 1; continue
        k = utf()
        v = val()
        print(k, '=', v)
except Exception as e:
    print('parse stopped at', pos, type(e).__name__, e)
