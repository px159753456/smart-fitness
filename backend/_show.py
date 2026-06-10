p = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main.py"
with open(p, encoding="utf-8") as f:
    lines = f.readlines()

# 看上下文找 docstring
for i in range(1470, 1510):
    print(i+1, repr(lines[i][:200]))
