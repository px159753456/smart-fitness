"""_test_volc.py - 测试火山方舟 ark coding plan."""
import urllib.request, json, ssl, traceback

URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
KEY = "ark-e73a1e0d-3945-4689-ae4c-61a63f2f8be4-03b0f"

# 火山方舟需要 endpoint id (ep-xxx) 或 model 直连 id (doubao-xxx-date)
# coding plan 可能给你的就是一个 endpoint 或者直接 model
CANDIDATES = [
    "doubao-seed-1-6-250615",
    "doubao-seed-1-6-flash-250715",
    "doubao-1-5-pro-32k-250115",
    "doubao-1-5-pro-256k-250115",
    "doubao-1-5-lite-32k-250115",
    "doubao-pro-32k-241215",
    "doubao-lite-32k-241215",
    "doubao-seed-code-250403",
    "doubao-1-5-thinking-pro-250415",
    "ep-20250101000000-xxxxx",  # 占位
]

for model in CANDIDATES:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": "你是哪个模型? 用一句话回答, 不超过30字."}],
        "max_tokens": 100,
        "temperature": 0.3,
    }).encode("utf-8")
    req = urllib.request.Request(URL, data=body, method="POST")
    req.add_header("Authorization", f"Bearer {KEY}")
    req.add_header("Content-Type", "application/json")
    try:
        r = urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context())
        d = json.loads(r.read().decode("utf-8"))
        msg = d["choices"][0]["message"]["content"]
        print(f"OK   {model}: {msg[:120]}")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="ignore")[:200]
        print(f"FAIL {model}: HTTP {e.code} - {err}")
    except Exception as e:
        print(f"FAIL {model}: {type(e).__name__}: {str(e)[:150]}")
