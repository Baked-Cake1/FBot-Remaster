import os, datetime
roots = ['FBot-Remaster/FNFBot20']
for root in roots:
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f in ('FNFBot20.exe', 'FNFBot20.dll'):
                p = os.path.join(dp, f)
                data = open(p, 'rb').read()
                mt = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S')
                has_shaggy_type = b'ShaggyKeys' in data
                has_6keys = '6-keys'.encode('utf-16-le') in data
                print('%-70s %s %10d  ShaggyKeys=%s  6-keys=%s' % (p.replace('\\', '/'), mt, len(data), has_shaggy_type, has_6keys))
