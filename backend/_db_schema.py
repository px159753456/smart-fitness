import sqlite3, os
c = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fitness.db'))
for n, s in c.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
    print('==', n)
    print(s or '')
    print()
