#!/usr/bin/env python3
"""N3 交叉引用与引擎钩子词计数：第 29–48 章正文（全文件）里，
指向甲篇（设计书）的引用、引擎特有概念的出现次数。
用法：python3 -I n3_crossref.py [notes_root]
口径：按行子串计数（同一行多次出现计 1 行），只读文件。"""
import sys, glob, os, re
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'notes'
TERMS = {
    '甲篇': r'甲篇',
    '四态/未知值': r'四态|known|absent|未知值',
    '未知(任意)': r'未知',
    '冻结': r'冻结',
    '回执': r'回执',
    '惰性/$if/$first': r'惰性|\$if|\$first|短路',
    '屏蔽/消融': r'屏蔽|消融|ablat',
    '可行池/双阈值': r'可行池|双阈值|双 ?80|可行集',
    '踏脚石/新颖性': r'踏脚石|stepping|novelty|新颖性搜索',
    '稀疏/罕见/基率': r'稀疏模块|罕见|基率|base rate',
    '止损/无效停止': r'止损|futility|无效停止',
}
rows = []
for n in range(29, 49):
    f = glob.glob(os.path.join(ROOT, f'theory/src/{n:02d}-*.md'))[0]
    lines = open(f, encoding='utf-8').read().split('\n')
    rows.append((n, {k: sum(1 for l in lines if re.search(p, l)) for k, p in TERMS.items()}))
print('ch\t' + '\t'.join(TERMS))
for n, d in rows:
    print(f'{n}\t' + '\t'.join(str(d[k]) for k in TERMS))
print('合计\t' + '\t'.join(str(sum(d[k] for _, d in rows)) for k in TERMS))
print('出现章数\t' + '\t'.join(str(sum(1 for _, d in rows if d[k])) for k in TERMS))
# 甲篇第 1 章“延伸”指向乙篇的章号
d1 = open(os.path.join(ROOT, 'design/src/01-problem-and-goals.md'), encoding='utf-8').read()
ext = d1[d1.index('## 1.9 延伸'):]
nums = sorted({int(x) for x in re.findall(r'第\s*([0-9]+)', ext)} | {int(x) for x in re.findall(r'[、–-]\s*([0-9]+)\s*章', ext)})
print('甲篇第1章延伸指向的乙篇章号(含0.7节记为0):', nums, '；其中 >=29 的：', [x for x in nums if x >= 29])
