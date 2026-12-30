import os, re, struct, sys
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\testings"
p = os.path.join(ROOT, "PsychEngine.exe")
data = open(p, "rb").read()
print("size", len(data), "MZ", data[:2], "PE", data[data.find(b"PE\0\0"):data.find(b"PE\0\0")+4] if b"PE\0\0" in data else None)
pe = struct.unpack_from("<I", data, 0x3C)[0]
machine, nsec, _, _, _, optsz = struct.unpack_from("<HHIIIH", data, pe + 4)
print("machine", hex(machine), "sections", nsec)
sec_off = pe + 24 + optsz
for i in range(nsec):
    name, vsz, va, rsz, rptr = struct.unpack_from("<8sIIII", data, sec_off + i*40)
    print("  sec", name.rstrip(b"\0").decode(), "va", hex(va), "vsize", hex(vsz))
# version resource: look for VS_VERSION_INFO in UTF-16
u = "VS_VERSION_INFO".encode("utf-16le")
print("has VS_VERSION_INFO", u in data)
for term in ["Psych", "PsychEngine", "Psych Engine", "1.0.4", "1.0.", "Doido", "OpenFL", "lime", "Lime", "HaxeFlixel", "hxcpp", "Conductor", "songPosition", "PlayState", "FreeplayState", "getPropertyFromClass", "ShadowMario", "mods"]:
    a = len(re.findall(re.escape(term.encode()), data))
    b = len(re.findall(re.escape(term.encode("utf-16le")), data))
    print("%-22s ascii=%d utf16=%d" % (term, a, b))
# sample of version-ish strings
vs = set(m.decode("latin1") for m in re.findall(rb"[ -~]{6,80}", data) if re.search(rb"[Pp]sych|[Vv]ersion|1\.0\.\d", m))
for s in sorted(vs)[:40]:
    print("STR:", s)
for term in ["songPosition", "Conductor"]:
    for m in list(re.finditer(re.escape(term.encode()), data))[:3]:
        print("CTX", term, data[max(0,m.start()-60):m.end()+60])
