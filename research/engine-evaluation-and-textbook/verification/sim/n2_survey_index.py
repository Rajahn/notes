#!/usr/bin/env python3
"""N2：『综述化』指数。对第 8–28 章每个编号小节（## N.k）统计：
- 标题是否点名具体方法/作者（含 ≥2 个连续拉丁字母的词，如 LIME、CN2、FOIL、DeepProbLog）；
- 小节正文里『作者+年份』式引用数（拉丁姓氏后 40 字符内出现 19xx/20xx）。
口径粗糙，仅作排序参考，结论以人工判读为准。用法：python3 -I n2_survey_index.py <src>"""
import re, sys, glob, os
src = sys.argv[1]
CITE = re.compile(r'[A-Z][a-z]+[^\n$]{0,40}?(?:19|20)\d\d')
for f in sorted(glob.glob(os.path.join(src, '*.md'))):
    b = os.path.basename(f)
    if not re.match(r'(0[89]|1\d|2[0-8])-', b):
        continue
    ch = b[:2].lstrip('0')
    raw = open(f, encoding='utf-8').read()
    body = raw.split('\n## 练习')[0]
    parts = re.split(r'^## (%s\.\d+ .*)$' % ch, body, flags=re.M)
    heads = parts[1::2]; texts = parts[2::2]
    # 去掉『这一章在全书中的位置』『本章小结』之类
    keep = [(h, t) for h, t in zip(heads, texts) if not re.search('全书中的位置|本章小结|局限与开放|实践清单|检查清单|报告什么', h)]
    named = [h for h, _ in keep if re.search(r'[A-Za-z]{2,}', re.sub(r'\$[^$]*\$', '', h))]
    cites = [len(CITE.findall(re.sub(r'\$[^$]*\$', '', t))) for _, t in keep]
    heavy = sum(1 for c in cites if c >= 4)
    print(f"{ch:>2}  小节={len(keep):2d}  点名方法/作者的小节={len(named):2d} ({len(named)/len(keep):.0%})  "
          f"引用≥4 的小节={heavy:2d} ({heavy/len(keep):.0%})  小节平均引用={sum(cites)/len(keep):.1f}")
