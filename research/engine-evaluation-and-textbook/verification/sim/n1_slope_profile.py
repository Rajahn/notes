#!/usr/bin/env python3
"""N1 坡度剖面统计：对乙篇卷零 0.1–0.8 与卷一 1–7 章（及元文件）逐文件统计。

用法: python3 -I n1_slope_profile.py notes/theory/src [--extra FILE ...]
输出: Markdown 表格 (stdout) + JSON (同目录 n1_slope_profile.json)
"""
import json
import os
import re
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "notes/theory/src"
FILES = [
    "00-1-probability.md", "00-2-concentration.md", "00-3-inference.md",
    "00-4-information.md", "00-5-optimization.md", "00-6-complexity.md",
    "00-7-logic.md", "00-8-discrete.md",
    "01-learning-problem.md", "02-pac-learning.md", "03-complexity-control.md",
    "04-model-selection.md", "05-adaptive-analysis.md",
    "06-distribution-shift.md", "07-uncertainty-abstention.md",
]
if "--extra" in sys.argv:
    FILES += sys.argv[sys.argv.index("--extra") + 1:]

CJK = re.compile(r"[一-鿿]")
WORD = re.compile(r"[A-Za-z]+")
BLOCK = re.compile(r"^\*\*(定义|定理|命题|引理|推论)\s*[0-9A-Z.]+")
PROOF = re.compile(r"^(#{3,5}\s*证明|\*\*证明|\*\*引理的证明|\*\*定理的证明)")
EXER = re.compile(r"^\*\*练习\s*[0-9.]+\*\*")
SUMMARY_TAG = re.compile(r"<summary>\s*练习")

# 工程情境词（三层）：
#   L1 本引擎/迭代系统专有：在乙篇里出现即说明挂接到了真实系统
#   L2 通用 LLM-系统工程词
#   L3 贯穿全书的玩具例（生鲜售后定责）
L1 = ["引擎", "回执", "盲测", "Agent", "候选程序", "DSL", "Provider", "算子",
      "门禁", "冻结", "胶囊", "消融", "遮蔽"]
L2 = ["语言模型", "提示词", "调用", "选择集", "迭代", "预算", "审计", "上线",
      "系统", "LLM", "团队"]
L3 = ["售后", "腐烂", "卖家责任", "买家责任", "碰撞"]


def text_len(s):
    """字数 = CJK 字符数 + 英文词数（公式内容剔除后计）。"""
    return len(CJK.findall(s)) + len(WORD.findall(s))


def strip_math(s):
    s = re.sub(r"\$\$.*?\$\$", " ", s, flags=re.S)
    s = re.sub(r"\$[^$\n]+\$", " ", s)
    return s


def analyse(path):
    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")
    prose = strip_math(raw)
    total_words = text_len(prose)
    nbytes = len(raw.encode("utf-8"))

    blocks = {"定义": 0, "定理": 0, "命题": 0, "引理": 0, "推论": 0}
    first_formal_line = None
    proofs = 0
    exercises = 0
    exercise_lines = []
    answers = 0
    disp = 0
    first_disp_line = None
    first_inline_line = None
    in_disp = False
    for i, ln in enumerate(lines, 1):
        m = BLOCK.match(ln)
        if m:
            blocks[m.group(1)] += 1
            if first_formal_line is None:
                first_formal_line = i
        if PROOF.match(ln):
            proofs += 1
        if EXER.match(ln):
            exercises += 1
            exercise_lines.append((i, ln))
        if SUMMARY_TAG.search(ln):
            answers += 1
        if ln.strip() == "$$" or ln.strip().startswith("$$"):
            if not in_disp:
                disp += 1
                if first_disp_line is None:
                    first_disp_line = i
            # single-line $$...$$ toggles twice
            cnt = ln.count("$$")
            if cnt % 2 == 1:
                in_disp = not in_disp
        if first_inline_line is None and re.search(r"(?<!\$)\$[^$\n]+\$(?!\$)", ln):
            # skip the 导引 tables? we record raw first occurrence
            first_inline_line = i

    # 第一个正文节（第一个 '## ' 且不是 '本节导引/本章导引'）
    body_start = None
    for i, ln in enumerate(lines, 1):
        if ln.startswith("## ") and "导引" not in ln:
            body_start = i
            break

    def words_between(a, b):
        if a is None or b is None or b <= a:
            return 0
        return text_len(strip_math("\n".join(lines[a - 1:b - 1])))

    cum_before_formal = words_between(1, first_formal_line)
    formal_pct = 100.0 * cum_before_formal / total_words if total_words else 0
    motiv_to_disp = words_between(body_start, first_disp_line)
    motiv_to_formal = words_between(body_start, first_formal_line)

    # 正文中的第一处行内公式（正文起点之后）
    first_inline_body = None
    for i in range(body_start or 1, len(lines) + 1):
        if re.search(r"(?<!\$)\$[^$\n]+\$(?!\$)", lines[i - 1]):
            first_inline_body = i
            break
    motiv_to_inline = words_between(body_start, first_inline_body)

    def freq(words):
        return {w: prose.count(w) for w in words if prose.count(w)}

    l1 = freq(L1)
    l2 = freq(L2)
    l3 = freq(L3)

    # 练习分类（关键词启发 + 人工抽查）
    cls = {"A_系统决策": 0, "B_玩具例计算": 0, "C_纯数学": 0}
    sys_kw = ["团队", "系统", "提示词", "语言模型", "选择集", "调用", "预算",
              "上线", "迭代", "设计一个", "审计", "报告"]
    toy_kw = ["售后", "腐烂", "案例", "规则", "卖家", "碰撞", "8 个", "节的例子", "节的"]
    ex_detail = []
    for (i, ln) in exercise_lines:
        if any(k in ln for k in sys_kw):
            c = "A_系统决策"
        elif any(k in ln for k in toy_kw):
            c = "B_玩具例计算"
        else:
            c = "C_纯数学"
        cls[c] += 1
        ex_detail.append({"line": i, "class": c, "text": ln[:80]})

    nblocks = sum(blocks.values())
    return {
        "file": os.path.basename(path),
        "bytes": nbytes,
        "lines": len(lines),
        "words": total_words,
        "blocks": blocks,
        "n_blocks": nblocks,
        "proofs": proofs,
        "blocks_per_kword": round(1000 * nblocks / total_words, 2) if total_words else 0,
        "display_formulas": disp,
        "disp_per_kword": round(1000 * disp / total_words, 2) if total_words else 0,
        "first_formal_line": first_formal_line,
        "first_formal_pct": round(formal_pct, 1),
        "body_start_line": body_start,
        "first_display_line": first_disp_line,
        "motivation_words_to_first_display": motiv_to_disp,
        "motivation_words_to_first_formal": motiv_to_formal,
        "first_inline_body_line": first_inline_body,
        "motivation_words_to_first_inline": motiv_to_inline,
        "exercises": exercises,
        "answers": answers,
        "answer_ratio": round(answers / exercises, 2) if exercises else None,
        "exercise_classes": cls,
        "exercise_detail": ex_detail,
        "L1_engine_terms": l1, "L1_total": sum(l1.values()),
        "L2_llm_system_terms": l2, "L2_total": sum(l2.values()),
        "L3_toy_terms": l3, "L3_total": sum(l3.values()),
        "L1_per_kword": round(1000 * sum(l1.values()) / total_words, 2),
        "L2_per_kword": round(1000 * sum(l2.values()) / total_words, 2),
    }


