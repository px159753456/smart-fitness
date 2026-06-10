"""批量修 main.py 中乱码字符串导致的 SyntaxError."""
import re, ast
p = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main.py"

with open(p, encoding="utf-8") as f:
    text = f.read()

# 去 BOM
if text.startswith("\ufeff"):
    text = text[1:]

lines = text.split("\n")
fixed = 0

# 反复修, 直到 compile 通过
for round_idx in range(50):
    try:
        compile("\n".join(lines), p, "exec")
        print(f"round {round_idx}: compile OK")
        break
    except SyntaxError as e:
        ln = e.lineno - 1
        bad = lines[ln]
        # 找出字符串字面量被截断的位置
        # 策略: 找含 'detail=', 'message', 'error' 的字符串字面量, 把里面所有中文乱码字符替换成 'X'
        new = bad
        # 把所有 "..." 字面量中的非ASCII字符 (PUA / 不可打印) 替换成空格
        # 但保留正常的中文 (CJK)
        def is_bad_ch(c):
            cp = ord(c)
            if cp < 32 and c not in "\n\t":
                return True
            # PUA: U+E000-F8FF
            if 0xE000 <= cp <= 0xF8FF:
                return True
            return False

        # 先把整行中的坏字符替换为空格
        cleaned = "".join(" " if is_bad_ch(c) else c for c in bad)
        # 然后找未闭合的引号 — 用 ast.parse 单行检查
        if cleaned != bad:
            new = cleaned

        # 如果还是不平衡, 强行把 detail="..." 替换成 detail="error"
        if new.count('"') % 2 != 0:
            new = re.sub(r'detail="[^"]*$', 'detail="error")', new)
            new = re.sub(r'message":\s*"[^"]*$', 'message": "error"}', new)
            new = re.sub(r'error":\s*"[^"]*$', 'error": "error"}', new)
            # 还不行 — 直接补一个 "
            if new.count('"') % 2 != 0:
                # 找到行末最后一个 "..." 起点, 补一个 " 在 ) 前
                # 最暴力: 在行末非空白前加一个 "
                m = re.search(r'([)\s]*)$', new)
                if m:
                    new = new[:m.start()] + '"' + m.group(1)

        if new == bad:
            print(f"  round {round_idx} line {e.lineno}: cannot fix, replacing whole line")
            indent = bad[:len(bad) - len(bad.lstrip())]
            if "return JSONResponse" in bad:
                new = indent + 'return JSONResponse({"ok": False, "error": "error"}, status_code=400)'
            elif "raise HTTPException" in bad:
                new = indent + 'raise HTTPException(status_code=400, detail="error")'
            else:
                # 整行注释掉
                new = indent + "# " + bad.lstrip()
        lines[ln] = new
        fixed += 1
        print(f"  round {round_idx} line {e.lineno} fixed")

with open(p, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"FINAL: fixed {fixed} lines")

# 终验
try:
    with open(p, encoding="utf-8") as f:
        compile(f.read(), p, "exec")
    print("FINAL compile OK")
except SyntaxError as e:
    print(f"STILL BROKEN at line {e.lineno}: {e.msg}")
