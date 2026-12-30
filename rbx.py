import json, sys, urllib.request, time

GW = "https://val-decade-belongs-saver.trycloudflare.com"
TOKEN = "Kmq05GVLAvlPU8NG_cotxyLsF-oNtXcrasnIWxI4Pd8"

def _req(method, path, body=None):
    url = GW + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def run(server, steps, wait=180):
    job = _req("POST", "/v1/jobs", {"server": server, "steps": steps})
    jid = job["job_id"]
    deadline = time.time() + wait
    while time.time() < deadline:
        st = _req("GET", "/v1/jobs/" + jid)
        if st.get("status") in ("done", "error"):
            return st
        time.sleep(1.5)
    return st

if __name__ == "__main__":
    server = sys.argv[1]
    steps = json.loads(sys.argv[2])
    res = run(server, steps)
    print(json.dumps(res, indent=1))
