"""_test_real.py - 用真实视频中间帧测分类器."""
import sys, os, cv2, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pose_engine import PoseEngine

eng = PoseEngine()

print("=== 5 类真实视频中间帧 self-test ===")
VID_ROOT = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\datasets\videos"
hits = total = 0
for label in ["squat", "push_up", "plank", "lunge", "jumping_jack"]:
    vids = glob.glob(os.path.join(VID_ROOT, label, "*.mp4"))
    if not vids:
        print(f"  no videos for {label}")
        continue
    for vp in vids[:2]:  # 每类测 2 个视频
        cap = cv2.VideoCapture(vp)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        # 测中间 + 1/4 + 3/4 三个时刻
        for ratio in (0.25, 0.5, 0.75):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * ratio))
            ok, frame = cap.read()
            if not ok:
                continue
            res = eng.infer_from_image(frame)
            pred = res.get("exercise") or "no_pose"
            total += 1
            mark = "PASS" if pred == label else "FAIL"
            if mark == "PASS":
                hits += 1
            print(f"  {mark} {os.path.basename(vp)[:18]:18s} t={ratio:.2f} truth={label:14s} pred={pred:14s} "
                  f"conf={res.get('confidence', 0):.2f} score={res.get('form_score', '-')}")
        cap.release()

print(f"\n=== ACC on real video center frames: {hits}/{total} = {hits/max(1,total)*100:.1f}% ===")
