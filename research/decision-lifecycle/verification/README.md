# 示例脚本与输出

正文里凡是我们自己算出来的数字，都来自这里的脚本。每个脚本旁边有一份同名的 `.out`，是当时运行得到的输出。

## 这里有什么，没有什么

**有：** 15 个可以直接运行的 Python 脚本、它们的输出，以及一个共用的小工具文件 `common.py`。脚本的输入只有三类：

1. 手写的小例子，例如一张虚构的决策表；
2. 按固定随机种子生成的合成数据；
3. 引擎仓库复盘文件里已经写出的汇总计数，例如“89 件里找到 31 件”，只用来做加减和比例。

**没有：** 任何业务样本、图片、订单、标签或真实模型的调用结果。脚本不访问网络，也不调用任何大模型。

**所以要这样看这些数字：** 它们说明道理和数量级，例如“反复挑选会虚高多少”“要查多少件”。合成数据的假设写在每个脚本的开头和输出里，换一组假设，具体数字会变。它们**不是我们系统的成绩**。

## 目录

| 脚本 | 用在哪里 | 算什么 |
|---|---|---|
| [01_base_rate.py](01_base_rate.py) · [输出](01_base_rate.out) | 第 1 章 1.8 节 | 占比变了，同一套程序的精度怎样变 |
| [02_decision_table.py](02_decision_table.py) · [输出](02_decision_table.out) | 第 2 章 2.4 节 | 用程序查决策表的遗漏和冲突 |
| [03_saturation.py](03_saturation.py) · [输出](03_saturation.out) | 第 3 章 3.2 节 | 还有多少情形没见过，Good–Turing 估计准不准 |
| [04_facts.py](04_facts.py) · [输出](04_facts.out) | 第 4 章 | 事实看错对结论的影响，重复看几遍，先补哪样材料 |
| [05_execution.py](05_execution.py) · [输出](05_execution.out) | 第 5 章 | 一步步推理的正确率，两遍一致的机会，看不清时的推理 |
| [06_few_human_many_ai.py](06_few_human_many_ai.py) · [输出](06_few_human_many_ai.out) | 第 6 章 6.6、6.7 节 | 少量人工加大量 AI 答案怎样校正；总结规则能去掉哪种错 |
| [07_label_quality.py](07_label_quality.py) · [输出](07_label_quality.out) | 第 7 章 | 一致性系数、抽查、没有标准答案时的估计、噪声拆分 |
| [08_sampling.py](08_sampling.py) · [输出](08_sampling.out) | 第 8 章 | 多抽以后怎样还原，名额怎样分，有效件数，四格抽样 |
| [09a_mixing.py](09a_mixing.py) · [输出](09a_mixing.out) | 第 9 章 9.2–9.6、9.10 节 | 旧数据顶多少件新数据，逐情形决定来源，正负比例与门槛 |
| [09b_mix_algorithms.py](09b_mix_algorithms.py) · [输出](09b_mix_algorithms.out) | 第 9 章 9.7 节 | 温度、限重复次数、RegMix、DoReMi 等在同一个小问题上的比较 |
| [10_refine_rules.py](10_refine_rules.py) · [输出](10_refine_rules.out) | 第 10 章 10.3、10.7 节 | 统计每条规则该放宽还是收紧；改好几件、改坏几件算不算进步 |
| [11_acceptance.py](11_acceptance.py) · [输出](11_acceptance.out) | 第 11 章 | 反复挑选的虚高，验收件数，边查边看，精度召回同时过关 |
| [12_diagnosis.py](12_diagnosis.py) · [输出](12_diagnosis.out) | 第 12 章 | 差距分解，分组检验，多个障碍怎样分摊 |
| [13_monitoring.py](13_monitoring.py) · [输出](13_monitoring.out) | 第 13 章 | 控制图，累计和，只按申诉改规则的后果 |
| [16_llm_training.py](16_llm_training.py) · [输出](16_llm_training.out) | 第 16 章 16.4、16.7–16.9 节 | 照着 AI 答案改得太久会怎样，每处改动请人看几件，几个 AI 的分歧能找出多少没写清的条文，扣分和把握怎样换算 |

正文里写着“前几轮做过模拟”的数字，脚本在[归档的五轮研究](../archive/clause-evidence-research/simulations/README.md)里，不在这个目录。

## 怎么重跑

需要 Python 3.9 或更高版本，以及 numpy。其中 01、02、04、05 四个脚本只用标准库。

```bash
cd research/decision-lifecycle/verification
```

```bash
python3 -B 01_base_rate.py
```

换成别的文件名，就是别的脚本。多数脚本几秒内跑完；`09b_mix_algorithms.py`、`11_acceptance.py` 和 `13_monitoring.py` 各需要十几秒。随机种子都已固定，在同一版本的 numpy 上重跑，输出应当逐字相同；不同版本的 numpy 可能在末位有差别。
