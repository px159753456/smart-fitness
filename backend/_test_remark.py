import urllib.request, json, time
def req(m,p,d=None,t=None):
    url='http://127.0.0.1:8080'+p
    b=json.dumps(d).encode() if d else None
    h={'Content-Type':'application/json'} if d else {}
    if t: h['Authorization']='Bearer '+t
    try:
        return urllib.request.urlopen(urllib.request.Request(url,data=b,headers=h,method=m),timeout=120)
    except urllib.error.HTTPError as e:
        return e

u=f'llm2_{int(time.time())%10000}'
resp=req('POST','/api/v2/auth/register',{'username':u,'password':'pw123456'})
r=json.loads(resp.read()); tok=r['token']

t0=time.time()
resp = req('POST','/api/v2/workout/summary',{'device_id':'llm','exercise':'squat','reps':25,'duration_s':180,'avg_form_score':82},t=tok)
ws=json.loads(resp.read())
print(f'time: {(time.time()-t0):.1f}s')
print(f'remark: {ws["coach_remark"]}')
print(f'kcal: {ws["kcal_est"]}')
