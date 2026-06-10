# -*- coding: utf-8 -*-
"""Smoke test - core API flow for backend health check."""
import urllib.request, urllib.error, json, time, base64, sys
import numpy as np
import cv2

BASE = 'http://127.0.0.1:8080'
RESULTS = []  # [(name, method, code, ok, ms, note)]

def call(name, method, path, data=None, token=None, headers=None):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    h = {'Content-Type': 'application/json'} if body else {}
    if token: h['Authorization'] = 'Bearer ' + token
    if headers: h.update(headers)
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    t0 = time.time()
    code = 0; payload = None; note = ''
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.getcode()
            raw = r.read()
            try: payload = json.loads(raw)
            except Exception: payload = raw[:200]
    except urllib.error.HTTPError as e:
        code = e.code
        try: payload = json.loads(e.read())
        except Exception: payload = '<http-err>'
        note = 'HTTPError'
    except Exception as e:
        note = type(e).__name__ + ':' + str(e)[:80]
    dt = round((time.time() - t0) * 1000, 1)
    ok = 200 <= code < 300
    RESULTS.append((name, method, path, code, ok, dt, note))
    print(f'[{code}] {method:6s} {path:36s} {dt:7.1f}ms ok={ok} {note}')
    return code, payload

# 1. health & docs
call('health', 'GET', '/health')
call('docs',   'GET', '/docs')
call('openapi','GET', '/openapi.json')
call('metrics','GET', '/metrics')

# 2. register
uid = int(time.time()) % 100000
uname = f'health_{uid}'
code, r = call('register', 'POST', '/api/v2/auth/register',
               {'username': uname, 'password': 'pwd123', 'display_name': 'HC'})
tok = (r or {}).get('token', '') if isinstance(r, dict) else ''

# 3. login
code, r = call('login', 'POST', '/api/v2/auth/login',
               {'username': uname, 'password': 'pwd123'})
if isinstance(r, dict) and r.get('token'):
    tok = r['token']

# 4. profile
call('profile', 'GET', '/api/v2/auth/profile', token=tok)

# 5. devices register & list
did = f'health-dev-{uid}'
call('device_reg',  'POST', '/api/v2/devices/register',
     {'device_id': did, 'device_type': 'phone', 'name': 'HC-Phone'})
call('device_list', 'GET',  '/api/v2/devices')

# 6. plans
code, pl = call('plan_create', 'POST', '/api/v2/plans',
                {'name': 'hc-plan', 'exercises': [{'type': 'squat', 'sets': 3, 'reps': 10}]},
                token=tok)
call('plan_list', 'GET', '/api/v2/plans', token=tok)

# 7. stats
call('stats_daily',  'GET', '/api/v2/stats/daily',  token=tok)
call('stats_weekly', 'GET', '/api/v2/stats/weekly', token=tok)

# 8. sessions history
call('sessions_hist', 'GET', '/api/v2/sessions/history')

# 9. vision/infer - dummy 320x240 grey JPEG
img = np.full((240, 320, 3), 128, dtype=np.uint8)
_, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
b64 = base64.b64encode(buf.tobytes()).decode()
call('vision_infer', 'POST', '/api/v2/vision/infer',
     {'image': b64, 'session_id': 'hc-test', 'device_id': did})

# 10. export csv
call('export_csv', 'GET', '/api/v2/export/csv?type=sessions', token=tok)

# 11. ws push
call('ws_push', 'POST', '/api/v2/ws/push',
     {'target': f'session:hc-{uid}', 'message': {'type': 'ping'}})

# 12. infer/full (任务文档里写的 - 验证是否存在)
call('vision_infer_full', 'POST', '/api/v2/vision/infer/full',
     {'image': b64})

# summary
ok_n = sum(1 for *_, ok, _, _ in RESULTS if ok)
print(f'\nSUMMARY: {ok_n}/{len(RESULTS)} ok')

# dump for parent
with open('.openclaw/smoke_results.json', 'w', encoding='utf-8') as f:
    json.dump([{'name': n, 'method': m, 'path': p, 'code': c, 'ok': ok, 'ms': dt, 'note': nt}
               for n, m, p, c, ok, dt, nt in RESULTS], f, indent=2)
