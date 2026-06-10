"""测试 AI 规划师所有接口."""
import requests, auth, json
auth.init_auth_db()
r = auth.login("hjl", "hjl12345")
token = r["token"]
print(f"login OK, uid={r['user_id']}, token len={len(token)}")

BASE = "http://127.0.0.1:8081"
H = {"Authorization": f"Bearer {token}"}

print("\n=== 1) health ===")
print(requests.get(f"{BASE}/api/ai/health").json())

print("\n=== 2) daily_summary ===")
resp = requests.post(f"{BASE}/api/ai/daily_summary", headers=H, timeout=60)
d = resp.json()
print(f"ok={d.get('ok')}")
print(f"summary:\n{d.get('summary')}")

print("\n=== 3) meal_suggestion ===")
resp = requests.post(f"{BASE}/api/ai/meal_suggestion", headers=H, timeout=60)
d = resp.json()
print(f"intensity={d.get('intensity')} total_reps={d.get('total_reps')}")
print(f"suggestion:\n{d.get('suggestion')}")

print("\n=== 4) chat ===")
resp = requests.post(f"{BASE}/api/ai/chat", headers=H, timeout=60, json={
    "message": "我下周想冲刺一下深蹲, 怎么安排?"
})
d = resp.json()
print(f"reply:\n{d.get('reply')}")

print("\n=== 5) weekly_report ===")
resp = requests.post(f"{BASE}/api/ai/weekly_report", headers=H, timeout=60)
d = resp.json()
print(f"report:\n{d.get('report')}")

print("\n=== 6) plan_generate (4 周增肌) ===")
resp = requests.post(f"{BASE}/api/ai/plan_generate", headers=H, timeout=120, json={
    "goal": "增肌, 提升上肢力量, 8 周内引体向上从 5 个提到 12 个",
    "weeks": 4
})
d = resp.json()
print(f"ok={d.get('ok')} inserted={d.get('inserted')}")
if d.get("plans"):
    print(f"first 3 plans: {json.dumps(d['plans'][:3], ensure_ascii=False, indent=2)}")
if d.get("error"):
    print(f"error: {d.get('error')}")
    print(f"raw: {d.get('raw', '')[:300]}")
