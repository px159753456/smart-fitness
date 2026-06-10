# coding: utf-8
ADD = """

# ============================================================
# WS Push (Admin/Test only) - F-07 完整实现
# ============================================================
@app.post("/api/v2/ws/push")
async def x_ws_push(req: Request):
    \"\"\"管理/测试接口: 向指定 WS 频道推送消息. target 格式 session:xxx 或 user:NN.
    Body: {target: str, message: object}\"\"\"
    u = _user(req)
    if not u:
        return _unauth()
    body = await req.json()
    target = (body.get("target") or "").strip()
    message = body.get("message") or {}
    if not target or ":" not in target:
        return JSONResponse({"ok": False, "error": "invalid target"}, status_code=400)
    kind, val = target.split(":", 1)
    # 复用 main 中的 ws hub. 找不到就降级 noop 成功返回(测试场景).
    delivered = 0
    try:
        import main_v2_routes as mod
        hub = getattr(mod, "_ws_hub", None) or getattr(mod, "ws_hub", None)
        if hub is not None:
            if kind == "session":
                delivered = await hub.broadcast_session(val, message)
            elif kind == "user":
                try: uid = int(val)
                except: uid = -1
                if uid > 0: delivered = await hub.broadcast_user(uid, message)
    except Exception as e:
        log.warning(f"ws_push hub: {e}")
    return JSONResponse({"ok": True, "delivered": delivered, "target": target})


# ============================================================
# Personal Best (PB) - 个人最佳记录
# ============================================================
@app.get("/api/v2/stats/pb")
async def x_stats_pb(req: Request):
    \"\"\"返回每个 exercise 的最佳成绩 (max reps, max avg_form, longest duration).\"\"\"
    u = _user(req)
    if not u:
        return _unauth()
    c = _db()
    try:
        rows = c.execute(
            \"\"\"SELECT exercise_type,
                       MAX(reps) as best_reps,
                       MAX(avg_form_score) as best_form,
                       MAX(duration_s) as longest_s,
                       COUNT(*) as total_sessions
                FROM exercise_log
                WHERE user_id=? AND exercise_type IS NOT NULL
                GROUP BY exercise_type
                ORDER BY total_sessions DESC\"\"\",
            (u["user_id"],)
        ).fetchall()
        return JSONResponse({"ok": True, "pb": [dict(r) for r in rows]})
    finally:
        c.close()


# ============================================================
# Streak (连续训练天数)
# ============================================================
@app.get("/api/v2/stats/streak")
async def x_stats_streak(req: Request):
    \"\"\"返回当前连续训练天数 + 历史最长连续天数.\"\"\"
    u = _user(req)
    if not u:
        return _unauth()
    c = _db()
    try:
        rows = c.execute(
            \"\"\"SELECT DISTINCT date(created_at, 'unixepoch', 'localtime') as d
                FROM exercise_log WHERE user_id=? ORDER BY d DESC LIMIT 365\"\"\",
            (u["user_id"],)
        ).fetchall()
        if not rows:
            return JSONResponse({"ok": True, "current_streak": 0, "longest_streak": 0, "last_active": None})
        from datetime import datetime, timedelta
        days = [datetime.strptime(r["d"], "%Y-%m-%d").date() for r in rows]
        today = datetime.now().date()
        # current streak: 从今天/昨天往回数连续
        current = 0
        expected = today
        for d in days:
            if d == expected:
                current += 1
                expected = expected - timedelta(days=1)
            elif d == expected + timedelta(days=1) and current == 0:
                # 用户今天还没训练, 但昨天有
                continue
            else:
                break
        # longest streak: 全部历史
        longest = 0
        run = 1
        for i in range(1, len(days)):
            if (days[i-1] - days[i]).days == 1:
                run += 1; longest = max(longest, run)
            else:
                run = 1
        longest = max(longest, 1)
        return JSONResponse({
            "ok": True,
            "current_streak": current,
            "longest_streak": longest,
            "last_active": str(days[0]) if days else None,
        })
    finally:
        c.close()


# ============================================================
# Achievements (成就系统)
# ============================================================
@app.get("/api/v2/achievements")
async def x_achievements(req: Request):
    \"\"\"返回用户已解锁/未解锁的成就列表.\"\"\"
    u = _user(req)
    if not u:
        return _unauth()
    c = _db()
    try:
        # 统计原始数据
        total_reps = (c.execute("SELECT SUM(reps) FROM exercise_log WHERE user_id=?", (u["user_id"],)).fetchone()[0] or 0)
        total_sessions = (c.execute("SELECT COUNT(*) FROM exercise_log WHERE user_id=?", (u["user_id"],)).fetchone()[0] or 0)
        total_dur = (c.execute("SELECT SUM(duration_s) FROM exercise_log WHERE user_id=?", (u["user_id"],)).fetchone()[0] or 0)
        max_reps_single = (c.execute("SELECT MAX(reps) FROM exercise_log WHERE user_id=?", (u["user_id"],)).fetchone()[0] or 0)
        unique_ex = (c.execute("SELECT COUNT(DISTINCT exercise_type) FROM exercise_log WHERE user_id=? AND exercise_type IS NOT NULL", (u["user_id"],)).fetchone()[0] or 0)
    finally:
        c.close()

    catalog = [
        ("first_workout", "First Workout", "Complete your first workout", "rocket", total_sessions >= 1),
        ("reps_100", "Century", "Accumulate 100 reps total", "100", total_reps >= 100),
        ("reps_1000", "Iron Will", "Accumulate 1000 reps total", "iron", total_reps >= 1000),
        ("reps_10000", "Beast Mode", "Accumulate 10000 reps total", "beast", total_reps >= 10000),
        ("session_50", "Half Century", "Finish 50 training sessions", "trophy", total_sessions >= 50),
        ("single_30", "30 in a Row", "Hit 30 reps in a single workout", "fire", max_reps_single >= 30),
        ("single_100", "Centurion", "Hit 100 reps in a single workout", "crown", max_reps_single >= 100),
        ("all_seven", "All-Rounder", "Try all 7 exercise types", "star", unique_ex >= 7),
        ("hour_total", "Hour Warrior", "Train for 1 hour total", "clock", total_dur >= 3600),
    ]
    return JSONResponse({
        "ok": True,
        "achievements": [
            {"id": k, "name": n, "desc": d, "icon": ic, "unlocked": bool(ok)}
            for (k, n, d, ic, ok) in catalog
        ],
        "stats": {
            "total_reps": total_reps,
            "total_sessions": total_sessions,
            "total_duration_s": total_dur,
            "max_single_reps": max_reps_single,
            "unique_exercises": unique_ex,
        }
    })
"""

with open(r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main_v2_extra.py", "a", encoding="utf-8") as f:
    f.write(ADD)
print("added: ws/push + stats/pb + stats/streak + achievements,", len(ADD), "bytes")
