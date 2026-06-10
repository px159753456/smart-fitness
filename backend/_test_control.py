"""测 training/start + infer/full 看 paused 是否正确切换"""
import json, urllib.request

BASE = "http://127.0.0.1:8080"

# 登录拿 token
body = json.dumps({"username":"hjl","password":"hjl"+"12345"}).encode()
req = urllib.request.Request(f"{BASE}/api/v2/auth/login", data=body, headers={"Content-Type":"application/json"})
tok = json.loads(urllib.request.urlopen(req, timeout=5).read())["token"]
print(f"got token len={len(tok)}")

# 1. 现在 device=esp32cam-001 没激活，应该 paused=true
def probe():
    body = json.dumps({"device_id":"esp32cam-001","image":"iVBORw0KGgo="}).encode()
    r = urllib.request.Request(f"{BASE}/api/v2/vision/infer/full",
                               data=body, headers={"Content-Type":"application/json","X-Device-Id":"esp32cam-001"})
    try:
        resp = urllib.request.urlopen(r, timeout=10).read()
    except urllib.error.HTTPError as e:
        resp = e.read()
    return json.loads(resp)

p1 = probe()
print(f"\n[1] BEFORE start: paused={p1.get('paused')} hint='{p1.get('exercise_hint')}' next={p1.get('next_interval_ms')}")

# 2. APP 模拟点 "开始训练" exercise=squat
sbody = json.dumps({"device_id":"esp32cam-001","exercise":"squat"}).encode()
sreq = urllib.request.Request(f"{BASE}/api/v2/training/start",
                              data=sbody, headers={"Content-Type":"application/json","Authorization":f"Bearer {tok}"})
sresp = json.loads(urllib.request.urlopen(sreq, timeout=5).read())
print(f"\n[2] training/start -> {sresp}")

# 3. 再 infer 应该 paused=false
p2 = probe()
print(f"\n[3] AFTER start: paused={p2.get('paused')} hint='{p2.get('exercise_hint')}' next={p2.get('next_interval_ms')} session={p2.get('active_session_id')}")

# 4. APP 模拟点 "停止"
ebody = json.dumps({"device_id":"esp32cam-001"}).encode()
ereq = urllib.request.Request(f"{BASE}/api/v2/training/stop",
                              data=ebody, headers={"Content-Type":"application/json","Authorization":f"Bearer {tok}"})
eresp = json.loads(urllib.request.urlopen(ereq, timeout=5).read())
print(f"\n[4] training/stop -> {eresp}")

# 5. 再 infer 应该 paused=true 又
p3 = probe()
print(f"\n[5] AFTER stop: paused={p3.get('paused')} next={p3.get('next_interval_ms')}")
