# coding: utf-8
"""推理性能 - 用合成图测"""
import urllib.request, json, time, base64
from io import BytesIO

# 生成 320x240 假图 (黑色 JPEG)
try:
    from PIL import Image
    img = Image.new("RGB", (320, 240), (50, 50, 50))
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=70)
    raw = buf.getvalue()
except Exception as e:
    # fallback: 写死的 1x1 JPEG
    raw = bytes.fromhex("ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b08000100010101011100ffc4001f0000010501010101010100000000000000000102030405060708090a0bffc400b5100002010303020403050504040000017d01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9faffc4001f0100030101010101010101010000000000000102030405060708090a0bffc400b51100020102040403040705040400010277000102031104052131061241510761711322328108144291a1b1c109233352f0156272d10a162434e125f11718191a262728292a35363738393a434445464748494a535455565758595a636465666768696a737475767778797a82838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae2e3e4e5e6e7e8e9eaf2f3f4f5f6f7f8f9faffda000c03010002110311003f00fd")
print(f"image bytes: {len(raw)}")
img_b64 = base64.b64encode(raw).decode()

# 注册
u = f"perf{int(time.time())%10000}"
req = urllib.request.Request("http://127.0.0.1:8080/api/v2/auth/register",
    data=json.dumps({"username":u,"password":"pw123456"}).encode(),
    headers={"Content-Type":"application/json"}, method="POST")
r = json.loads(urllib.request.urlopen(req, timeout=5).read())
tok = r["token"]
uid = r["user_id"]

# 跑 10 次
times = []; infer_times = []
for i in range(10):
    t0 = time.time()
    req = urllib.request.Request("http://127.0.0.1:8080/api/v2/vision/infer/full",
        data=json.dumps({"image": img_b64, "device_id": "perf", "user_id": uid}).encode(),
        headers={"Content-Type":"application/json","Authorization":"Bearer "+tok}, method="POST")
    resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
    dt = (time.time()-t0)*1000
    times.append(dt)
    if resp.get("inference_ms"): infer_times.append(resp["inference_ms"])
    if i == 0:
        print(f"first: rt={dt:.0f}ms infer={resp.get('inference_ms')}ms detected={resp.get('detected')}")

print(f"\nROUND-TRIP: avg {sum(times)/len(times):.0f}ms  min {min(times):.0f}  max {max(times):.0f}  p95 {sorted(times)[8]:.0f}")
if infer_times:
    print(f"INFERENCE:  avg {sum(infer_times)/len(infer_times):.0f}ms  min {min(infer_times):.0f}  max {max(infer_times):.0f}")
