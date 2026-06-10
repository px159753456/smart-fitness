# coding: utf-8
"""完整 WS 测试: 模拟 ESP32 上报 + APP 订阅 coach 频道, 验证骨架点能否端到端流转"""
import asyncio, json, time, base64, os
from io import BytesIO

try:
    import websockets
except ImportError:
    print("PIP install websockets first")
    import subprocess; subprocess.check_call(["pip","install","websockets"]); import websockets

import urllib.request

BASE = "http://127.0.0.1:8080"
WS_BASE = "ws://127.0.0.1:8080"

def http(m, p, d=None, t=None):
    b = json.dumps(d).encode() if d else None
    h = {"Content-Type":"application/json"} if d else {}
    if t: h["Authorization"] = "Bearer " + t
    req = urllib.request.Request(BASE+p, data=b, headers=h, method=m)
    try:
        return urllib.request.urlopen(req, timeout=30).read()
    except urllib.error.HTTPError as e:
        return e.read()

async def main():
    # 注册用户
    u = f"wstest{int(time.time())%10000}"
    r = json.loads(http("POST", "/api/v2/auth/register", {"username":u, "password":"pw123456"}))
    tok = r["token"]; uid = r["user_id"]
    print(f"user_id={uid}")

    # 启动训练
    http("POST", "/api/v2/devices/register", {"device_id":"wstestdev","device_type":"esp32"}, tok)
    http("POST", "/api/v2/training/start", {"device_id":"wstestdev","exercise":"squat"}, tok)
    print("training started")

    # 模拟 APP 订阅 coach 频道
    received = []
    async def app_listen():
        url = f"{WS_BASE}/ws/coach/{uid}"
        async with websockets.connect(url) as ws:
            print(f"APP connected to {url}")
            for _ in range(5):
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=15)
                    data = json.loads(msg)
                    received.append(data)
                    print(f"  RECV type={data.get('type')} reps={data.get('rep_count') or data.get('reps')} exercise={data.get('exercise')} landmarks={len(data.get('landmarks') or [])}")
                except asyncio.TimeoutError:
                    print("  recv timeout")
                    break

    # 模拟 ESP32 发推理请求
    async def esp32_pump():
        await asyncio.sleep(0.5)  # 等 APP 先连上
        from PIL import Image
        img = Image.new("RGB", (240, 180), (50, 50, 50))
        buf = BytesIO(); img.save(buf, format="JPEG", quality=60)
        img_b64 = base64.b64encode(buf.getvalue()).decode()
        for i in range(5):
            t0 = time.time()
            res = http("POST", "/api/v2/vision/infer/full",
                {"image": img_b64, "device_id": "wstestdev", "user_id": uid}, tok)
            r = json.loads(res)
            print(f"  ESP32 frame {i}: infer={r.get('inference_ms')}ms paused={r.get('paused')} interval={r.get('next_interval_ms')}ms")
            await asyncio.sleep(0.5)

    # 并行执行
    await asyncio.gather(app_listen(), esp32_pump())

    # 停训练
    http("POST", "/api/v2/training/stop", {"device_id":"wstestdev"}, tok)
    print(f"\n收到 {len(received)} 条 coach_update 消息")
    print("PASS" if len(received) >= 3 else "FAIL (need >=3)")

asyncio.run(main())
