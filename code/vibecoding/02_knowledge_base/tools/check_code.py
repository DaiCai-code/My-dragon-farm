import re, ast, glob, sys
bad = 0
total = 0
for f in sorted(glob.glob('KB/*.md')):
    src = open(f, encoding='utf-8').read()
    for m in re.finditer(r'```python\n(.*?)```', src, re.S):
        total += 1
        code = m.group(1)
        try:
            ast.parse(code)
        except SyntaxError as e:
            bad += 1
            line = src[:m.start()].count('\n') + 1
            # skip obvious pseudo/illustrative fragments
            print(f'{f}:{line}  {e.msg} -> {code.strip().splitlines()[:2]}')
print(f'total={total} bad={bad}')
