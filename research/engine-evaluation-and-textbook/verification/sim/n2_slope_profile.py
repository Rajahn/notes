#!/usr/bin/env python3
"""N2 坡度剖面：统计乙篇卷二至卷五（第 8–28 章）的形式化密度、铺垫长度、练习与工程挂接。
用法：python3 -I n2_slope_profile.py notes/theory/src  [--csv out.csv]
口径（全部写死，便于复核）：
- 字数 = CJK 字符数 + 拉丁单词数（公式 $...$ 内文字不计）。
- 形式化块 = 行首 **定义/定理/命题/引理/推论 ...**；证明 = 行首 '#### 证明' 或 '**证明'。
- 行间公式 = 文中 '$$' 出现次数 / 2。
- 正文 = 从文件开头到 '## 练习' 之前；位置百分比按正文字数计。
- 铺垫字数 = 从第一个编号小节 '## N.1' 起到第一个行间公式/第一个形式化块之前的字数。
- 练习 = '**练习 N.M**' 行；完整解答 = 对应 <details> 正文 ≥ 40 字（公式外）且不以「提示」开头（否则记为提示型）。
- 情境练习 = 题干含 团队/系统/上线/审核/预算/提示词/语言模型/LLM/调用 之一（只含玩具例「售后」不计）。
"""
import re, sys, os, glob, json

CJK = re.compile(r'[一-鿿]')
WORD = re.compile(r'[A-Za-z]+')
def strip_math(t):
    t = re.sub(r'\$\$.*?\$\$', ' ', t, flags=re.S)
    t = re.sub(r'\$[^$\n]+\$', ' ', t)
    return t
def wc(t):
    s = strip_math(t)
    return len(CJK.findall(s)) + len(WORD.findall(s))

FORMAL = re.compile(r'^\*\*(定义|定理|命题|引理|推论)\b', re.M)
FORMAL2 = re.compile(r'^\*\*(定义|定理|命题|引理|推论)', re.M)
PROOF = re.compile(r'^(#### 证明|\*\*证明)', re.M)
SYS = ['引擎','回执','盲测','Agent','智能体','候选程序','提示词','调用','预算','迭代','门禁','消融','冻结','Provider','流水线','线上','上线','成本']
TOY = ['售后','生鲜','定责','卖家','买家','腐烂','签收','转人工']

