"""Fix encoding/syntax issues in main.py."""
import re
p = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main.py"
with open(p, encoding="utf-8") as f:
    text = f.read()

orig_len = len(text)
fixes = 0

# 找所有 detail=" 后面是中文乱码且引号缺失的行 (典型: detail="...?) )
# 简单策略: 找 detail="...?)\n 替换成 detail="error")
pattern = re.compile(r'detail="[^"]{0,80}?\?\)')
new_text = pattern.sub('detail="error")', text)
fixes = len(pattern.findall(text))

# 另一种: 匹配 ", \n) 之类不完整的字符串
# 找 raise HTTPException 包含中文乱码 detail
lines = new_text.split("\n")
for i, l in enumerate(lines):
    if "HTTPException" in l and "detail=" in l:
        # 试解析这一行是否合法
        try:
            compile(l.strip(), "<test>", "exec")
        except SyntaxError:
            # 把整行 detail="..." 替换成 detail="error"
            lines[i] = re.sub(r'detail="[^"]*$', 'detail="error")', l)
            if lines[i] == l:
                # 还是没改, 直接重写
                indent = l[:len(l) - len(l.lstrip())]
                lines[i] = indent + 'raise HTTPException(status_code=400, detail="error")'
            fixes += 1
new_text = "\n".join(lines)

if fixes > 0:
    with open(p, "w", encoding="utf-8") as f:
        f.write(new_text)
    print(f"FIXED {fixes} broken HTTPException lines, len {orig_len} -> {len(new_text)}")
else:
    print("no fix needed")

# 验证
try:
    compile(new_text, p, "exec")
    print("compile OK")
except SyntaxError as e:
    print(f"STILL BROKEN at line {e.lineno}: {e.msg}")
    # print 周围
    bad = new_text.split("\n")[max(0, e.lineno-3):e.lineno+2]
    for j, x in enumerate(bad):
        print(f"  {e.lineno-2+j}: {x!r}")
