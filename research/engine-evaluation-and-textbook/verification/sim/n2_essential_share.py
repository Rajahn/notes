#!/usr/bin/env python3
"""N2：按小节估算『造引擎必需』内容占卷二至卷五正文的比例。必需小节清单是人工判读（结论见教材蓝图第 6 节），
字数口径同 n2_slope_profile.py（CJK 字 + 拉丁词，公式不计）。分母 = 各章正文（不含练习、答案、文献）。"""
import re, sys, glob, os
src = sys.argv[1]
ESS = {8:[6,13], 9:[1,3,4,9,11], 10:[], 11:[1,11], 12:[12,13], 13:[1,2,5,8,9], 14:[2,3,4,5,9,10],
       15:[1,7,11,12,14,16], 16:[2,3,7,11,12,13], 17:[2,4,6,7,12,13], 18:[1,2,4,6,8,9,10],
       19:[6], 20:[], 21:[10,11], 22:[2], 23:[2,8], 24:[1], 25:[3,16], 26:[6,9],
       27:[3,4,5,6,10,11], 28:[6,7,8,10]}
CJK = re.compile(r'[一-鿿]'); WORD = re.compile(r'[A-Za-z]+')
def wc(t):
    t = re.sub(r'\$\$.*?\$\$', ' ', t, flags=re.S); t = re.sub(r'\$[^$\n]+\$', ' ', t)
    return len(CJK.findall(t)) + len(WORD.findall(t))
tot_all = tot_ess = 0
for f in sorted(glob.glob(os.path.join(src, '*.md'))):
    b = os.path.basename(f)
    if not re.match(r'(0[89]|1\d|2[0-8])-', b): continue
    ch = int(b[:2]); raw = open(f, encoding='utf-8').read()
    body = raw.split('\n## 练习')[0]
    parts = re.split(r'^## %d\.(\d+) .*$' % ch, body, flags=re.M)
    secs = {int(n): wc(t) for n, t in zip(parts[1::2], parts[2::2])}
    allw = wc(body); essw = sum(secs.get(k, 0) for k in ESS[ch])
    tot_all += allw; tot_ess += essw
    print(f"{ch:2d}  正文 {allw:6d} 字  必需 {essw:6d} 字  占 {essw/allw:5.1%}")
print(f"合计 正文 {tot_all} 字，必需 {tot_ess} 字，占 {tot_ess/tot_all:.1%}")
