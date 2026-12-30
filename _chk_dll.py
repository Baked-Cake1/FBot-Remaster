import struct, glob, os
def has_const(path, val):
    d = open(path, 'rb').read()
    return d.find(struct.pack('<I', val)) >= 0
for p in ['FBot-Remaster/FNFBot20/_polish_out/FNFBot20.dll', 'FBot-Remaster/FNFBot20/_polish_out/FNFDataAPI.dll']:
    if os.path.exists(p):
        print(p, os.path.getsize(p), 'bytes', 'mtime', __import__('time').ctime(os.path.getmtime(p)))
print('pin 0xAA3DA0 in FNFBot20.dll:', has_const('FBot-Remaster/FNFBot20/_polish_out/FNFBot20.dll', 0xAA3DA0))
print('ts 1635117948 in FNFBot20.dll:', has_const('FBot-Remaster/FNFBot20/_polish_out/FNFBot20.dll', 1635117948))
print('NormalizeChart string in FNFDataAPI.dll:', open('FBot-Remaster/FNFBot20/_polish_out/FNFDataAPI.dll','rb').read().find('NormalizeChart'.encode('utf-16-le')) >= 0)
print('NormalizeChart string in FNFDataAPI.dll (utf8):', open('FBot-Remaster/FNFBot20/_polish_out/FNFDataAPI.dll','rb').read().find(b'NormalizeChart') >= 0)