def main():
    rows = [analyse(os.path.join(SRC, f)) for f in FILES]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n1_slope_profile.json")
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hdr = ("| 文件 | 字数 | 定/理/命/引/推 | 块/千字 | 证明 | $$ | $$/千字 | 首形式化@行(%) | 正文→首$$字数 | 正文→首形式化字数 | 正文→首行内$字数 | 练习 | 答案比 | A/B/C | L1引擎词 | L2系统词 | L3玩具词 |")
    print(hdr)
    print("|" + "---|" * hdr.count("|")[:-1] if False else "|" + "|".join(["---"] * 17) + "|")
    tot = {"words": 0, "n_blocks": 0, "disp": 0, "ex": 0, "ans": 0, "L1": 0, "L2": 0, "L3": 0,
           "A": 0, "B": 0, "C": 0, "proofs": 0}
    for r in rows:
        b = r["blocks"]
        c = r["exercise_classes"]
        print(f"| {r['file']} | {r['words']} | {b['定义']}/{b['定理']}/{b['命题']}/{b['引理']}/{b['推论']} | "
              f"{r['blocks_per_kword']} | {r['proofs']} | {r['display_formulas']} | {r['disp_per_kword']} | "
              f"{r['first_formal_line']}({r['first_formal_pct']}%) | {r['motivation_words_to_first_display']} | "
              f"{r['motivation_words_to_first_formal']} | {r['motivation_words_to_first_inline']} | "
              f"{r['exercises']} | {r['answer_ratio']} | {c['A_系统决策']}/{c['B_玩具例计算']}/{c['C_纯数学']} | "
              f"{r['L1_total']} | {r['L2_total']} | {r['L3_total']} |")
        tot["words"] += r["words"]; tot["n_blocks"] += r["n_blocks"]; tot["disp"] += r["display_formulas"]
        tot["ex"] += r["exercises"]; tot["ans"] += r["answers"]; tot["L1"] += r["L1_total"]
        tot["L2"] += r["L2_total"]; tot["L3"] += r["L3_total"]; tot["proofs"] += r["proofs"]
        tot["A"] += c["A_系统决策"]; tot["B"] += c["B_玩具例计算"]; tot["C"] += c["C_纯数学"]
    print()
    print("TOTAL", json.dumps(tot, ensure_ascii=False))
    vol0 = [r for r in rows if r["file"].startswith("00-")]
    print("VOL0 words", sum(r["words"] for r in vol0), "bytes", sum(r["bytes"] for r in vol0))
    vol1 = [r for r in rows if r["file"][:2] in {"01", "02", "03", "04", "05", "06", "07"}]
    print("VOL1 words", sum(r["words"] for r in vol1), "bytes", sum(r["bytes"] for r in vol1))
    print()
    for r in rows:
        print(r["file"], "L1:", r["L1_engine_terms"], "L2:", r["L2_llm_system_terms"])


if __name__ == "__main__":
    main()
