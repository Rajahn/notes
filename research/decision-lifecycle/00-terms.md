# 术语对照表

我们遇到的每一个环节，都有学科长期在研究，只是名字不同。这份表把平时的说法和查文献用的名字对上。

**怎么用**

1. 先在第一部分找到环节，看它叫什么、哪个学科在研究、有哪些主要方法。
2. 再到第二部分找具体的词，得到中英文名称和本文讲解的位置。
3. 用英文名去检索以前，看一眼第三部分，避开同名不同义的词。

---

## 一、每个环节叫什么、有哪些主要方法

| 环节 | 学术名称 | 主要在哪些学科 | 主要方法 | 现成的流程在哪里 |
|---|---|---|---|---|
| 写成文规则 | 知识获取（knowledge acquisition）、编码手册开发（codebook development）、规则与标准之争（rules versus standards） | 知识工程、社会科学研究方法、法学、临床医学 | 用具体案例访谈、决策表、德尔菲法、RAND/UCLA 适宜性方法 | [2.6 节](02-rule-making.md)专家两轮打分；2.7 节临床决策规则的开发阶段 |
| 让规则随个案补充 | 标准变化（criteria drift）、开放文本（open texture）、先例推理（precedential reasoning） | 法理学、人机交互、知识工程 | 误差分析、饱和判断、先例的类比与区分、涟漪下降规则 | [3.4 节](03-rule-revision.md)错误归类；3.5 节一次裁定的写法 |
| 看材料、认定事实 | 结构化判断（structured judgment）、概念瓶颈模型（concept bottleneck model） | 判断与决策心理学、计量学、多模态模型 | 分项评估、重复观察、校准、按信息价值补材料 | [第 4 章末](04-fact-finding.md)“一套可以照着做的流程” |
| 可靠地执行规则 | 基于规则的系统（rule-based system）、规则即代码（rules as code）、神经符号人工智能（neuro-symbolic AI） | 人工智能、软件工程、法律科技 | 决策表、领域专用语言、三值逻辑、蜕变测试 | [5.6 节](05-execution.md)检验程序的六种办法 |
| 请人给出参照答案 | 数据标注（data annotation）、内容分析（content analysis） | 计算语言学、社会科学研究方法 | 规定式标注、盲标、大模型标注、预测驱动推断 | [6.3 节](06-annotation.md)从规划到交付的九步 |
| 保证答案准确 | 标注质量管理（annotation quality management）、信度与效度（reliability, validity） | 计算语言学、心理测量学、诊断医学、质量管理 | 一致性系数、抽查、控制题、潜在类别模型、找标错、裁定 | [第 7 章末](07-annotation-quality.md)人力很少的版本 |
| 选取个案 | 抽样设计（sampling design）、主动学习（active learning） | 抽样调查、流行病学、机器学习 | 分层抽样、奈曼分配、逆概率加权、主动测试、对比集 | [第 8 章末](08-sampling.md)“一套可以照着做的流程” |
| 分配比例 | 数据配比（data mixing）、多来源学习（multi-source learning）、类别不平衡学习（class imbalance） | 机器学习、大模型训练 | 重要性加权、分组平衡、先验修正、温度采样、RegMix、DoReMi | [第 9 章末](09-data-mixing.md)配比十步；9.8 节后训练数据的组成步骤 |
| 自动修改规则 | 理论修正（theory refinement）、规则归纳（rule induction）、提示词优化（prompt optimization）、自动程序修复（automated program repair） | 机器学习、软件工程 | 放宽与收紧、序贯覆盖、列生成、反例引导、文字反思 | [第 10 章末](10-rule-optimization.md)一轮迭代 |
| 独立验收 | 留出检验（holdout validation）、抽样验收（acceptance sampling）、外部验证（external validation） | 统计学、工业质量管理、临床研究 | 精确置信区间、序贯检验、先学习后检验 | [第 11 章末](11-honest-evaluation.md)“一套可以照着做的流程” |
| 分辨原因 | 误差分析（error analysis）、分布变化归因（distribution shift attribution） | 机器学习、人口学、教育测量 | 替换实验、Kitagawa 分解、Cochran–Mantel–Haenszel 检验、切片发现 | [第 12 章末](12-diagnosis.md)“一套可以照着做的流程” |
| 上线后监测 | 概念漂移（concept drift）、统计过程控制（statistical process control）、选择性标签（selective labels） | 工业质量管理、机器学习、信贷与司法研究 | 随机抽查、控制图、累计和、影子运行 | [13.9 节](13-monitoring.md)报警后查的次序；第 13 章末 |
| 接成一个流程 | 机器学习过程模型（machine learning process model）、数据治理（data governance） | 软件工程、数据管理、管理学 | CRISP-ML(Q)、人在回路中的学习、变更管理 | [14.5 节](14-playbook.md)一轮怎么走；14.6 节模板 |

