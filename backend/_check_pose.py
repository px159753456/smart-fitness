import sqlite3, time
con = sqlite3.connect('fitness.db')
cur = con.cursor()
print('=== 最近 15 条 pose_data ===')
rows = cur.execute("""
  SELECT id, session_id, datetime(timestamp,'unixepoch','localtime'),
         COALESCE(exercise_type,'-'), COALESCE(rep_count,0), COALESCE(form_score,-1),
         CASE WHEN landmarks_json IS NULL OR landmarks_json='null' OR length(landmarks_json)<20 THEN 'no_pose' ELSE 'POSE' END
  FROM pose_data ORDER BY id DESC LIMIT 15
""").fetchall()
for r in rows: print(' ', r)

print()
print('=== 今日统计 ===')
since = time.time() - 3600  # 1 小时内
total, has_pose = cur.execute("""
  SELECT COUNT(*),
         SUM(CASE WHEN landmarks_json IS NOT NULL AND landmarks_json!='null' AND length(landmarks_json)>20 THEN 1 ELSE 0 END)
  FROM pose_data WHERE timestamp >= ?
""", (since,)).fetchone()
print(f'最近 1 小时: 总记录 {total}, 检测到人体 {has_pose or 0}')

print()
print('=== 各运动类型计数 ===')
for r in cur.execute("SELECT COALESCE(exercise_type,'-'), COUNT(*) FROM pose_data WHERE timestamp >= ? GROUP BY exercise_type", (since,)).fetchall():
    print(' ', r)
