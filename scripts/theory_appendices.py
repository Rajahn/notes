#!/usr/bin/env python3
"""从乙篇各章生成附录 C（文献表）与附录 D（练习一览）。

用法：python3 scripts/theory_appendices.py
输出：theory/src/appendix-c-bibliography.md、theory/src/appendix-d-exercises.md

两份附录都由正文自动汇总；修改文献或练习时改各章，再重新运行本脚本。
"""
import glob
import os
import re
import unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'theory', 'src')

CJK = '\u4e00-\u9fff\u3000-\u303f\uff08\uff09\uff0c'


def chapters():
    """按目录顺序返回 (文件名, 章标签, 标题, 正文)。"""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, '[0-9]*.md'))):
        name = os.path.basename(path)
        if name == '00-guide.md':
            continue
        text = open(path, encoding='utf-8').read()
        first = text.splitlines()[0]
        m = re.match(r'# 第 (\d+) 章　(.+)', first)
        if m:
            label, title = '第 %s 章' % m.group(1), m.group(2).strip()
        else:
            m = re.match(r'# (0\.\d+)　(.+)', first)
            label, title = '%s 节' % m.group(1), m.group(2).strip()
        out.append((name, label, title, text))
    return out


def short_label(label):
    return label.replace('第 ', '').replace(' 章', '').replace(' 节', '')


# ---------------------------------------------------------------- 附录 C

def split_entry(entry):
    """把一条文献拆成"引文"与"说明"。

    引文在某个句点处结束：句点之前已经出现过年份，句点之后的部分含有汉字，
    而且不再含有表示刊名的斜体（星号），以免把"A；B"这种两篇连写的条目从中间切开。
    """
    for m in re.finditer(r'[.．]\s+', entry):
        before, rest = entry[:m.start() + 1], entry[m.end():]
        if (re.search(r'(?:1[5-9]|20)\d\d|版本', before)
                and re.search('[%s]' % CJK, rest)
                and not re.search(r'\*[A-Za-z][^*]*\*', rest)):
            return before.strip(), rest.strip()
    return entry.strip(), ''


def first_author_and_rest(cit):
    """作者在第一个"不是单字母缩写"的句点处结束。"""
    for m in re.finditer(r'\.\s', cit):
        before = cit[:m.start()]
        token = re.split(r'[\s,]', before)[-1]
        if len(token) == 1 and token.isalpha():
            continue  # 名字缩写，例如 "J."
        return before, cit[m.end():]
    return cit, ''


def sort_key(authors):
    first = re.split(r',|，|；| and | 等| et al', authors)[0].strip()
    first = re.sub(r'\(eds?\.?\)', '', first).strip()
    words = first.split()
    surname = words[-1] if words else first
    norm = unicodedata.normalize('NFKD', surname)
    norm = ''.join(ch for ch in norm if not unicodedata.combining(ch))
    return norm.lower(), authors.lower()


def norm_key(cit):
    """去重用的键：第一个年份加题名开头。作者写法（全名、"等"、拼写变体）不参与。"""
    _, rest = first_author_and_rest(cit)
    years = re.findall(r'(?:1[5-9]|20)\d\d', cit)
    year = years[0] if years else ''
    head = re.split(r'\*[.,]|\.\s', rest.lstrip('*'))[0]
    title = re.sub(r'[^0-9a-z]', '', head.lower())[:30]
    return year, title or cit


def build_bibliography():
    entries = {}
    order = []
    for name, label, title, text in chapters():
        if '## 文献' not in text:
            continue
        lit = text.split('## 文献', 1)[1]
        for line in lit.splitlines():
            if not line.startswith('- '):
                continue
            cit, _ = split_entry(line[2:])
            key = norm_key(cit)
            if key not in entries:
                entries[key] = {'cit': cit, 'where': []}
                order.append(key)
            elif len(cit) > len(entries[key]['cit']):
                entries[key]['cit'] = cit  # 保留信息更全的写法
            lab = short_label(label)
            if lab not in entries[key]['where']:
                entries[key]['where'].append(lab)

    def sk(key):
        authors, _ = first_author_and_rest(entries[key]['cit'])
        return sort_key(authors), key[1]

    keys = sorted(order, key=sk)
    lines = [
        '# 附录 C　文献表',
        '',
        '这份文献表汇总了全书各章"文献"小节里出现过的全部条目，去掉了重复，按第一作者的姓排序。'
        '每条末尾的括号列出引用它的章节，方便从一篇文献反查它在书里被用来讲什么；'
        '各章原处还有一句说明，告诉你这篇文献适合读哪一部分、在那一章里起什么作用。',
        '',
        '括号里的"0.4"指卷零的 0.4 节，"17"指第 17 章。同一本教材的不同版本、'
        '同一工作的会议版与期刊版分列为不同条目。卷期页码只在作者有把握时给出；'
        '不确定的细节宁可省略，引用前请以原文为准。',
        '',
        '这份表由脚本 `scripts/theory_appendices.py` 从各章自动生成；修改文献时请改各章，再重新生成。',
        '',
    ]
    current = None
    for key in keys:
        authors, _ = first_author_and_rest(entries[key]['cit'])
        letter = sort_key(authors)[0][:1].upper()
        if not letter.isalpha():
            letter = '其他'
        if letter != current:
            current = letter
            lines += ['## %s' % letter, '']
        where = '、'.join(entries[key]['where'])
        lines.append('- %s（%s）' % (entries[key]['cit'], where))
    lines.append('')
    return '\n'.join(lines), len(keys)


