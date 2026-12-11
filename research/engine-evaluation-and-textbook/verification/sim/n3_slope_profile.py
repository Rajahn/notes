#!/usr/bin/env python3
"""N3 坡度剖面统计：卷六–卷十（第 29–48 章）+ 甲篇前两章 + 六期分享。

用法：python3 -I n3_slope_profile.py [notes_root] > out.tsv
口径（全部写死在代码里，便于复核）：
- 字数 = CJK 汉字数 + 拉丁单词数（不含 $...$ / $$...$$ 内的数学、不含代码块）。
- 形式块 = 行首 **定义/定理/命题/引理/推论 编号...**；证明 = 以 # 开头且含「证明」的标题行。
- 行间公式 = $$ 出现次数 // 2（同行或分行均计一次）。
- 第一个形式化定义位置 = 第一个 **定义 行之前的字数 / 全文字数（正文=不含练习、答案、延伸、文献）。
- 动机铺垫 = 从第一个正文节标题（## N.1 或第一个非「本章导引」的 ## 节）到第一个公式（行内 $ 或 $$）之间的字数；
  另给「从文件开头到第一个 $$」的字数。
- 练习数 = 行首 **练习 N.M**；带解答 = <summary> 里出现该练习号；
  「完整解答」= 该折叠块正文 >= 120 字且不以「提示」开头。
- 工程情境词：分两类计数（见 LEX_RUN / LEX_ENG），每千字密度。
- 引用文献数 = 「## 文献」节内以 "- " 开头的条目数。
"""
import re, sys, os, glob, json

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'notes'

CJK = re.compile(r'[一-鿿]')
LAT = re.compile(r'[A-Za-z]+')
FORMAL = re.compile(r'^\*\*(定义|定理|命题|引理|推论)\s*[0-9A-Za-z.]*')
PROOF = re.compile(r'^#+\s*.*证明')
EX = re.compile(r'^\*\*练习\s*([0-9.]+)\*\*')
LEX_RUN = ['生鲜', '定责', '卖家', '买家', '腐烂', '签收', '转人工', '申诉', '包装']
LEX_ENG = ['读取器', '回执', '提示词', '调用', '预算', '上线', '部署', '缓存', '日志', '版本',
           '门禁', '读数', '留出集', '开发集', '评估集', '封存', '流水线', '模块', 'DSL', '算子',
           '引擎', 'Agent', '智能体', '代价矩阵', '精确率', '召回']


def strip_math_code(text):
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'\$\$.*?\$\$', ' ', text, flags=re.S)
    text = re.sub(r'\$[^$\n]+\$', ' ', text)
    return text


def wc(text):
    t = strip_math_code(text)
    return len(CJK.findall(t)) + len(LAT.findall(t))


def split_sections(lines):
    """返回 (正文行列表, 练习行, 答案行, 文献行) 的下标边界。"""
    idx = {}
    for i, l in enumerate(lines):
        if re.match(r'^## 练习\s*$', l) and 'ex' not in idx:
            idx['ex'] = i
        if re.match(r'^## 练习提示与答案', l) or re.match(r'^## 练习答案', l):
            idx['ans'] = i
        if re.match(r'^## 延伸', l):
            idx['ext'] = i
        if re.match(r'^## (文献|参考文献|参考资料)', l):
            idx['bib'] = i
    return idx


