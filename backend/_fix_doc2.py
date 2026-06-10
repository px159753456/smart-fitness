"""完整清理 main.py 中所有不平衡的 docstring."""
p = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main.py"

with open(p, encoding="utf-8") as f:
    lines = f.readlines()

# 策略: 扫描所有以 缩进+""" 开头的行, 找下一行的 """ 闭合
# 如果中间含中文乱码 (PUA / surrogate / 高位unicode), 整段替换成一行 """."""
import re

def is_bad_ch(c):
    cp = ord(c)
    if 0xE000 <= cp <= 0xF8FF: return True
    if 0xD800 <= cp <= 0xDFFF: return True
    # 一些常见乱码符号
    if c in "鈫€夛紝鎴?銆?" : return True
    return False

# 找所有 """ 块
i = 0
out = []
n_fixed = 0
while i < len(lines):
    l = lines[i]
    # 寻找单行 """..."""
    if l.count('"""') >= 2:
        out.append(l)
        i += 1
        continue
    # 寻找 """ 起点 (整行去空白后是 """ 或 含 """ 但没匹配)
    if '"""' in l:
        # 找闭合
        end = -1
        for j in range(i+1, min(i+100, len(lines))):
            if '"""' in lines[j]:
                end = j
                break
        if end > 0:
            # 检查内部是否有坏字符
            block = "".join(lines[i:end+1])
            if any(is_bad_ch(c) for c in block):
                # 替换整段为缩进 + """."""
                indent = l[:len(l) - len(l.lstrip())]
                out.append(indent + '"""."""\n')
                n_fixed += 1
                i = end + 1
                continue
        out.append(l)
        i += 1
        continue
    out.append(l)
    i += 1

with open(p, "w", encoding="utf-8") as f:
    f.writelines(out)

print(f"fixed {n_fixed} docstring blocks")

text = "".join(out)
try:
    compile(text, p, "exec")
    print("FINAL OK")
except SyntaxError as e:
    print(f"STILL BROKEN line {e.lineno}: {e.msg}")