# ---------------------------------------------------------------- 附录 D

def balanced(s):
    return s.count('$') % 2 == 0


def teaser(text, limit=70):
    """取题干的第一句；过长时在逗号处截断，并保证 $ 成对。"""
    s = re.split(r'(?<=[。？！])', text, maxsplit=1)[0].strip()
    if len(s) > limit:
        cut = s[:limit]
        pos = max(cut.rfind('，'), cut.rfind('；'), cut.rfind('：'))
        s = (cut[:pos] if pos > 10 else cut).rstrip('，；：、 ') + '……'
    while not balanced(s):
        s = s[:s.rfind('$')].rstrip() + '……'
    return s


def build_exercises():
    lines = [
        '# 附录 D　练习答案',
        '',
        '全书每章末尾都有练习，答案或提示放在同一章"练习提示与答案"一节的折叠块里，'
        '点开题号即可看到；打印版 PDF 已把全部折叠块展开。'
        '为了不让答案离开题目的上下文，本附录不重复答案正文，而是给出一份全书练习一览：'
        '每章的题数与难度分布，以及每道题的题号、难度和题干开头，方便按难度或主题挑题。',
        '',
        '## 怎样使用答案',
        '',
        '- **先做再看。** ★ 题用来检验是否读懂，答案通常是一两步计算；做不出来时，先回到题目指向的那一节重读，再看答案。',
        '- **★★ 题看思路，不只看结果。** 答案一般先给"思路"，再给推导或数字。'
        '只对结果不对思路，往往说明用对了公式、没弄清它为什么成立。',
        '- **★★★ 题没有标准答案。** 答案给的是"参考要点"：值得考虑的方向、相关的章节和已知结论。'
        '其中不少题与第 47 章的开放问题相连，适合作为研究或设计讨论的起点。',
        '- **数字例子可以自己重算。** 书中的数字分推导、精确枚举、随机模拟、教学设定和文献结果几类（导读"数字从哪里来"一节有说明），撰写时用的计算脚本放在仓库的 `theory/sims/` 目录。重算时如果结果不同，先检查四舍五入、随机种子和代价矩阵（行是真实结论）。',
        '',
    ]
    total = {1: 0, 2: 0, 3: 0}
    body = []
    count_all = 0
    for name, label, title, text in chapters():
        part = text.split('## 练习提示与答案')[0]
        items = re.findall(r'^\*\*练习 ([0-9.]+)\*\*\s*(★+)\s*(.*)$', part, re.M)
        if not items:
            continue
        stars = {1: 0, 2: 0, 3: 0}
        for _, st, _ in items:
            stars[len(st)] += 1
            total[len(st)] += 1
        count_all += len(items)
        link = name
        body += [
            '### %s　%s' % (label, title),
            '',
            '共 %d 题：★ %d、★★ %d、★★★ %d。答案见[本%s末尾](%s)。'
            % (len(items), stars[1], stars[2], stars[3],
               '节' if label.endswith('节') else '章', link),
            '',
        ]
        for num, st, rest in items:
            body.append('- **%s** %s　%s' % (num, st, teaser(rest)))
        body.append('')
    lines += [
        '## 全书练习一览',
        '',
        '全书共 %d 道练习：★ %d 道、★★ %d 道、★★★ %d 道。' % (count_all, total[1], total[2], total[3]),
        '',
    ]
    lines += body
    return '\n'.join(lines), count_all


def main():
    bib, nb = build_bibliography()
    ex, ne = build_exercises()
    with open(os.path.join(ROOT, 'appendix-c-bibliography.md'), 'w', encoding='utf-8') as f:
        f.write(bib)
    with open(os.path.join(ROOT, 'appendix-d-exercises.md'), 'w', encoding='utf-8') as f:
        f.write(ex)
    print('bibliography entries:', nb)
    print('exercises:', ne)


if __name__ == '__main__':
    main()