**整件事叫什么。** 没有一个现成的名字覆盖全部环节。最接近的五个说法是：**以数据为中心的人工智能**（data-centric AI）、**可扩展监督**（scalable oversight）、**临床决策规则的开发与验证**、**内容审核中的政策与模型对账**，以及**大模型的后训练与对齐**（post-training, alignment）。第 1 章 1.7 节比较了几个领域各自管到哪里，第 16 章专门和最后一个对照。

---

## 二、逐条对照

### 整件事（第 1 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 有把握才下结论，没把握就存疑 | 选择性预测（selective prediction）；带拒绝选项的分类（classification with a reject option） | 用“不下结论”换取下结论时更准 | 1.2 |
| 支持、不支持、存疑三种结论 | 三支决策（three-way decision） | 由两个门槛分出三个区域 | 1.2 |
| 没把握就转给人 | 学会转交（learning to defer） | 转交时要考虑人也会错、人擅长什么 | 1.2 |
| 判错和漏判的代价不同 | 代价敏感决策（cost-sensitive decision making） | 代价决定门槛 | 1.2 |
| “责任”到底指什么 | 构念（construct）、操作化（operationalization） | 不能直接看见的概念，要写成可以衡量的条件 | 1.4 |
| 量的是不是真正关心的东西 | 构念效度（construct validity） | 指标和概念是否相符 | 1.4 |
| 人看不过来，靠强 AI 作代理 | 可扩展监督（scalable oversight） | 人力有限时怎样保证 AI 按人的意图做 | 1.5 |
| 用有错的答案教出更好的模型 | 由弱到强的泛化（weak-to-strong generalization） | 随机的错会抵消，一致的偏差会被学走 | 1.5 |
| 准、召 | 精确率（precision，这套文档简称精度）、召回率（recall，简称召回） | 医学上分别叫阳性预测值（positive predictive value）和灵敏度（sensitivity） | 1.8 |
| 应支持的占多少 | 占比（prevalence）、基础比例（base rate） | 不写占比的精度没有意义 | 1.8 |

### 写规则（第 2 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 把专家的做法问出来 | 知识诱导（knowledge elicitation）、认知任务分析（cognitive task analysis） | 用具体案例问，不请专家直接总结 | 2.3 |
| 标注手册、判定手册 | 编码手册（codebook）、标注指南（annotation guidelines） | 每一类写清定义、适用、不适用和例子 | 2.3 |
| 写死，还是看情况 | 规则与标准（rules versus standards） | 常见而相似的写成规则，少见的留给判断 | 2.2 |
| 条件和结论的对照表 | 决策表（decision table） | 每一行是一种条件组合 | 2.4 |
| 有没有漏掉、有没有冲突 | 完备性与一致性检查（completeness and consistency checking） | 可以由程序自动查 | 2.4 |
| 证据不足时先按哪边算 | 举证责任（burden of proof）、推定（presumption）、缺省推理（default reasoning） | 事先规定说不清的后果由谁承担 | 2.5 |
| 几位负责人意见不同 | 德尔菲法（Delphi method）、RAND/UCLA 适宜性方法 | 匿名、多轮、允许保留分歧 | 2.6 |
| 像医生那样开发判断规则 | 临床决策规则（clinical decision rule） | 推导、验证、效果分析，分阶段推广 | 2.7 |
| 把规则直接写进提示词 | 政策即提示词（policy-as-prompt） | 省去翻译，但执行不稳定 | 2.8 |