def analyse(path):
    raw = open(path, encoding='utf-8').read()
    lines = raw.split('\n')
    m_ex = re.search(r'^## 练习\s*$', raw, re.M)
    body = raw[:m_ex.start()] if m_ex else raw
    m_ans = re.search(r'^## 练习提示与答案', raw, re.M)
    m_ext = re.search(r'^## 延伸', raw, re.M)
    m_lit = re.search(r'^## 文献', raw, re.M)
    total = wc(raw); bodyw = wc(body)
    kinds = {}
    for m in FORMAL2.finditer(body):
        kinds[m.group(1)] = kinds.get(m.group(1), 0) + 1
    nformal = sum(kinds.values())
    nproof = len(PROOF.findall(body))
    ndisp = body.count('$$') // 2
    # first numbered section
    chap = re.match(r'(\d+)', os.path.basename(path)).group(1).lstrip('0')
    m_s1 = re.search(r'^## %s\.1\b' % chap, body, re.M)
    s1 = m_s1.start() if m_s1 else 0
    def pos_pct(off):
        return round(100.0 * wc(body[:off]) / bodyw, 1) if off is not None else None
    mf = FORMAL2.search(body)
    mdef = re.search(r'^\*\*定义', body, re.M)
    first_formal = mf.start() if mf else None
    first_def = mdef.start() if mdef else None
    # first display formula after s1
    idx = body.find('$$', s1)
    first_disp = idx if idx >= 0 else None
    # first inline math after s1
    mi = re.search(r'(?<!\$)\$(?!\$)[^$\n]+\$', body[s1:])
    first_inline = s1 + mi.start() if mi else None
    lead_disp = wc(body[s1:first_disp]) if first_disp else None
    lead_formal = wc(body[s1:first_formal]) if first_formal and first_formal > s1 else 0
    lead_inline = wc(body[s1:first_inline]) if first_inline else None
    line_of = lambda off: raw[:off].count('\n') + 1 if off is not None else None
    # exercises
    exsec = raw[m_ex.start(): m_ans.start()] if (m_ex and m_ans) else ''
    exs = re.findall(r'^\*\*练习 [\d.]+\*\*\s*(★+)', exsec, re.M)
    anssec = raw[m_ans.start(): (m_ext or m_lit).start()] if m_ans else ''
    answers = re.findall(r'<summary>(.*?)</summary>(.*?)</details>', anssec, re.S)
    full = 0; ans_lens = []
    for s, a in answers:
        a = a.strip(); n = wc(a); ans_lens.append(n)
        if n >= 40 and not a.startswith('提示'):
            full += 1
    stars = {k: exs.count(k) for k in ('★','★★','★★★')}
    extexts = re.split(r'^\*\*练习 [\d.]+\*\*', exsec, flags=re.M)[1:]
    SIT = ['团队','系统','上线','审核','预算','提示词','语言模型','LLM','调用']
    nsit = sum(1 for t in extexts if any(k in t for k in SIT))
    ntoy = sum(1 for t in extexts if any(k in t for k in TOY))
    # references
    litsec = raw[m_lit.start():] if m_lit else ''
    nref = len(re.findall(r'^- ', litsec, re.M))
    # 这一章在全书中的位置
    sysw = {k: raw.count(k) for k in SYS}
    toyw = {k: raw.count(k) for k in TOY}
    # ### 例 / 算例 markers
    nexample = len(re.findall(r'(^#+ .*(例子|例|算例|场景|代入数字))', body, re.M))
    # 并列罗列信号: 文献密度（正文中年份引用数）
    ncite = len(re.findall(r'[A-Z][A-Za-z\-]+(?: 等| 和 [A-Z][A-Za-z\-]+|、[A-Z][A-Za-z\-]+)*[^\n]{0,8}?(?:19|20)\d\d', strip_math(body)))
    nsec = len(re.findall(r'^## %s\.\d+' % chap, body, re.M))
    return dict(file=os.path.basename(path), chap=int(chap), total_words=total, body_words=bodyw,
                bytes=len(raw.encode()), lines=len(lines), sections=nsec,
                formal=nformal, kinds=kinds, proofs=nproof,
                formal_per_k=round(1000*nformal/bodyw,2), proof_per_k=round(1000*nproof/bodyw,2),
                display=ndisp, display_per_k=round(1000*ndisp/bodyw,2),
                first_formal_pct=pos_pct(first_formal), first_formal_line=line_of(first_formal),
                first_def_pct=pos_pct(first_def), first_def_line=line_of(first_def),
                s1_line=line_of(s1), first_disp_line=line_of(first_disp), lead_to_display=lead_disp,
                lead_to_formal=lead_formal, first_inline_line=line_of(first_inline), lead_to_inline=lead_inline,
                exercises=len(exs), stars=stars, sit_ex=nsit, toy_ex=ntoy, answers=len(answers), full_answers=full,
                full_ratio=round(full/len(exs),2) if exs else None,
                median_answer_words=sorted(ans_lens)[len(ans_lens)//2] if ans_lens else None,
                refs=nref, inline_cites=ncite, example_headings=nexample,
                sys_hits=sum(sysw.values()), sys_detail={k:v for k,v in sysw.items() if v},
                toy_hits=sum(toyw.values()))

def main():
    d = sys.argv[1]
    files = sorted(f for f in glob.glob(os.path.join(d, '*.md')) if re.match(r'(0[89]|1\d|2[0-8])-', os.path.basename(f)))
    rows = [analyse(f) for f in files]
    json.dump(rows, open(os.path.join(os.path.dirname(__file__), 'n2_slope_profile.json'), 'w'), ensure_ascii=False, indent=1)
    hdr = ['ch','总字数','正文字','形式块','证明','形式/千字','行间式','式/千字','首形式%','首形式行','首定义%','铺垫→首式','铺垫→首形式','练习','完整解','解答比','中位解答字','情境练习','玩具例练习','文献','正文引文','工程词','玩具例词']
    print('\t'.join(hdr))
    for r in rows:
        print('\t'.join(str(x) for x in [r['chap'], r['total_words'], r['body_words'], r['formal'], r['proofs'], r['formal_per_k'], r['display'], r['display_per_k'], r['first_formal_pct'], r['first_formal_line'], r['first_def_pct'], r['lead_to_display'], r['lead_to_formal'], r['exercises'], r['full_answers'], r['full_ratio'], r['median_answer_words'], r['sit_ex'], r['toy_ex'], r['refs'], r['inline_cites'], r['sys_hits'], r['toy_hits']]))
    import statistics as st
    for k in ['total_words','formal_per_k','display_per_k','first_formal_pct','lead_to_display','lead_to_formal','full_ratio','median_answer_words','sit_ex','refs','sys_hits','toy_hits']:
        vals = [r[k] for r in rows if r[k] is not None]
        mu = st.mean(vals); sd = st.pstdev(vals)
        outl = [(r['chap'], r[k]) for r in rows if r[k] is not None and sd and abs(r[k]-mu) > 1.5*sd]
        print(f'# {k}: mean={mu:.2f} sd={sd:.2f} min={min(vals)} max={max(vals)} sum={sum(vals):.0f} outliers(>1.5sd)={outl}')
    print('# sys detail:')
    for r in rows: print(r['chap'], r['sys_detail'], r['kinds'])
main()
