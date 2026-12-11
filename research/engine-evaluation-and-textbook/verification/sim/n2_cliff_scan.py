#!/usr/bin/env python3
"""N2：悬崖扫描。对每章正文，找 40 行窗口内形式化块（定义/定理/命题/引理/推论）+ 行间公式最密的位置，
并报告窗口内是否出现『代入数字/例子』字样。只用于给人工精读定位，不作结论。"""
import re, sys, glob, os
src = sys.argv[1]; W = 40
FORM = re.compile(r'^\*\*(定义|定理|命题|引理|推论)')
EX = re.compile(r'代入|例子|例如|\*\*例')
for f in sorted(glob.glob(os.path.join(src, '*.md'))):
    b = os.path.basename(f)
    if not re.match(r'(0[89]|1\d|2[0-8])-', b): continue
    lines = open(f, encoding='utf-8').read().split('\n')
    end = next((i for i, l in enumerate(lines) if l.startswith('## 练习')), len(lines))
    score = []
    disp_open = False
    marks = []
    for i, l in enumerate(lines[:end]):
        s = 0
        if FORM.match(l): s += 2
        if l.strip() == '$$' or l.strip().startswith('$$'):
            if not disp_open: s += 1
            disp_open = not disp_open if l.strip() == '$$' else disp_open
        marks.append(s)
    best = (0, 0)
    for i in range(0, max(1, end - W)):
        sc = sum(marks[i:i+W])
        if sc > best[0]: best = (sc, i)
    sc, i = best
    nform = sum(1 for l in lines[i:i+W] if FORM.match(l))
    hasex = any(EX.search(l) for l in lines[i:i+W])
    print(f"{b[:2]} 最密窗口 L{i+1}-L{i+W}: 形式块 {nform}，得分 {sc}，窗口内有代入/例子={hasex}")