### 补充和修订规则（第 3 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 规则总有管不到的情形 | 开放文本（open texture） | 文字不可能预见所有情形 | 3.1 |
| 还有多少情形没见过 | 饱和（saturation）、Good–Turing 估计 | 用只出现过一次的情形来推算 | 3.2 |
| 看得越多，标准越变 | 标准变化（criteria drift）、概念演化（concept evolution） | 变的是评价者心里的标准 | 3.3 |
| 原则和个案来回修正 | 反思平衡（reflective equilibrium） | 两边都可以改，直到不再冲突 | 3.3 |
| 标注方案一轮轮改 | MAMA 循环、MATTER 循环 | 小批试标，改方案，再试标 | 3.3 |
| 把错误归成几类 | 误差分析（error analysis）；开放编码（open coding）、主轴编码（axial coding） | 先逐件写原因，再合并成类 | 3.4 |
| 一次裁定能管多远 | 先例推理（precedential reasoning）；类比（analogy）、区分（distinguishing） | 按结果约束，或按理由约束 | 3.5 |
| 只加例外，不动原来的 | 涟漪下降规则（ripple-down rules）、默认加例外（defaults with exceptions） | 例外只在出错的地方生效 | 3.6 |
| 旧答案还作不作数 | 数据来历（data provenance）、标签版本 | 每条答案写明依据哪一版规则 | 3.7 |

### 认定事实（第 4 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 先分项写事实，最后才下结论 | 中间评估法（mediating assessments protocol） | 防止先有结论再找理由 | 4.1 |
| 凭经验综合，还是按公式合成 | 临床判断与统计判断（clinical versus statistical prediction） | 固定的合成办法平均更准 | 4.1 |
| 先看出中间概念，再推结论 | 概念瓶颈模型（concept bottleneck model） | 可以单独检查和改正每个概念 | 4.1 |
| 把“破损”写成看得见的条件 | 操作性定义（operational definition） | 不同的人看了会得到同样的答案 | 4.2 |
| 一个事实看得准不准 | 灵敏度（sensitivity）、特异度（specificity） | 有的里面看出多少，没有的里面看对多少 | 4.5、4.8 |
| 多看几遍，总错在同一处 | 相关误差（correlated errors） | 重复只能消除随机的错 | 4.4 |
| 说九成把握，是不是真有九成 | 校准（calibration） | 说的把握和实际比例是否一致 | 4.6 |
| 先补哪一样材料 | 信息价值（value of information）、主动获取特征（active feature acquisition） | 看补了以后结论会不会变 | 4.7 |
| 它是真的看了，还是猜的 | 忠实性（faithfulness） | 涂黑或换图以后答案应当改变 | 4.5 |

