"""把 main.py 里所有 docstring 内含乱码的, 整段替换成短 docstring."""
p = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main.py"

with open(p, encoding="utf-8") as f:
    text = f.read()

import re

# 匹配多行 docstring """..."""
# 简单策略: 找所有 """开头 ... """结尾, 如果内部含 PUA 字符 (U+E000-F8FF) 或非法 surrogate, 替换
def is_bad(s):
    for c in s:
        cp = ord(c)
        if 0xE000 <= cp <= 0xF8FF:  # PUA
            return True
        if 0xD800 <= cp <= 0xDFFF:  # surrogate
            return True
        if cp == 0x20AC and "€" not in "OKstring":  # 误转义的欧元符号
            return True
    return False

# 找出所有三引号块 (re.DOTALL)
pattern = re.compile(r'"""(.*?)"""', re.DOTALL)
fixed = 0

def repl(m):
    global fixed
    inner = m.group(1)
    if is_bad(inner) or "€" in inner:
        fixed += 1
        return '"""."""'
    return m.group(0)

new_text = pattern.sub(repl, text)

# 同样处理 单引号 docstring '''
pattern2 = re.compile(r"'''(.*?)'''", re.DOTALL)
def repl2(m):
    global fixed
    inner = m.group(1)
    if is_bad(inner) or "€" in inner:
        fixed += 1
        return "'''.'''"
    return m.group(0)

new_text = pattern2.sub(repl2, new_text)

with open(p, "w", encoding="utf-8") as f:
    f.write(new_text)

print(f"replaced {fixed} bad docstrings")

# 验证
try:
    compile(new_text, p, "exec")
    print("FINAL compile OK")
except SyntaxError as e:
    print(f"STILL BROKEN line {e.lineno}: {e.msg}")
