# coding: utf-8
PATH = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main_v2_extra.py"
ADD = """


# ============================================================
# Export CSV (用户数据导出)
# ============================================================
@app.get("/api/v2/export/csv")
async def x_export_csv(req: Request):
    \"\"\"导出 exercise_log 所有数据为 CSV.\"\"\"
    u = _user(req)
    if not u:
        return _unauth()
    days = int(req.query_params.get("days") or 365)
    cutoff = int(time.time()) - days * 86400
    c = _db()
    try:
        rows = c.execute(
            \"\"\"SELECT log_id, exercise_type, reps, duration_s, avg_form_score,
                       device_id, created_at,
                       datetime(created_at, 'unixepoch', 'localtime') as ts_local
                FROM exercise_log WHERE user_id=? AND created_at>=?
                ORDER BY created_at DESC\"\"\",
            (u["user_id"], cutoff)
        ).fetchall()
    finally:
        c.close()

    import io, csv
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["log_id","exercise_type","reps","duration_s","avg_form_score","device_id","created_at","timestamp"])
    for r in rows:
        w.writerow([r["log_id"], r["exercise_type"] or "", r["reps"] or 0,
                    r["duration_s"] or 0, r["avg_form_score"] or "",
                    r["device_id"] or "", r["created_at"], r["ts_local"]])

    from fastapi.responses import Response
    return Response(
        content=out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=workout_{u['user_id']}_{int(time.time())}.csv"}
    )
"""
with open(PATH, "a", encoding="utf-8") as f:
    f.write(ADD)
print("export/csv added,", len(ADD))
