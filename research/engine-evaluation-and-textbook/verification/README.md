# 验算材料：脚本与输出记录

> 本目录收的是 Part A 五份报告与 Part B 十二章教材里**每一个带【算】【跑】标记的数字**背后的脚本，以及当时运行留下的输出。报告和教材正文里写成 `sim/…` 的路径，都相对本目录解析，例如 `sim/main/parta_checks.out` 就是本目录下的 [sim/main/parta_checks.out](sim/main/parta_checks.out)。

## 这里有什么，没有什么

**有：** 111 个 Python 脚本、111 份输出记录（`.out`），10 个 Java 小工具（审计语义层时用到 8 个，第 12 章用到 2 个）和它们的输出，以及一份只用于对照实验的一行引擎补丁。脚本里有五个没有自己的输出记录：三个是被同目录脚本导入的公共模块（`sim/a3/a3_common.py`、`sim/a2/model.py`、`sim/a1/py/capsule.py`），两个生成 Java 实测用的请求文件（`sim/lit1/q2/mk.py`、`sim/lit1/q2b/mk.py`，写到各自所在的目录）。

**没有：** 任何业务样本、图片、标签、冻结回执、基线或真实模型的调用结果。脚本的输入只有三类：

1. 合成数据（脚本内按固定随机种子生成，或者直接手写的小例子）；
2. 引擎仓库文档里已有的汇总计数（例如[实验复盘](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/03-iteration-experiments-postmortem.md)中的五票直方图与各版本的 TP / FP / FN）；
3. 引擎仓库的源码（部分脚本只读导入 `cli/iteration/` 下的纯函数，用来保证“算的就是代码里那条规则”）。

没有任何脚本访问网络或调用 Provider。

## 目录

