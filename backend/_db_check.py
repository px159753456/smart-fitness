import sqlite3, time
db = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\fitness.db"
c = sqlite3.connect(db)
tables = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("tables:", tables)
now = int(time.time())
since = now - 600
# 找最近 10 分钟的所有可能 pose 表
for t in tables:
    if 'pose' in t.lower() or 'session' in t.lower() or 'log' in t.lower():
        try:
            cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})").fetchall()]
            # 找 ts 列
            ts_col = None
            for cn in ('ts','created_at','timestamp'):
                if cn in cols:
                    ts_col = cn; break
            if ts_col:
                cnt = c.execute(f"SELECT COUNT(*) FROM {t} WHERE {ts_col} > ?", (since,)).fetchone()[0]
                print(f"{t}: cols={cols[:8]} ts_col={ts_col} recent_10min={cnt}")
                if cnt > 0:
                    rows = c.execute(f"SELECT * FROM {t} WHERE {ts_col} > ? ORDER BY {ts_col} DESC LIMIT 5", (since,)).fetchall()
                    for r in rows:
                        print(" ", r[:6], "..." if len(r)>6 else "")
            else:
                print(f"{t}: cols={cols[:8]} no ts col")
        except Exception as e:
            print(f"{t}: error {e}")
