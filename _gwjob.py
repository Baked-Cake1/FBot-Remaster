import json, os, sys, time, urllib.request
BASE = os.environ["GWURL"].rstrip("/")
CODE = os.environ["GWCODE"]
H = {"Authorization": "Bearer " + CODE, "Content-Type": "application/json"}
def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=H)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return json.loads(resp.read().decode())
def inline(v):
    if isinstance(v, str) and v.startswith("@@FILE:"):
        return open(v[7:], encoding="utf-8").read()
    if isinstance(v, dict):
        return {k: inline(x) for k, x in v.items()}
    if isinstance(v, list):
        return [inline(x) for x in v]
    return v
steps = inline(json.load(open(sys.argv[1])))
job = req("POST", "/v1/jobs", {"server": "workspace", "steps": steps})
jid = job["job_id"]
print("job", jid, flush=True)
for _ in range(170):
    time.sleep(3)
    j = req("GET", "/v1/jobs/" + jid)
    if j.get("status") in ("done", "error"):
        break
for i, r in enumerate(j.get("results", [])):
    print("=== step", i, r.get("tool"), "ok=", r.get("ok"))
    out = r.get("output")
    print(out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)[:20000])
    if r.get("error"):
        print("ERROR:", r["error"])
print("STATUS", j.get("status"))
