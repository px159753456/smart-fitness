# coding: utf-8
"""完整系统体检 + 压力测试"""
import urllib.request, json, time, base64, threading
from concurrent.futures import ThreadPoolExecutor
BASE = "http://127.0.0.1:8080"

def req(m, p, d=None, t=None, timeout=30):
    url = BASE + p
    b = json.dumps(d).encode() if d else None
    h = {"Content-Type": "application/json"} if d else {}
    if t: h["Authorization"] = "Bearer " + t
    r = urllib.request.Request(url, data=b, headers=h, method=m)
    try:
        resp = urllib.request.urlopen(r, timeout=timeout)
        return resp.getcode(), json.loads(resp.read())
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read())
        except: return e.code, {}
    except Exception as e:
        return -1, {"err": str(e)}

print("="*60)
print("Smart Fitness 完整系统体检")
print("="*60)

# 1. 路由可用性
print("\n[1] 路由可用性")
r = json.loads(urllib.request.urlopen(BASE + "/openapi.json", timeout=5).read())
paths = sorted(r.get("paths", {}).keys())
v2 = [p for p in paths if "/api/v2/" in p]
print(f"  总路由: {len(paths)}, v2: {len(v2)}")

# 2. 注册测试号
u = f"audit{int(time.time())%100000}"
c, r = req("POST", "/api/v2/auth/register", {"username": u, "password": "pw123456"})
tok = r["token"]; uid = r["user_id"]
print(f"\n[2] Register/Login: ok (uid={uid})")

# 3. 训练流程完整跑
c, r = req("POST", "/api/v2/devices/register", {"device_id": "auditdev", "device_type": "esp32"}, tok)
print(f"[3] Device register: {c}")
c, r = req("POST", "/api/v2/training/start", {"device_id": "auditdev", "exercise": "squat"}, tok)
print(f"[4] Training start: {c} ok={r.get('ok')}")
c, r = req("POST", "/api/v2/training/stop", {"device_id": "auditdev"}, tok)
print(f"[5] Training stop: {c} ok={r.get('ok')}")

# 6. 7 类动作各灌一条数据
print("\n[6] 7 类动作 workout_summary (含 LLM 教练点评):")
for ex in ["squat", "push_up", "plank", "lunge", "jumping_jack", "bicep_curl", "shoulder_press"]:
    t0 = time.time()
    c, r = req("POST", "/api/v2/workout/summary",
        {"device_id": "auditdev", "exercise": ex, "reps": 12, "duration_s": 60, "avg_form_score": 82},
        tok, timeout=60)
    print(f"  {ex:<16} {c} time={time.time()-t0:.1f}s remark='{(r.get('coach_remark') or '')[:50]}...'")

# 7. 数据统计接口
print("\n[7] 数据统计")
for path in ["/api/v2/stats/daily", "/api/v2/stats/weekly", "/api/v2/stats/calendar",
             "/api/v2/stats/pb", "/api/v2/stats/streak", "/api/v2/achievements",
             "/api/v2/exercise/log?days=30", "/api/v2/exercise/summary?days=30"]:
    c, r = req("GET", path, t=tok)
    print(f"  {path}: {c}")

# 8. CSV 导出
import urllib.request as _ur
req_obj = _ur.Request(BASE + "/api/v2/export/csv?days=1", headers={"Authorization": "Bearer " + tok})
csv_bytes = _ur.urlopen(req_obj, timeout=5).read()
print(f"\n[8] CSV export: {len(csv_bytes)} bytes")

# 9. 推理性能 (并发压测)
print("\n[9] 推理性能压测 (10 并发 x 5 次)")
# 合成图
from io import BytesIO
from PIL import Image
img = Image.new("RGB", (240, 180), (100, 100, 100))
buf = BytesIO()
img.save(buf, format="JPEG", quality=60)
img_b64 = base64.b64encode(buf.getvalue()).decode()

def one_infer():
    t0 = time.time()
    c, r = req("POST", "/api/v2/vision/infer/full",
        {"image": img_b64, "device_id": "auditdev", "user_id": uid}, tok, timeout=15)
    return (time.time() - t0) * 1000, c

start = time.time()
results = []
with ThreadPoolExecutor(max_workers=10) as ex:
    futures = [ex.submit(one_infer) for _ in range(50)]
    for f in futures:
        results.append(f.result())
total = time.time() - start
times = [t for t, _ in results]
errors = sum(1 for _, c in results if c != 200)
print(f"  50 reqs in {total:.2f}s = {50/total:.1f} req/s")
print(f"  avg {sum(times)/len(times):.0f}ms  min {min(times):.0f}  max {max(times):.0f}  p95 {sorted(times)[47]:.0f}")
print(f"  errors: {errors}")

# 10. 关键接口延迟
print("\n[10] 关键接口延迟 (5 次平均)")
for path, m, d in [("/health", "GET", None),
                    ("/api/v2/stats/daily", "GET", None),
                    ("/api/v2/stats/calendar", "GET", None),
                    ("/api/v2/achievements", "GET", None)]:
    ts = []
    for _ in range(5):
        t0 = time.time()
        req(m, path, d, tok)
        ts.append((time.time()-t0)*1000)
    print(f"  {path:<35} avg {sum(ts)/len(ts):5.0f}ms")

print("\n" + "="*60)
print("体检完毕")
