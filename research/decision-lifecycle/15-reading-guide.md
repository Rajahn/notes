# 第 15 章　分级文献导读

**这一章要做什么。** 这套文档引用了两百多个来源，不需要全读。这一章告诉你先读哪几篇、带着什么问题读，给出一份八周的学习安排，并说明怎样判断一篇论文的结论能不能用到自己的问题上。

**读完这一章你会知道**

- 只有时间读十篇的话，读哪十篇；
- 每个环节的必读、进阶和检索关键词；
- 怎样把学习和项目推进结合起来；
- 用一个结论以前要问的六个问题；
- 哪些问题学术界自己也没有定论。

全部来源的清单，以及**每一篇这次读到了什么程度**，见[引用来源总表](references.md)。名称的中英对照见[术语对照表](00-terms.md)。

---

## 15.1　只读十篇的话

按这个次序读，前后相接：

| 次序 | 读什么 | 为什么先读它 | 重点读哪里 | 带着什么问题读 |
|---:|---|---|---|---|
| 1 | [Measurement and Fairness](https://arxiv.org/abs/1912.05511) | 讲清“责任”“应当支持”这类概念怎样变成可以衡量的东西 | 第 2、3 节：先看例子，再看怎样检查 | 我们的规则量的是不是我们真正关心的？ |
| 2 | [用大模型做内容审核的公开流程](https://openai.com/index/using-gpt-4-for-content-moderation/)（博客，很短） | 和我们设想的流程最接近的公开说明 | 全文 | 人和 AI 不一致时，他们先改什么？ |
| 3 | [临床预测规则方法综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC6704664/) | 把专家判断变成可靠规则，医学做得最严谨 | 六个阶段里的第 2、3 阶段：推导、外部验证 | 我们停在哪个阶段？ |
| 4 | [Two Contrasting Data Annotation Paradigms](https://arxiv.org/abs/2112.07475) | 标注之前先决定要“各人的看法”还是“统一的标准” | 全文只有几页，先看第 4 节的实验 | 我们的答案是哪一种？写下来了吗？ |
| 5 | [Analyzing Dataset Annotation Quality Management in the Wild](https://arxiv.org/abs/2307.08153) | 把保证标注质量的做法整理成一张完整的清单 | 第 3 节的方法清单、5.8 节的错误率、第 6 节的建议 | 清单里哪几项我们没有做？ |
| 6 | [Prediction-Powered Inference](https://arxiv.org/abs/2301.09633) | 用少量人工答案加大量 AI 答案，得到有保证的结论 | 1.1 节的思路、1.3 节的均值例子；证明可以跳过 | 我们的 AI 答案能省下多少人工？ |
| 7 | [Data-centric AI: A Survey](https://arxiv.org/abs/2303.10158) | 收集、标注、清洗、配比、维护的全图 | 2.3 节的总图、第 3 节、第 5 节 | 我们缺哪一块？ |
| 8 | [SEEK](https://people.dbmi.columbia.edu/~ehs7001/Clancey-Shortliffe-1984/Ch18.pdf) | 1984 年的论文，自动提出改规则的建议，思路今天仍然适用 | 18.4.4 到 18.4.7 节：分析、建议、试改、看影响 | 哪些步骤可以交给大模型，哪些不行？ |
| 9 | [The Winner's Curse in LLM Self-Improvement Loops](https://arxiv.org/abs/2610.09239) | 直接测量自动迭代会虚高多少 | 3.1 节、第 4 节的接受规则、第 6 节的局限 | 我们的检验数据用过几次？ |
| 10 | [Trace2Policy](https://arxiv.org/abs/2606.10457) | 最接近的完整案例：从专家记录归纳规则，写成程序，上线 | 3.3 节的迭代办法、第 4 节的上线结果、错误分析和局限 | 他们剩下的错误是什么，和我们一样吗？ |

第 4、5 篇教怎样得到答案，第 6、7 篇教怎样用数据，第 8 到 10 篇教怎样改和怎样查。

---

## 15.2　每个环节读什么

“必读”是理解这一章所需要的；“进阶”是动手做的时候再查的。

| 章 | 必读 | 进阶 | 检索关键词 |
|---|---|---|---|
| 1 问题是什么 | [Measurement and Fairness](https://arxiv.org/abs/1912.05511)；[可扩展监督](https://arxiv.org/abs/2211.03540) | [选择性分类](https://arxiv.org/abs/1705.08500)；[由弱到强的泛化](https://arxiv.org/abs/2312.09390) | selective prediction; construct validity; scalable oversight |
| 2 规则怎样写 | [Kaplow：规则与标准](https://scholarship.law.duke.edu/dlj/vol42/iss3/2)（先读前 30 页）；[临床预测规则综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC6704664/) | [决策表的检查](https://arxiv.org/abs/1603.07466)；[RAND/UCLA 方法手册](https://www.rand.org/content/dam/rand/pubs/monograph_reports/2011/MR1269.pdf) | rules versus standards; decision table; expert elicitation; clinical decision rule |
| 3 规则怎样长大 | [评价者自己的标准也在变](https://arxiv.org/abs/2404.12272)；[错误分析问答](https://hamel.dev/blog/posts/evals-faq/) | [逐条累加规则的实际运行记录](https://typeset.io/pdf/experience-with-ripple-down-rules-3a5f80agye.pdf)；[先例的理论](https://plato.stanford.edu/entries/legal-reas-prec/) | criteria drift; ripple-down rules; codebook refinement; case-based reasoning |
| 4 事实怎样看清 | [先分项评估，最后才下结论](https://sloanreview.mit.edu/article/a-structured-approach-to-strategic-decisions/) | [概念瓶颈模型](https://arxiv.org/abs/2007.04612)；[校准](https://arxiv.org/abs/1706.04599)；[先补哪一项材料](https://arxiv.org/abs/1809.11142) | mediating assessments; concept bottleneck; calibration; active feature acquisition |
| 5 规则怎样执行 | [Logic-LM](https://arxiv.org/abs/2305.12295)；[RuleArena](https://arxiv.org/abs/2412.08972) | [Catala：给法律写的语言](https://arxiv.org/abs/2103.03198)；[SCOPE](https://arxiv.org/abs/2610.31062) | neuro-symbolic; policy as code; domain-specific language; three-valued logic |
| 6 怎样得到答案 | [两种标注方式](https://arxiv.org/abs/2112.07475)；[PPI](https://arxiv.org/abs/2301.09633)；[大模型能否代替标注者的检验](https://arxiv.org/abs/2501.10970) | [大模型标注的隐藏风险](https://arxiv.org/abs/2509.08825)；[PPI++](https://arxiv.org/abs/2311.01453)；[挑哪些件给人标](https://arxiv.org/abs/2403.03208) | annotation guidelines; prescriptive annotation; prediction-powered inference; LLM annotation |
| 7 答案怎样检验 | [标注质量管理](https://arxiv.org/abs/2307.08153)；[测试集里的标错](https://arxiv.org/abs/2103.14749) | [没有标准答案时怎样估计](https://jhanley.biostat.mcgill.ca/bios601/CandH-ch0102/HuiWalter1980.pdf)；[找标错的方法比较](https://arxiv.org/abs/2206.02280)；[有限人力先复核哪些](https://arxiv.org/abs/2109.00574) | inter-annotator agreement; label noise; annotation error detection; adjudication; latent class analysis |
| 8 个案怎样选 | [少见事件该抽多少](https://gking.harvard.edu/files/0s.pdf)；[数据泄漏](https://arxiv.org/abs/2207.07048) | [主动测试](https://arxiv.org/abs/2103.05331)；[对比集](https://arxiv.org/abs/2004.02709)；[学习曲线综述](https://arxiv.org/abs/2103.10948) | stratified sampling; active learning; active testing; case-control sampling; data leakage |
| 9 比例怎样配 | [数据配比综述](https://arxiv.org/abs/2604.16380)；[按组重新平衡就很有效](https://arxiv.org/abs/2110.14503) | [Data-centric AI 综述](https://arxiv.org/abs/2303.10158)；[数据挑选综述](https://arxiv.org/abs/2402.16827)；[DoReMi](https://arxiv.org/abs/2305.10429)；[多来源学习的理论](https://www.alexkulesza.com/pubs/adapt_mlj10.pdf) | data mixing; data mixture; class imbalance; importance weighting; domain adaptation; data selection |
| 10 规则怎样自动改 | [SEEK](https://people.dbmi.columbia.edu/~ehs7001/Clancey-Shortliffe-1984/Ch18.pdf)；[GEPA](https://arxiv.org/abs/2507.19457) | [列生成](https://arxiv.org/abs/1805.09901)；[行为测试 CheckList](https://arxiv.org/abs/2005.04118)；[自动修复的过拟合](https://people.cs.umass.edu/~brun/pubs/pubs/Smith15fse.pdf) | theory refinement; rule induction; prompt optimization; automated program repair; regression testing |
| 11 怎样验收 | [赢家诅咒](https://arxiv.org/abs/2610.09239)；[工业抽样验收](https://www.itl.nist.gov/div898/handbook/pmc/section2/pmc22.htm) | [先学习后检验](https://arxiv.org/abs/2110.01052)；[随时有效的推断](https://arxiv.org/abs/2210.01948)；[只标变化的部分](https://arxiv.org/abs/1903.00278) | acceptance sampling; holdout reuse; sequential testing; risk control; external validation |
| 12 原因怎样分清 | [DISDE](https://arxiv.org/abs/2303.02011)；[第一处错误为什么会误导](https://neurips.cc/virtual/2026/178229) | [先模拟修好再决定](https://arxiv.org/abs/1611.08309)；[切片发现](https://arxiv.org/abs/2203.14960)；[谱效应](https://pmc.ncbi.nlm.nih.gov/articles/PMC4916916/) | error analysis; distribution shift attribution; Kitagawa decomposition; slice discovery |
| 13 上线后怎样监测 | [选择性标签](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf)；[概念漂移综述](https://arxiv.org/abs/2004.05785) | [策略性行为](https://arxiv.org/abs/1506.06980)；[反馈循环](https://arxiv.org/abs/1706.09847)；[上线检查清单](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) | concept drift; CUSUM; selective labels; verification bias; performative prediction |
| 16 和大模型训练对照 | [基于规则的奖励](https://arxiv.org/abs/2411.01111)；[人的反馈训练有哪些问题](https://arxiv.org/abs/2307.15217)（先读第 3 节） | [用分歧检验规范](https://arxiv.org/abs/2510.07686)；[奖励过度优化](https://arxiv.org/abs/2210.10760)；[由弱到强的泛化](https://arxiv.org/abs/2312.09390)；[过程监督](https://arxiv.org/abs/2305.20050) | RLHF; rule-based rewards; reward over-optimization; weak-to-strong generalization; process supervision |

**检索的窍门。** 同一件事在不同领域名字不同。先用中文说清楚，在[术语对照表](00-terms.md)里找到两三个英文名，分别搜索；找到一篇合适的综述以后，看它引用了谁、谁又引用了它，比继续换关键词更快。

---

## 15.3　八周学习安排

每周读两章左右，做练习，同时在项目里做一件对应的事。项目里的事不依赖学完全部内容。

| 周 | 读 | 从 15.1 节选读 | 在项目里做 |
|---:|---|---|---|
| 1 | 第 1、2 章 | 第 1、2 篇 | 把现有书面规则写成一张决策表，查出遗漏和冲突 |
| 2 | 第 3、4 章 | 第 3 篇 | 逐件看 30 件错例，归类，数件数 |
| 3 | 第 5、6 章 | 第 4 篇 | 把答案表补上“依据哪一版规则”“看到了什么” |
| 4 | 第 7 章 | 第 5 篇 | 自己重判 20 件，量一次前后一致的比例 |
| 5 | 第 8、9 章 | 第 6、7 篇 | 给每批数据写明抽中概率和用途 |
| 6 | 第 10、11 章 | 第 8、9 篇 | 写一张验收单 |
| 7 | 第 12、13 章 | 第 10 篇 | 做一次上限分析；比较历史和首日两批 |
| 8 | 第 14、16 章 | 重读觉得没有懂的一篇 | 完成头 3 组裁定，对照停止信号 |

**只想尽快推进项目的话**：先读第 14 章，按它做；遇到不明白的环节，再回到对应的章。

---

## 15.4　怎样读一篇论文，怎样判断能不能用

**读三遍，每遍目的不同。** 第一遍只看题目、摘要、图表和结论，决定值不值得继续；第二遍看方法和实验设置，跳过证明；第三遍只在准备使用时读，逐条核对假设。

**用一个结论以前，问六个问题：**

1. **它的任务和我们的像在哪里，不像在哪里？** 例如，数据配比的公式多数来自大模型预训练，那里有上万亿字的数据；我们只有几百件（9.7 节、9.10 节）。
2. **答案从哪里来？** 如果论文里的答案是人数投票或者大模型给的，“准确率”的含义就不同。
3. **和什么比？** 比的是随机基准，还是认真调过的简单办法？
4. **差距有多大，数据有多少？** 提高 2 个百分点、测试集 100 件，等于没有证据。
5. **挑过吗？** 试了多少种设置，报告的是不是最好的一种？有没有在另一批数据上验证？
6. **代价是什么？** 需要多少标注、多少计算、多少专业人员？

**再做一个最小的检验。** 拿 20 到 50 件自己的个案试一次。论文里的数字只决定值不值得试，不决定效果。

---

## 15.5　还没有定论的问题

下面这些问题，学术界的证据互相矛盾或者很少，遇到时不要轻信任何一方：

| 问题 | 目前的情况 |
|---|---|
| 大模型能不能代替人标注 | 有的研究认为强于众包工人，有的发现直接使用会让三成以上的统计结论出错。取决于任务，要在自己的数据上检验（6.5 节） |
| 自动优化提示词是否可靠 | 有报告提高很多的，也有报告近一半的次数比不改还差的（10.5 节） |
| 几个大模型投票有多大用 | 它们常常错在同一处，几个相当于几个人没有统一答案，要实测（4.4 节、7.5 节） |
| 自动定配比有没有公认的好办法 | 没有。学来的比例换了模型或数据常常不再适用，“每个来源一样多”是很强的对照（9.7 节） |
| 主动学习能省多少人工 | 在标准数据集上常有收益，换一个模型或任务可能消失；挑出来的数据不能直接用来估计成绩（8.5 节） |
| 规则没写全时，AI 怎样总结人的意图 | 研究刚开始，同样的答案可以总结出几套效果一样的规则（6.7 节、10.4 节） |
| 规则、答案都不全时，怎样保证自动改进有效 | **没有找到完整的先例。** 本文第 14 章的流程由几个领域的做法拼接而成，关键步骤只有模拟和局部证据支持 |

**关于 2026 年的论文。** 引用的 2026 年论文多数是预印本，没有经过同行评审，数字由作者自己报告。它们可以说明“有人试过、方向如何”，不宜当作定论。

---

## 15.6　几本书

想系统学习，书比论文合适。下面五本按通行评价推荐。**前四本这次没有重读**；最后一本是免费的在线手册，只读了引用到的几节：

| 书 | 对应 | 说明 |
|---|---|---|
| [Human-in-the-Loop Machine Learning](https://www.manning.com/books/human-in-the-loop-machine-learning)，Robert Monarch，2021 | 第 6–9 章 | 主动学习、标注质量、标注人员管理，偏实用 |
| [Natural Language Annotation for Machine Learning](https://www.oreilly.com/library/view/natural-language-annotation/9781449332693/pr01.html)，Pustejovsky 与 Stubbs，2012 | 第 3、6、7 章 | 从定义任务、写指南到裁定的完整过程 |
| [Content Analysis](https://www.sagepub.com/en-us/nam/content-analysis/book258450)，Krippendorff，第四版 2018 | 第 6、7 章 | 编码手册和信度的经典教材，作者就是 α 系数的提出者 |
| [Trustworthy Online Controlled Experiments](https://www.cambridge.org/core/product/identifier/9781108653985/type/book)，Kohavi、Tang 与 Xu，2020 | 第 11、13 章 | 上线实验和常见的统计陷阱 |
| [NIST 工程统计手册](https://www.itl.nist.gov/div898/handbook/)，免费在线 | 第 7、11、13 章 | 测量系统分析、抽样验收、控制图 |

理论推导请看本仓库的乙篇《LLM 驱动的可解释决策学习：理论与学术全景》，各章“延伸”里标了对应的节。

## 练习

1. ★ 从 15.2 节选一篇必读，只读摘要和图表，用三句话写下：它解决什么问题，用什么办法，效果多大。
2. ★★ 对同一篇，回答 15.4 节的六个问题。
3. ★★★ 选一个 15.5 节里没有定论的问题，设计一个用你们自己的 50 件个案就能做的小检验。写明事先的预期和判断标准。

<details>
<summary>提示</summary>

第 1、2 题没有标准答案。常见的疏漏是没有写“和什么比”以及“测试集有多少件”。

第 3 题可以参考：“几个大模型投票有多大用”。取 50 件有可靠答案的个案，让三个不同的大模型各判一次，数出“三个都错”的件数，和“各自错误率相乘”的预期比较。如果实际远多于预期，说明它们常常一起错，投票的好处很小。

</details>
