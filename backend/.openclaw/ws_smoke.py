# -*- coding: utf-8 -*-
"""WebSocket smoke - 测试代码里真实存在的 WS 路径。"""
import asyncio, json, sys, time
import websockets

async def try_ws(url, send=None, expect_recv=True, timeout=4):
    t0 = time.time()
    try:
        async with websockets.connect(url, open_timeout=timeout) as ws:
            msg = None
            if send is not None:
                await ws.send(send if isinstance(send, str) else json.dumps(send))
            if expect_recv:
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=timeout)
                except asyncio.TimeoutError:
                    msg = '<no msg in {}s>'.format(timeout)
            await ws.close()
            dt = round((time.time()-t0)*1000,1)
            print(f'OK   {url}  {dt}ms  recv={str(msg)[:80]}')
            return True
    except Exception as e:
        dt = round((time.time()-t0)*1000,1)
        print(f'FAIL {url}  {dt}ms  err={type(e).__name__}:{str(e)[:80]}')
        return False

async def main():
    results = {}
    # 任务里要求的 (实际可能不存在)
    results['/ws/coach/test_user'] = await try_ws('ws://127.0.0.1:8080/ws/coach/test_user')
    # 实际代码中的
    results['/ws/hc-sess-1'] = await try_ws('ws://127.0.0.1:8080/ws/hc-sess-1')
    results['/api/v2/ws/session/hc'] = await try_ws('ws://127.0.0.1:8080/api/v2/ws/session/hc',
                                                    send={'type':'ping'})
    print('SUMMARY', json.dumps(results))
    with open('.openclaw/ws_results.json','w',encoding='utf-8') as f:
        json.dump(results, f, indent=2)

asyncio.run(main())
