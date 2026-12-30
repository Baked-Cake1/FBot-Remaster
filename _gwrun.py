import json,os,sys,urllib.request,time
steps=json.load(open(sys.argv[1]))
base=os.environ['GWURL'].rstrip('/'); code=os.environ['GWCODE']
H={'Authorization':'Bearer '+code,'Content-Type':'application/json'}
def req(m,path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request(base+path,data=data,method=m,headers=H)
    with urllib.request.urlopen(r,timeout=120) as resp: return json.loads(resp.read().decode())
jid=req('POST','/v1/jobs',{'server':'workspace','steps':steps})['job_id']
for _ in range(200):
    time.sleep(3)
    j=req('GET','/v1/jobs/'+jid)
    if j.get('status') in ('done','error'): break
for i,r in enumerate(j.get('results',[])):
    print('=== step',i,r.get('tool'),'ok=',r.get('ok'))
    out=r.get('output'); print(out if isinstance(out,str) else json.dumps(out,ensure_ascii=False))
    if r.get('error'): print('ERROR:',r['error'])
print('STATUS',j.get('status'))
