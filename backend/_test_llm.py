# coding: utf-8
import urllib.request, json, time
def req(m,p,d=None,t=None):
    url='http://127.0.0.1:8080'+p
    b=json.dumps(d).encode() if d else None
    h={'Content-Type':'application/json'} if d else {}
    if t: h['Authorization']='Bearer '+t
    try:
        resp=urllib.request.urlopen(urllib.request.Request(url,data=b,headers=h,method=m),timeout=120)
        return resp.getcode(), json.loads(resp.read())
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read())
        except: return e.code, {}

u=f'llm{int(time.time())%10000}'
_,r=req('POST','/api/v2/auth/register',{'username':u,'password':'pw123456'})
tok=r['token']

print('--- plan_generate ---')
t0=time.time()
c,r=req('POST','/api/v2/ai/plan_generate',{'goal':'减脂','weeks':2},t=tok)
print(f'{c} ({(time.time()-t0):.1f}s)')
print(json.dumps(r,ensure_ascii=False,indent=2)[:1200])