### 执行规则（第 5 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 同样的输入，两次结果不同 | 非确定性（non-determinism） | 大模型调到最稳的设置仍会变 | 5.1 |
| 规则单独写，由统一的程序执行 | 知识库与推理机分离；专家系统（expert system） | 改规则不用改程序 | 5.2 |
| 规则写成程序 | 规则即代码（rules as code）、政策即代码（policy as code） | 可以测试、可以比较版本 | 5.2 |
| 为判断规则专门设计的语言 | 领域专用语言（domain-specific language，DSL） | 只能写本领域需要的内容，便于检查 | 5.2、5.7 |
| 大模型看，程序判 | 神经符号人工智能（neuro-symbolic AI） | 观察交给模型，推理交给程序 | 5.3 |
| 有的条件看不清时怎样推 | 三值逻辑（three-valued logic，Kleene logic） | 只有不影响结论时才能忽略看不清的条件 | 5.4 |
| 几条规则结论相反，听哪条的 | 可废止推理（defeasible reasoning）、冲突消解（conflict resolution） | 写明优先次序，而不是靠程序的先后 | 5.5 |
| 程序写得对不对；规则定得对不对 | 验证（verification）；确认（validation） | 前者对照规格，后者对照意图 | 5.6 |
| 不知道正确答案，怎么测试 | 测试判据问题（test oracle problem）；蜕变测试（metamorphic testing）、差分测试（differential testing）、变异测试（mutation testing） | 测答案之间应有的关系 | 5.6 |

### 取得答案（第 6 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 标数据 | 数据标注（data annotation、labeling）；内容分析（content analysis） | 后者是社会科学里更早的说法 | 6.1、6.3 |
| 要各人的看法，还是统一执行 | 描述式标注与规定式标注（descriptive, prescriptive annotation） | 标注之前必须先选一种 | 6.1 |
| 指南里的例子把人引偏 | 标注指令偏差（instruction bias） | 标注者会模仿例子 | 6.4 |
| 先看了 AI 的答案，就跟着走 | 锚定（anchoring）、自动化偏差（automation bias） | 应当先作答，再看建议 | 6.4 |
| 能不能让 AI 代替人标 | 大模型标注（LLM annotation）；替代标注者检验（alternative annotator test） | 在自己的数据上比较以后再决定 | 6.5 |
| 少量人工加大量 AI 答案 | 预测驱动推断（prediction-powered inference）；基于设计的监督学习（design-based supervised learning）；主动推断（active statistical inference） | 用人工答案校正 AI 的偏差 | 6.6 |
| 从人的答案里总结规则 | 判断自举（judgmental bootstrapping）、策略捕捉（policy capturing）、透镜模型（lens model） | 去得掉随机的错，去不掉一致的偏差 | 6.7 |
| 几个人本来就有不同看法 | 人类标签差异（human label variation） | 分歧有时是信息 | 6.8 |
| 给数据附一份说明 | 数据说明书（datasheets for datasets） | 写明来源、用途、限制 | 6.9 |

### 保证答案准确（第 7 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 怎样确保标得准 | 标注质量管理（annotation quality management） | 事前、事中、事后各有办法 | 第 7 章 |
| 几个人判得一不一致 | 标注者间一致性（inter-annotator agreement） | 一致不等于正确 | 7.1、7.2 |
| 同一个人前后一不一致 | 标注者自身一致性（intra-annotator agreement） | 隔两周重判一次 | 7.1 |
| 扣掉碰巧的一致 | 机会校正系数（chance-corrected agreement）：Cohen κ、Fleiss κ、Krippendorff α、Gwet AC1 | 占比悬殊时要小心解读 | 7.2 |
| 抽一些来检查 | 抽样检验（sampling inspection） | 件数决定能说到什么程度 | 7.3 |
| 混进几道有答案的题 | 控制题、金标题（control questions、gold questions） | 看标注者靠不靠谱 | 7.4 |
| 没有标准答案，也想知道谁更准 | 潜在类别模型（latent class model）：Dawid–Skene、Hui–Walter | 从互相一致的模式反推错误率 | 7.5 |
| 让机器找出可能标错的 | 标注错误检测（annotation error detection）、置信学习（confident learning） | 排出复核的先后 | 7.6 |
| 只复核有分歧的 | 差异复核偏差（discrepant analysis）、核验偏差（verification bias） | 成绩会虚高 | 7.7 |
| 参照答案本身有错 | 不完美参照标准（imperfect reference standard） | 量出的成绩有上限 | 7.8 |
| 判断忽松忽严 | 噪声审计（noise audit）、概化理论（generalizability theory） | 拆成宽严、因案而异、前后不一 | 7.9 |
| 最后定下一个答案 | 裁定（adjudication）、标签聚合（label aggregation） | 多数投票不是唯一的办法 | 7.10 |
| 答案有错也照样学 | 带噪标签学习（learning with noisy labels） | 规则程序和神经网络的办法不同 | 7.11 |