def analyze(path):
    raw = open(path, encoding='utf-8').read()
    lines = raw.split('\n')
    idx = split_sections(lines)
    body_end = min([idx[k] for k in ('ex', 'ans', 'ext', 'bib') if k in idx] or [len(lines)])
    body = '\n'.join(lines[:body_end])
    total_words = wc(raw)
    body_words = wc(body)
    # 形式块
    kinds = {k: 0 for k in ('定义', '定理', '命题', '引理', '推论')}
    first_def_line = None
    first_formal_line = None
    for i, l in enumerate(lines[:body_end]):
        m = FORMAL.match(l)
        if m:
            kinds[m.group(1)] += 1
            if first_formal_line is None:
                first_formal_line = i
            if m.group(1) == '定义' and first_def_line is None:
                first_def_line = i
    proofs = sum(1 for l in lines[:body_end] if PROOF.match(l))
    formal = sum(kinds.values())
    display = body.count('$$') // 2

    def words_before(line_no):
        if line_no is None:
            return None
        return wc('\n'.join(lines[:line_no]))

    fd = words_before(first_def_line)
    ff = words_before(first_formal_line)
    # 第一个正文节
    start = None
    for i, l in enumerate(lines):
        if l.startswith('## ') and '导引' not in l and '目录' not in l:
            start = i
            break
    if start is None:
        start = 0
    first_math = None
    for i in range(start, body_end):
        if '$' in lines[i]:
            first_math = i
            break
    first_disp = None
    for i in range(0, body_end):
        if '$$' in lines[i]:
            first_disp = i
            break
    motiv = wc('\n'.join(lines[start:first_math])) if first_math is not None else None
    to_disp = wc('\n'.join(lines[:first_disp])) if first_disp is not None else None
    # 练习
    ex_ids = [EX.match(l).group(1) for l in lines if EX.match(l)]
    answers = {}
    i = 0
    while i < len(lines):
        m = re.match(r'^<summary>\s*练习\s*([0-9.]+)', lines[i])
        if m:
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].startswith('</details>'):
                buf.append(lines[j]); j += 1
            answers[m.group(1)] = '\n'.join(buf).strip()
            i = j
        i += 1
    with_ans = sum(1 for e in ex_ids if e in answers)
    full_ans = sum(1 for e in ex_ids if e in answers and wc(answers[e]) >= 120
                   and not answers[e].startswith('提示'))
    # 情境词
    t = strip_math_code(body)
    run = sum(t.count(w) for w in LEX_RUN)
    eng = sum(t.count(w) for w in LEX_ENG)
    # 文献
    nbib = 0
    if 'bib' in idx:
        for l in lines[idx['bib'] + 1:]:
            if l.startswith('## '):
                break
            if l.startswith('- '):
                nbib += 1
    else:
        # 分享稿：统计 markdown 链接作为参考
        nbib = len(re.findall(r'\]\((https?://[^)]+)\)', raw))
    return dict(
        file=os.path.relpath(path, ROOT), bytes=len(raw.encode('utf-8')), lines=len(lines),
        words=total_words, body_words=body_words,
        defs=kinds['定义'], thms=kinds['定理'], props=kinds['命题'], lems=kinds['引理'], cors=kinds['推论'],
        formal=formal, proofs=proofs,
        formal_per_k=round(1000 * formal / body_words, 2) if body_words else 0,
        fp_per_k=round(1000 * (formal + proofs) / body_words, 2) if body_words else 0,
        display=display, display_per_k=round(1000 * display / body_words, 2) if body_words else 0,
        first_def_pct=round(100 * fd / body_words, 1) if fd is not None else None,
        first_def_line=(first_def_line + 1) if first_def_line is not None else None,
        first_formal_pct=round(100 * ff / body_words, 1) if ff is not None else None,
        motiv_words=motiv, first_math_line=(first_math + 1) if first_math is not None else None,
        words_to_first_display=to_disp,
        exercises=len(ex_ids), with_answer=with_ans, full_answer=full_ans,
        full_ratio=round(full_ans / len(ex_ids), 2) if ex_ids else None,
        run_terms=run, eng_terms=eng,
        run_per_k=round(1000 * run / body_words, 2) if body_words else 0,
        eng_per_k=round(1000 * eng / body_words, 2) if body_words else 0,
        refs=nbib,
    )


def main():
    files = []
    for n in range(29, 49):
        files += glob.glob(os.path.join(ROOT, f'theory/src/{n:02d}-*.md'))
    files += [os.path.join(ROOT, 'design/src/00-about.md'), os.path.join(ROOT, 'design/src/01-problem-and-goals.md')]
    files += sorted(glob.glob(os.path.join(ROOT, 'series/from-model-to-system/*.md')))
    base = []
    for n in range(1, 29):
        base += glob.glob(os.path.join(ROOT, f'theory/src/{n:02d}-*.md'))
    rows = [analyze(f) for f in files]
    brows = [analyze(f) for f in sorted(base)]
    cols = list(rows[0].keys())
    print('\t'.join(cols))
    for r in rows:
        print('\t'.join(str(r[c]) for c in cols))
    # 汇总与对照
    import statistics as st
    th = [r for r in rows if r['file'].startswith('theory')]
    print('\n# 卷六–卷十 20 章中位数 / 第 1–28 章中位数')
    for c in ('words', 'formal', 'proofs', 'formal_per_k', 'fp_per_k', 'display', 'display_per_k', 'first_def_pct',
              'motiv_words', 'exercises', 'full_ratio', 'run_per_k', 'eng_per_k', 'refs'):
        a = [r[c] for r in th if r[c] is not None]
        b = [r[c] for r in brows if r[c] is not None]
        print(f'{c}\t{st.median(a)}\t{st.median(b)}\tmin={min(a)}\tmax={max(a)}')
    print('\n# 合计（卷六–卷十）')
    for c in ('words', 'formal', 'proofs', 'display', 'exercises', 'full_answer', 'refs'):
        print(c, sum(r[c] for r in th))
    json.dump({'rows': rows, 'base': brows}, open(os.path.join(os.path.dirname(__file__), 'n3_slope_profile.json'), 'w'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
