import json, sys
for f in sys.argv[1:]:
    raw = open(f, encoding='utf-8-sig', errors='replace').read()
    print('==', f, 'chars', len(raw))
    print('HEAD:', raw[:300].replace('\n', ' | '))
    print('TAIL:', raw[-300:].replace('\n', ' | '))
    try:
        j = json.loads(raw)
        print('json ok, type', type(j).__name__, 'keys', list(j.keys())[:20] if isinstance(j, dict) else len(j))
    except Exception as ex:
        print('json err', ex)
        dec = json.JSONDecoder(); idx = 0; parts = []
        s = raw.lstrip('\ufeff')
        try:
            while idx < len(s):
                while idx < len(s) and s[idx] in ' \r\n\t': idx += 1
                if idx >= len(s): break
                o, end = dec.raw_decode(s, idx); parts.append(type(o).__name__ + ':' + (','.join(list(o.keys())[:8]) if isinstance(o, dict) else str(len(o)))); idx = end
        except Exception as ex2:
            parts.append('stop at %d: %s' % (idx, ex2))
        print('PARTS', parts)