### 选取个案（第 8 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 每件都有已知的机会被抽到 | 概率抽样（probability sampling） | 只有这样才能推算总体 | 8.2 |
| 按类分开抽 | 分层抽样（stratified sampling）；奈曼分配（Neyman allocation） | 差别大的层多抽 | 8.3 |
| 多抽的部分要还原 | 逆概率加权（inverse probability weighting，Horvitz–Thompson 估计） | 每件代表“抽中概率的倒数”那么多件 | 8.2 |
| 加权以后实际顶多少件 | 有效样本量（effective sample size，Kish） | 分量越不均匀，损失越大 | 8.4 |
| 挑最有用的给人标 | 主动学习（active learning） | 为改进而挑 | 8.5 |
| 挑最能说明成绩的来检验 | 主动测试（active testing） | 为测量而挑，要修正偏差 | 8.5 |
| 少见的一类多抽一些 | 病例对照抽样（case-control sampling）、罕见事件抽样 | 之后要按占比修正 | 8.6 |
| 容易判错的；只差一点的一对 | 难例挖掘（hard example mining）；对比集（contrast set） | 检查依据的是不是关键事实 | 8.7 |
| 检验用的个案混进了训练 | 数据泄漏（data leakage） | 同一订单、同一商家的个案要放在同一边 | 8.8 |
| 再标下去还有没有用 | 学习曲线（learning curve）；样本量与功效分析（power analysis） | 看曲线是否变平 | 8.9 |
| 哪批数据用过几次 | 数据版本管理（data versioning） | 用途和次数都要登记 | 8.10 |

### 分配比例（第 9 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 数据配比 | 数据配比（data mixing）、混合比例（mixture proportions）、来源加权（domain reweighting） | 给各个来源分名额；大模型训练里最常用的说法 | 9.1、9.7 |
| 按件数推算比例 | 温度采样（temperature-based sampling）；UniMax | 从“按件数”到“一样多”之间取一个折中 | 9.7 |
| 新旧数据怎样合用 | 多来源学习（multi-source learning）、域适应（domain adaptation） | 差别越大、新数据越多，旧数据分量越低 | 9.2、9.3 |
| 给不同的个案不同的分量 | 重要性加权（importance weighting） | 只适合“个案变了、做法没变” | 9.4 |
| 正负各一半 | 类别不平衡学习（class imbalance）；过采样、欠采样、代价敏感学习、门槛移动（threshold moving） | 多数情况下等于移动门槛 | 9.5 |
| 调过比例以后，把概率换算回来 | 先验修正（prior correction） | 按真实占比还原 | 9.5 |
| 少见的情形不要被忽略 | 长尾学习（long-tailed learning）、分组稳健优化（Group DRO） | 按情形平衡，或盯住最差的一组 | 9.6 |
| 自动找出最好的比例 | 离线与在线配比：RegMix、DoReMi、在线数据配比（online data mixing）、数据配比定律 | 没有一种稳定胜过平均分配 | 9.7 |
| 挑哪些样本来训 | 数据选择（data selection）、核心集（coreset）、数据剪枝（data pruning） | 去重最便宜，应当最先做 | 9.9 |
| 一件数据值多少 | 数据估值（data valuation）：影响函数（influence functions）、Data Shapley | 估计去掉它会怎样 | 9.9 |
| 先学容易的，再学难的 | 课程学习（curriculum learning） | 对规则程序影响的是修改次序 | 9.9 |

