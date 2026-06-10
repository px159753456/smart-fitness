"""模拟器内 WS 客户端测试: 看后端是否真的能往 WS 推消息"""
import asyncio, sys, json
try:
    import websockets
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "websockets"])
    import websockets

async def main():
    url = "ws://127.0.0.1:8080/ws/coach/31"
    print(f"connecting {url}")
    async with websockets.connect(url) as ws:
        print("OPEN")
        msg_count = 0
        try:
            while msg_count < 5:
                msg = await asyncio.wait_for(ws.recv(), timeout=15)
                msg_count += 1
                try:
                    d = json.loads(msg)
                    print(f"[#{msg_count}] type={d.get('type')} ex={d.get('exercise_type')} reps={d.get('rep_count')} score={d.get('form_score')} keys={list(d.keys())[:6]}")
                except Exception:
                    print(f"[#{msg_count}] raw: {msg[:200]}")
        except asyncio.TimeoutError:
            print(f"TIMEOUT after {msg_count} messages")
        print(f"DONE, got {msg_count} messages")

asyncio.run(main())
