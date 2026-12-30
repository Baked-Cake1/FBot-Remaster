import re, zipfile, struct, datetime
VER = re.compile(rb'(?<![0-9.])([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}[a-z]?)\x00')
def info(name, d):
    pe = struct.unpack_from('<I', d, 0x3C)[0]
    ts = struct.unpack_from('<I', d, pe + 8)[0]
    print(name, 'size', len(d), 'timestamp', ts, datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).date())
    lab = b'psychEngineVersion'
    at = d.find(lab)
    while at >= 0:
        m = VER.search(d, at + len(lab), at + len(lab) + 24)
        print('  psychEngineVersion at', hex(at), '->', m.group(1).decode() if m else None)
        at = d.find(lab, at + 1)
    print('  psych_v1_convert', d.count(b'psych_v1_convert'), 'Conductor.hx', d.count(b'source/backend/Conductor.hx'), 'songPosition', d.count(b'songPosition'))
info('FOLDER', open('testings/PsychEngine-Windows64/PsychEngine/PsychEngine.exe', 'rb').read())
z = zipfile.ZipFile('testings/PsychEngine-Windows64.zip')
print('zip size', sum(i.file_size for i in z.infolist() if i.filename.endswith('PsychEngine.exe')))
info('ZIP', z.read('PsychEngine/PsychEngine.exe'))