### 自动修改规则（第 10 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 根据错例自动改规则 | 理论修正（theory refinement）、知识库精化（knowledge base refinement） | 从已有规则出发，改动尽量小 | 10.3 |
| 从数据里学出规则 | 规则归纳（rule induction）：序贯覆盖、决策树、列生成（column generation）、归纳逻辑编程 | 从零开始，要求答案可靠 | 10.4 |
| 找一件反例，再改一次 | 反例引导的归纳综合（counterexample-guided inductive synthesis，CEGIS） | 直到找不出反例 | 10.4 |
| 自动改提示词 | 提示词优化（prompt optimization） | 需要可信的外部检验 | 10.5 |
| 错在哪一步、哪一条 | 归因（credit assignment）、故障定位（fault localization） | 用替换来判断，不靠大模型读日志 | 10.2 |
| 改好一处，坏了别处 | 负向翻转（negative flip）、回归测试（regression testing） | 总分会掩盖它 | 10.6 |
| 每种能力出几道小题 | 行为测试（behavioral testing） | 应当不变的、应当改变的、最基本的 | 10.6 |
| 改好几件、改坏几件，算不算进步 | 符号检验（sign test）、McNemar 检验 | 只看结论变了的个案 | 10.7 |
| 只对得上这一批，换一批就不行 | 过拟合（overfitting） | 自动修复程序同样会迎合测试 | 10.6、11.2 |

### 验收（第 11 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 留一批不看，最后再用 | 留出检验（holdout validation） | 用过就不再是留出 | 11.1 |
| 同一批数据反复用 | 留出集复用（holdout reuse）、自适应数据分析（adaptive data analysis） | 每看一次都会泄漏一点 | 11.2 |
| 挑最好的一个，成绩偏高 | 赢家诅咒（winner's curse） | 挑得越多，虚高越多 | 11.2 |
| 抽几件，决定通过不通过 | 抽样验收（acceptance sampling）；操作特性曲线（operating characteristic curve） | 同时算出误放和误退的机会 | 11.3、11.4 |
| 边查边决定要不要停 | 序贯分析（sequential analysis）、序贯概率比检验（SPRT）、随时有效的推断（anytime-valid inference） | 随便停会让误放机会变大 | 11.5 |
| 选门槛时保证达标 | 先学习后检验（Learn then Test）、风险控制（risk control） | 从严到松依次检验 | 11.7 |
| 换一段时间、换一批人再验 | 外部验证（external validation）；影响评价（impact analysis） | 只在开发数据上成立的规则不能用 | 11.8 |
| 先写好标准，再看结果 | 预先登记（pre-registration） | 防止看了结果再改标准 | 11.8 |
| 请不相关的人来挑问题 | 有效的质疑（effective challenge）；模型风险管理（model risk management） | 要有能力、够独立、有权推动修改 | 11.8 |

### 分辨原因（第 12 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 先改哪一环收益最大 | 上限分析（ceiling analysis）；替换实验（oracle substitution） | 先假装已经修好，看成绩能涨多少 | 12.2、12.3 |
| 几个原因各占多少 | Shapley 值 | 不受先后次序影响的分摊办法 | 12.3 |
| 是这批更难，还是我们变差了 | Kitagawa–Oaxaca–Blinder 分解；直接标准化（direct standardization） | 拆成构成的变化和处理的变化 | 12.4 |
| 每一类都在进步，合起来却退步 | 辛普森悖论（Simpson's paradox） | 构成变了 | 12.4 |
| 换一群人，成绩就不同 | 谱效应（spectrum effect） | 同一种检查，难易构成不同 | 12.4 |
| 事实一样，两批却判得不同 | 项目功能差异（differential item functioning）；Cochran–Mantel–Haenszel 检验 | 先按事实配对，再比较 | 12.5 |
| 数据变了 | 分布变化（distribution shift）：协变量偏移（covariate shift）、标签偏移（label shift）、概念漂移（concept drift） | 变的是个案、占比，还是做法 | 12.6 |
| 哪一类特别差 | 切片发现（slice discovery） | 切得多了，碰巧也会找到 | 12.7 |

