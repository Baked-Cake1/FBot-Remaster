import json, os, sys, time, urllib.request
BASE = 'https://echo-restore-addresses-defined.trycloudflare.com'
CODE = os.environ['GWCODE']
def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header('Authorization', 'Bearer ' + CODE)
    if data is not None: r.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read().decode())
# usage: gw.py <cmd-file>   (the shell command text is read from a file, so it is not in argv)
cmd = open(sys.argv[1], encoding='utf-8').read()
job = req('POST', '/v1/jobs', {"server": "workspace", "steps": [{"tool": "run_cmd", "arguments": {"cmd": cmd}}]})
jid = job['job_id']
for _ in range(900):
    st = req('GET', '/v1/jobs/' + jid)
    if st.get('status') in ('done', 'error'): break
    time.sleep(1)
print('STATUS', st.get('status'))
for i, res in enumerate(st.get('results', [])):
    out = res.get('output')
    s = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
    print('step', i, 'ok=', res.get('ok'), 'err=', res.get('error'))
    print(s or '')
