"""_test_main_endpoints.py - 测 main.py 8080 端的关键路由."""
import requests, sys
sys.path.insert(0, r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend")
import auth

BASE = "http://127.0.0.1:8080"

print("=== 1) health ===")
r = requests.get(f"{BASE}/health", timeout=5)
print(r.status_code, r.json())

print("\n=== 2) auth login ===")
auth.init_auth_db()
r = auth.login("hjl", "hjl12345")
token = r.get("token") or ""
print(f"login ok={bool(token)}, uid={r.get('user_id')}")
H = {"Authorization": f"Bearer {token}"}

print("\n=== 3) training start ===")
r = requests.post(f"{BASE}/api/v2/training/start",
                  json={"device_id": "esp32cam-001", "user_id": 31, "exercise": "squat"},
                  timeout=5)
print(r.status_code, r.json())

print("\n=== 4) training active ===")
r = requests.get(f"{BASE}/api/v2/training/active", timeout=5)
print(r.status_code, r.json())

print("\n=== 5) infer/full (空图测控制字段) ===")
r = requests.post(f"{BASE}/api/v2/vision/infer/full",
                  json={"device_id": "esp32cam-001", "image_base64": ""},
                  timeout=10)
d = r.json()
print(r.status_code, "paused=", d.get("paused"), "hint=", d.get("exercise_hint"),
      "interval=", d.get("next_interval_ms"))

print("\n=== 6) training stop ===")
r = requests.post(f"{BASE}/api/v2/training/stop",
                  json={"device_id": "esp32cam-001"}, timeout=5)
print(r.status_code, r.json())

print("\n=== 7) infer/full 停止后 (应 paused=true, 5000ms) ===")
r = requests.post(f"{BASE}/api/v2/vision/infer/full",
                  json={"device_id": "esp32cam-001", "image_base64": ""},
                  timeout=10)
d = r.json()
print(r.status_code, "paused=", d.get("paused"), "interval=", d.get("next_interval_ms"))

print("\n=== 8) AI daily_summary (主端口 8080) ===")
r = requests.post(f"{BASE}/api/v2/ai/daily_summary", headers=H, timeout=60)
print(r.status_code)
print((r.json().get("summary") or "")[:300])

print("\n=== DONE ===")