### 监测（第 13 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 上线以后情况变了 | 概念漂移（concept drift） | 检测、理解、适应三步 | 13.1、13.6 |
| 只看得到一部分结果 | 选择性标签（selective labels）、验证偏倚（verification bias）、拒绝推断（reject inference） | 三个领域对同一件事的叫法 | 13.2 |
| 每天看数字有没有异常 | 统计过程控制（statistical process control）：比例控制图（p chart）、累计和（CUSUM） | 后者对小而持续的变化更灵敏 | 13.5、13.6 |
| 当事人学会了应付规则 | 策略性行为（strategic behavior）、古德哈特定律（Goodhart's law） | 依据要选难以伪装的事实 | 13.7 |
| 决定反过来改变了以后的数据 | 施为性预测（performative prediction）、反馈循环（feedback loop） | 只按申诉改规则就是一例 | 13.3、13.7 |
| 先并行运行，不生效 | 影子运行（shadow deployment）；灰度发布（canary release） | 先比较，再小范围生效 | 13.8 |

### 组织流程（第 14 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 把全过程管起来 | 机器学习过程模型（CRISP-ML(Q)）、机器学习运维（MLOps） | 分阶段，每一步有质量检查 | 1.7、第 14 章 |
| 管好数据和来历 | 数据治理（data governance）、数据来历（data provenance） | 谁、何时、依据什么 | 14.2 |
| 人和 AI 怎样分工 | 人在回路中的学习（human-in-the-loop learning） | 人裁定，AI 归纳和执行 | 14.3 |
| 不只改做法，还检查标准 | 双环学习（double-loop learning） | 恒温器会问“为什么定在这个温度” | 14.1 |

### 和大模型训练对照（第 16 章）

| 平时怎么说 | 学术名称 | 一句话解释 | 在哪里讲 |
|---|---|---|---|
| 教模型按人的意图做事 | 对齐（alignment）；后训练（post-training） | 和我们的流程是同一类问题 | 16.1 |
| 用“哪个更好”的比较来训练 | 偏好数据（preference data）、奖励模型（reward model）；基于人类反馈的强化学习（reinforcement learning from human feedback，RLHF） | 奖励模型代替人打分，是一种代理信号 | 16.1 |
| 把原则写出来，让 AI 照着评 | 宪法式 AI（constitutional AI） | 标准从数据里移到条文里 | 16.5 |
| 拆成是否题，再用规则合并 | 基于规则的奖励（rule-based rewards） | 和看、判分离几乎一样，前提是政策已定 | 16.5 |
| 让模型先对照条文再回答 | 审慎对齐（deliberative alignment） | 只给相关的一节条文，判几次取最低分 | 16.5 |
| 只看结论，还是检查每一步 | 结果监督（outcome supervision）、过程监督（process supervision） | 理由错了，结论也可能碰巧对 | 16.6 |
| 和 AI 越来越一致，真实成绩却在下降 | 奖励过度优化（reward over-optimization）；奖励作弊（reward hacking） | 照着代理信号改得太久 | 16.3、16.7 |
| 从强 AI 的答案里总结规则 | 知识蒸馏（knowledge distillation）、规则提炼（rule extraction） | 学生换成了规则程序 | 16.8 |
| 学了新的，旧的变差 | 灾难性遗忘（catastrophic forgetting）、对齐代价（alignment tax） | 对应我们的负向翻转 | 16.3 |
| 评测题混进了训练数据 | 基准污染（benchmark contamination） | 成绩虚高 | 16.3 |
| 用自己做对的结果再训练自己 | 自训练（self-training） | 头一两轮有用，数据少时会过拟合 | 16.10 |
| 只用 AI 生成的数据，越训越差 | 模型坍缩（model collapse） | 真实答案要保留并累积 | 16.10 |

