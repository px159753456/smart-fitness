# coding: utf-8
import urllib.request, json, time
def req(m, p, d=None, t=None):
    url='http://127.0.0.1:8080'+p
    body=json.dumps(d).encode() if d else None
    h={'Content-Type':'application/json'} if d else {}
    if t: h['Authorization']='Bearer '+t
    r=urllib.request.Request(url,data=body,headers=h,method=m)
    try:
        resp=urllib.request.urlopen(r,timeout=5)
        return resp.getcode(), json.loads(resp.read())
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read())
        except: return e.code, {}

u=f'sm4_{int(time.time())%100000}'
_,reg=req('POST','/api/v2/auth/register',{'username':u,'password':'pw123456'})
tok=reg.get('token')
print(f'register {u}: tok={tok[:20] if tok else None}')

# 注入 8 种运动数据 触发"all_seven" + "first_workout" + "reps_100"
for ex,reps in [('squat',12),('squat',15),('push_up',10),('lunge',8),('plank',1),('bicep_curl',12),('shoulder_press',8),('jumping_jack',30)]:
    req('POST','/api/v2/workout/summary',{'device_id':'sm','exercise':ex,'reps':reps,'duration_s':60,'avg_form_score':75},tok)

print('--- PB ---')
c,r=req('GET','/api/v2/stats/pb',t=tok)
print(f'{c}: {len(r.get("pb",[]))} exercises')
for p in r.get('pb',[])[:3]: print(' ',p)

print('--- STREAK ---')
c,r=req('GET','/api/v2/stats/streak',t=tok)
print(f'{c}: current={r.get("current_streak")} longest={r.get("longest_streak")} last={r.get("last_active")}')

print('--- ACHIEVEMENTS ---')
c,r=req('GET','/api/v2/achievements',t=tok)
print(f'{c}: stats={r.get("stats")}')
print(' unlocked:', [a['id'] for a in r.get('achievements',[]) if a.get('unlocked')])
print(' locked:', [a['id'] for a in r.get('achievements',[]) if not a.get('unlocked')])

print('--- WS_PUSH ---')
c,r=req('POST','/api/v2/ws/push',{'target':'user:99999','message':{'hello':'world'}},tok)
print(f'{c}: {r}')
