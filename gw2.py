import json, os, sys, time, urllib.request
BASE = os.environ['GWURL'].rstrip('/')
CODE = os.environ['GWCODE']
def req(method, path, body=None, auth=True):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    if auth: r.add_header('Authorization', 'Bearer ' + CODE)
    if data is not None: r.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read().decode())
cmd = sys.argv[1]
if cmd == 'health':
    print(json.dumps(req('GET', '/v1/health', auth=False)))
elif cmd == 'servers':
    s = req('GET', '/v1/servers')
    print(json.dumps(s, ensure_ascii=False)[:6000])
elif cmd == 'job':
    steps = json.load(open(sys.argv[2], encoding='utf-8'))
    server = sys.argv[3] if len(sys.argv) > 3 else 'workspace'
    jid = req('POST', '/v1/jobs', {"server": server, "steps": steps})['job_id']
    for _ in range(900):
        st = req('GET', '/v1/jobs/' + jid)
        if st.get('status') in ('done', 'error'): break
        time.sleep(1)
    print('STATUS', st.get('status'))
    for i, res in enumerate(st.get('results', [])):
        out = res.get('output')
        s = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
        print('step', i, 'ok=', res.get('ok'), 'err=', res.get('error'))
        print((s or '')[:12000])