---

## 三、同名不同义，检索时小心

| 词 | 在这里的意思 | 别处的意思 |
|---|---|---|
| DSL | 领域专用语言（domain-specific language） | 基于设计的监督学习（design-based supervised learning），社会科学里校正 AI 标注的方法，缩写相同 |
| bootstrapping | 判断自举：用模仿人的模型代替人 | 统计学的自助法（bootstrap），即反复重抽样来估计误差；或自训练 |
| calibration | 校准：说的把握和实际比例一致 | 标注者一起讨论、统一标准的会议；抽样调查里按已知总数调整权重 |
| validation | 确认：规则是不是定得对 | 训练时用来挑模型的那份数据（validation set） |
| precision | 精确率：判支持的里面对的比例 | 统计学里指估计有多精密，即误差范围有多窄 |
| reliability | 信度：重复测量是否一致 | 工程上指系统不出故障的概率 |
| drift | 概念漂移：个案和结论的关系变了 | 标准变化（criteria drift）：评价者自己的标准变了 |
| bias | 系统偏差：平均起来偏向一边 | 社会意义上的偏见 |
| policy | 业务政策、判断规则 | 强化学习里的“策略”；policy capturing 又指归纳一个人的判断方式 |
| regression | 回归测试里的“退步” | 回归分析 |
| acceptance sampling | 抽样验收：抽几件决定整批是否通过 | 接受—拒绝抽样（rejection sampling），一种产生随机数的算法 |
| mixing、mixture | 数据配比：各来源取多少 | mixup：把两个样本插值成一个新样本；混合模型（mixture model）：一种统计模型 |
| active learning | 主动挑选要标注的数据 | 教育学里指学生主动参与的学习方式 |
| ground truth、gold standard | 参照答案。它可能有错，本文因此不叫“真值” | 有的论文默认它没有错 |
| label shift | 标签偏移：各类的占比变了 | 不是标签标错；标错叫标签噪声（label noise） |
| alignment | 对齐：让系统按人的意图做事 | 机器翻译和知识图谱里，指把两边相同的词或实体对上 |

还有几组**意思相近、必须分清**的概念：

- **一致**（agreement）和**正确**（accuracy）：三个人可以一致地判错。
- **信度**（reliability）和**效度**（validity）：量得稳定，不等于量对了东西。
- **验证**（verification）和**确认**（validation）：程序忠于规则，不等于规则合乎意图。
- **没规定**和**看不清**：前者要裁定，后者要更好的材料或观察。

---

## 四、检索时怎样组合

先用学术名称，再加上场景和文献类型。几个可以直接用的组合：

| 想找什么 | 检索式 |
|---|---|
| 怎样保证标注准确 | `annotation quality management survey`；`inter-annotator agreement adjudication guidelines` |
| 大模型能不能代替标注者 | `LLM annotation validity test human annotators`；`prediction-powered inference` |
| 数据配比 | `data mixing survey language model pretraining`；`domain reweighting multi-source learning`；`data selection survey` |
| 自动修改规则 | `theory refinement rule base`；`LLM rule induction codebook revision` |
| 答案不可靠时怎样评价 | `imperfect reference standard diagnostic accuracy`；`label noise test set evaluation` |
| 小样本怎样验收 | `acceptance sampling proportion sample size`；`anytime-valid sequential test` |
| 上线后只看得到一部分结果 | `selective labels`；`verification bias correction`；`reject inference` |

中文文献里，“标注质量”“标签噪声”“类别不平衡”“概念漂移”“三支决策”“神经符号”都是通行的检索词。“数据配比”这次用中文检索到的论文很少，直接用英文 data mixing 检索更有效。

读哪一篇、先读哪一节，见[第 15 章](15-reading-guide.md)；全部来源见[引用来源总表](references.md)。