| 位置 | 出处 | 对应的正文 |
|---|---|---|
| `sim/main/` | 独立复核：报告里跨章共用的关键数字，以及教材算例的底稿 | 报告 01–04 中标注 `sim/main/…` 的数字；教材各章算例的底稿（`toys*.py`：`toys_ch10_ex.py`、`toys_ch12_ex.py` 是第 10、12 章练习的补充核对，`toys_fix.py` 是 `toys.py` 的三处补充） |
| `sim/a1/` | 语义与表征层审计：四态运算表、代数律、派发、测量身份、`factor_capsule@1`、描述复杂度 | [报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 第 1 部分 |
| `sim/a2/` | 选版与裁判层审计：门禁的运行特征、赢家偏差、落差旁路、风险窗口、标签分诊 | 报告 02 第 2 部分 |
| `sim/a3/` | 搜索与预算层审计：留一与 Shapley、并集精确率、提纯门槛、路由、收敛判据 | 报告 02 第 3 部分 |
| `sim/lit1/` 与 `sim/lit2_*` … `sim/lit6_*` | 六个学科的文献复算：把文献定理代入本系统的量级 | [报告 01](../part-a-research-and-evaluation/01-academic-genealogy-and-frontier-2026.md) 第 1–6 节 |
| `sim/ch01/` … `sim/ch12/` | 教材各章的手算例题、命题核对与习题答案 | [教材](../part-b-textbook/00-curriculum-blueprint-and-notes-upgrade-plan.md)第 1–12 章 |
| `sim/n1_*`、`sim/n2_*`、`sim/n3_*` | 对现有 48 章笔记的教学诊断（坡度、公式密度、交叉引用） | 教材总纲的笔记升级方案 |

## 教材各章的核对脚本

每章正文第一次用到脚本时都给出了链接，下文的“脚本第几段”“S9 节”之类都指本章脚本输出里的分段标题。下表把各章用到的脚本收在一起，路径相对 `sim/`。

| 章 | 本章脚本 | 还用到 |
|---|---|---|
| 第 1 章 | `ch01/ch01.py` | `a1/py/laws.py`（代数律穷举）；`main/toys_extra.py`；`a1/demo.out`、`a1/switch.out`（Java 实测） |
| 第 2 章 | `ch02/ch02_numbers.py` | `main/toys.py` 的 CH2 段；`main/toys_extra.py` |
| 第 3 章 | `ch03/ch03.py` | `a1/demo.out`、`a1/tamper.out`（Java 实测） |
| 第 4 章 | `ch04/ch04.py` | — |
| 第 5 章 | `ch05/ch05_world.py`、`ch05/ch05_capsule.py`、`ch05/ch05_misc.py` | `lit3_q2_blackwell_quantization.py`（输出 `lit3_q2.out`）；`lit3_q5_capsule_penalty.py`（输出 `lit3_q5.out`）；`main/parta04_graded_outlet.py`；`a1/py/sim_k.py` |
| 第 6 章 | `ch06/ch06.py` | `lit3_q3_correlated_votes.py`（输出 `lit3_q3.out`）；`a2/s7b_control_test.py` |
| 第 7 章 | `ch07/ch07.py` | — |
| 第 8 章 | `ch08/ch08.py`、`ch08/ch08_extra.py` | `main/s1_judge_gate.py`、`main/parta_checks.py`、`main/toys.py`、`main/toys_extra.py`；`a2/` 下的 `contracts_redundant.py`、`s3_sequential.py`、`s4_rules.py`、`s4b_np_limit.py`、`s5_gap.py`、`verify_gap_probe.py`；`lit4_q2_transcript_bounds.py`、`lit4_q3_mcnemar_power.py` |
| 第 9 章 | `ch09/ch09.py` | `lit5_q1_geometry.py`；`main/toys_extra.py` |
| 第 10 章 | `ch10/ch10_numbers.py` | `a3/e2_union_precision.py`（输出 `a3/e2.out`）；`main/toys_ch10_ex.py` |
| 第 11 章 | `ch11/ch11.py`、`ch11/ch11_exact.py`、`ch11/ch11_sprt_premises.py` | `lit5_q5_budget.py` |
| 第 12 章 | `ch12/ch12_numbers.py` | `main/parta01_s6_checks.py`；`a3/e6_deadlocks.py`、`a3/e7_instance_front.py`（输出 `a3/e6.out`、`a3/e7.out`）；`main/toys_ch12_ex.py`；`ch12/src/` 的两个 Java 工具（输出 `ch12/theorem1_check.out`、`ch12/replay_provenance.out`、`ch12/replay_provenance_no_shortcut.out`） |

## 怎么重跑

Python 3.10 及以上（导入 `cli/iteration/` 的脚本与该目录一样需要 3.10）。脚本按自己的位置找输入，在哪个目录执行都可以（例外是下文的 `verify_capsule.py` 与 `n3_answer_len.py`）。导入引擎代码的脚本从环境变量 `ENGINE_REPO` 找引擎仓库的检出，检出应在提交 `b831a5f`。例如在笔记仓库根目录：

```bash
export ENGINE_REPO=/path/to/engine-cli-minimal
python3 -B research/engine-evaluation-and-textbook/verification/sim/main/parta_checks.py
```

- **依赖。** 64 个脚本只用标准库；47 个用到 `numpy` 或 `scipy`（蒙特卡洛、EM 拟合、分布函数与数值优化）。
- **引擎代码。** 17 个脚本直接导入引擎仓库 `cli/iteration/` 下的模块，`sim/a3/` 的脚本经由 `a3_common.py` 间接导入。它们从 `ENGINE_REPO` 找引擎仓库，不依赖当前工作目录，没有设置时报错退出；加 `-B` 是为了不在引擎源码目录里留下 `__pycache__`。
- **随机性。** 带随机抽样的脚本都固定了种子，重跑逐字复现 `.out`。`a2/contracts_threshold.py`、`a2/s3b_gap_budget.py`、`a3/e2b_margin.py` 导入同目录的另一个脚本复用它的函数，导入时屏蔽了被导入脚本自己的打印（那部分记在被导入脚本的输出里），所以它们的记录里只有本脚本的结果。
- **Java 小工具。** `sim/a1/src/` 下的 8 个类直接驱动执行侧的解释器，用来实测运算表、派发与回执校验。运行它们需要先按 [engine/README.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/README.md) 构建 engine，再把构建产物放进类路径；构建产物不在本目录。它们的输出已记录在 `sim/a1/*.out`，`sim/lit1/q2/` 与 `sim/lit1/q2b/` 是同类实测的请求与应答。`Tables.java` 实测的运算表记在 `sim/a1/t.tsv`，`KDemo.java` 与 `KPerm.java` 导出的可达描述记在 `sim/a1/kdesc/` 与 `sim/a1/kperm/`；`sim/a1/py/laws.py` 与 `sim/a1/kmeasure.py` 以它们为输入，不装 Java 也能重跑。`sim/a1/py/verify_capsule.py` 把胶囊的 Python 移植与 `CapsuleCheck.java` 的两万组实测（固定种子）逐一比对，结果记在 `sim/a1/verify_capsule.out`；那份两万行的实测输出（约 1.7 MB）没有收进本目录，重跑要先运行 Java 工具，把它的标准输出存成文件，再把文件路径作为参数传给脚本（不给参数时读当前目录下的 `capsule_java.tsv`）。`sim/ch12/src/` 下的 2 个类同样直接驱动解释器：`Theorem1Check.java` 核对第 12 章定理 1 的反例，输出 `sim/ch12/theorem1_check.out`；`ReplayProvenanceCheck.java` 核对冻结重放的第二处破口（报告 02 的 1.2 节），输出 `sim/ch12/replay_provenance.out`。同一波里的派发到达 Provider 的次序不固定，两份输出里的 `calls` 按名排序。`sim/ch12/src/no_input_only_shortcut.patch` 只用于对照：在引擎源码的副本上应用这个一行补丁、重新构建，再跑 `ReplayProvenanceCheck`，得到 `sim/ch12/replay_provenance_no_shortcut.out`；它不改引擎仓库。执行中使用的都是保留的示例主机名与虚构的模型标识。
- **笔记诊断。** `sim/n*_*.py` 诊断的是本仓库（笔记仓库）在提交 `b196615` 时的 `theory/` 与 `series/`；之后的修订会让重跑结果与记录不同，要复现记录，先检出这个提交。读笔记的脚本以笔记的检出路径为参数（例如 `notes/theory/src`），`n3_answer_len.py` 例外：它读当前目录下的 `notes/theory/src`，要在笔记检出的上一级目录执行。`n1_verify_numbers.py`、`n2_hooks.py`、`n3_verify.py` 是纯计算，不读笔记；`n3_run_eng_corr.py` 读同目录的 `n3_slope_profile.json`。三个 `n*_slope_profile.py` 除了打印表格，还把剖面写回同目录的 JSON，重跑会覆盖那份记录。

## 证据等级与本目录的关系

报告正文用五种标记区分证据：【码】读源码所得，【跑】实际执行所得，【算】推导或数值计算所得，【推】推理所得而未实测，【未核实】。带【跑】【算】的条目在这里都有脚本；【码】给出的是 `文件:行号`；【推】与【未核实】在本目录没有对应物，正文里也不把它们当作事实使用。

## 关于存放位置的说明

引擎仓库约定源码目录不收临时脚本与实验素材，所以本目录和报告、教材一起放在笔记仓库里，不进引擎仓库。它的内容不含实验数据，作用是让报告里的数字可以被复核。
