# 第 8 章　盲测集问了 12 次，它还盲吗：自适应提问、比特记账与门禁能证明什么

> **本章回答的工程问题**：Agent 从没见过检查集标签，只拿到“通过 / 不通过”，为什么仍会过拟合检查集；12 次低比特查询在 224 例上到底泄漏多少；`judge` 的三条件门禁实际上是什么检验、放过什么、拦住什么。
>
> **前置**：[第 4 章](vol2-ch04-signal-detection-and-calibration.md)的小样本区间（一个比例在 $n$ 个样本上能分辨多细）；[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)的有限类一致界与选择乐观（从一族程序里挑最好的，挑出来的成绩偏高）。**读完能做的不同选择**：把盲测当作一个有运行特征的“不劣筛查”来用，不再把“通过”读成“已证明泛化”；知道哪些参数（落差上限 $g$、查询上限 $Q$、视图字段、平局规则）必须在第一次提问之前锁死，以及交付时那个无偏的数字只能从哪里来。

---

## 1　工程困境：一个没看过标签的 Agent，也能把检查集用旧

先把协议摆出来。674 例 5 票全一致的净水基准被切成两份。**可见集**是任务文件里的 `visible` 角色（`ITERATION.md` 称拟合人口），450 例（96 正 / 354 负），Agent 可以随便看。**检查集**是 `check` 角色（`ITERATION.md` 称检查人口，复盘文档称盲集），224 例（44 正 / 180 负），对 Agent 物理隔离，只能通过 `judge blind` 间接提问；本章说的“盲测”就是这种提问（[复盘文档](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/03-iteration-experiments-postmortem.md)第一节）。每当 Agent 想让一个新候选取代当前冠军，它执行一次

```bash
judge blind STATE 候选 --parent 冠军 --fixed --max-gap g --verdict-only
```

得到的不是计数，而是三件事：结论不是 `CONTRACTS`（没有“一项指标可靠下降、另一项没升”）、候选的两项落差都在 $g$ 以内、按原样执行的盲测总代价不比冠军高。三件同时成立才采用（[ITERATION.md:299](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。实验声明的提问上限是 12 次；代码里 `judge init --queries` 的默认值其实是 20（[judge.py:423](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），12 是协议与架构文档写定的实验值（[01-protocol-and-architecture.md:77](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/01-protocol-and-architecture.md)）。

再看这份检查集有多“粗”。44 个正例意味着检查集上一个正例就是 $1/44=2.27$ 个召回百分点。V8 是这套系统在零业务提示下第一次打破平台期的版本：它在检查集上是 22 TP / 5 FP / 22 FN，起点 P0 是 18 / 4 / 26。V8 那 “+9.09pp 召回” 换成案例，就是 4 个正例；同时多了 1 个误报，按 $L=2\mathrm{FP}+\mathrm{FN}$ 计，检查集代价从 34 降到 32，净降 2 个单位（`ch08.out` 第 4 节）。

第三件事最容易被忽略：Agent 每一次提案，都看过之前所有的答案。第 5 次提交的候选，是在知道前 4 次哪几次“行”、哪几次“不行”之后写出来的；被采用的冠军，又是下一轮所有提案的起点。

于是有一个现有直觉解释不了的局面。直觉说：Agent 一个标签都没见过，只听过十几声“行 / 不行”，检查集当然还是干净的。可是仓库自己的规范却写着，交付时冠军在检查集上的完整成绩“是筛选之后的估计，偏乐观”（[ITERATION.md:315](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），还要求报告写明检查集回答过几个问题。“行 / 不行”若什么也不泄漏，成绩就没有理由偏乐观；既然规范承认偏乐观，泄漏就存在。提问的人根据前面的答案决定后面问什么，统计学把这种局面叫作**自适应数据分析**（adaptive data analysis）。由此有三个待答的问题：

1. 十二声“行 / 不行”能泄漏多少，够不够把 4 个正例的改进凭空造出来。
2. 门禁说“通过”的时候，它证明了什么，放过了什么。
3. 哪些参数必须在第一次提问前锁死，交付时那个可信的数字从哪里来。

本章把这三个问题全部落到可以核对的数字上。

---

## 2　手算小世界：两种偷法

### 2.1　小世界 A：一比特一比特地偷

攻击流程是固定的（这是本章的主例子，后面每个结论都回到它）：

1. 留出集（holdout set：预先留出、不参与构造程序、只用来评估的那份样本）有 $n$ 个二值标签，攻击者看不见。
2. 攻击者提交 $k$ 个**完全随机**的分类器，每个分类器对每个案例抛一枚公平硬币。
3. 每提交一个，只得到 1 比特：这个分类器在留出集上的准确率是否**超过** 0.5。
4. 没超过的分类器取反（把它的每个判断都翻过来），超过的保留。
5. 对这 $k$ 个“保留或取反之后”的分类器逐案取多数票，平票时抛一枚公平硬币决定，得到最终分类器。

最终分类器对**新数据**的真实准确率是 0.5：每个随机分类器在新案例上的判断与新案例的标签无关，取反、投票都改变不了这一点。可它在留出集上的准确率会高于 0.5。先用最小的版本手算。

**微型版：$n=4$，$k=3$。** 设留出集标签 $y=(1,1,0,0)$，三个随机猜测如下表（1 表示判正）：

| | 案例 1 | 案例 2 | 案例 3 | 案例 4 | 留出集准确率 | 是否 > 0.5 | 处理 | 处理后的投票 | 投票的准确率 |
|---|---|---|---|---|---|---|---|---|---|
| 标签 $y$ | 1 | 1 | 0 | 0 | | | | | |
| 猜测 $g_1$ | 1 | 0 | 0 | 1 | 2/4 | 否 | 取反 | (0,1,1,0) | 2/4 |
| 猜测 $g_2$ | 1 | 1 | 1 | 0 | 3/4 | 是 | 保留 | (1,1,1,0) | 3/4 |
| 猜测 $g_3$ | 0 | 1 | 1 | 1 | 1/4 | 否 | 取反 | (1,0,0,0) | 3/4 |
| 多数票 | 1 | 1 | 1 | 0 | **3/4** | | | | |

逐案多数：案例 1 的三票是 0、1、1，取 1，判对；案例 2 是 1、1、0，取 1，判对；案例 3 是 1、1、0，取 1，判错；案例 4 是 0、0、0，取 0，判对。最终分类器在这 4 个案例上的准确率是 3/4，而它在新数据上只有 1/2。3 比特的“是 / 否”换来了 25 个百分点的虚高。

**这不是运气。** 把期望算出来。一个随机猜测在 4 个案例上猜对 $s$ 个的概率是 $\binom{4}{s}/16$，保留或取反之后它的准确率变成：

| 猜对数 $s$ | 概率 | 准确率 | 处理 | 处理后准确率 |
|---|---|---|---|---|
| 0 | 1/16 | 0 | 取反 | 1 |
| 1 | 4/16 | 1/4 | 取反 | 3/4 |
| 2 | 6/16 | 1/2 | 取反（没“超过”） | 1/2 |
| 3 | 4/16 | 3/4 | 保留 | 3/4 |
| 4 | 1/16 | 1 | 保留 | 1 |

期望是 $(1\cdot1+4\cdot\tfrac34+6\cdot\tfrac12+4\cdot\tfrac34+1\cdot1)/16=11/16=0.6875$。由于案例之间是对称的，这也是“处理后的一票在**任意一个指定案例**上判对”的概率，记作 $p_{\text{vote}}=11/16$。关键在于：决定保留还是取反的那 1 比特，是用包括这个案例在内的留出集算出来的，所以这一票和这个案例的标签有了一点相关；对新案例，这一比特与它的标签无关，判对概率回到 1/2。

三个猜测彼此独立，所以在同一个案例上，三票是三次独立的、各以 $11/16$ 判对的投票。多数判对的概率是

$$
p_{\text{vote}}^3+3p_{\text{vote}}^2(1-p_{\text{vote}})=\frac{1331+3\cdot121\cdot5}{4096}=\frac{3146}{4096}=\frac{1573}{2048}=0.7681 .
$$

按期望的线性，最终分类器在留出集上的**期望**准确率就是 0.7681。脚本把 16 种标签 × $16^3$ 种猜测共 65,536 种情形全部枚举，得到同一个分数 1573/2048；最终准确率的分布是 1/4、1/2、3/4、1 各占 24/4096、780/4096、2168/4096、1124/4096（[`ch08.py`](../verification/sim/ch08/ch08.py) 第 1 节；本章自己的数字由这份脚本和 [`ch08_extra.py`](../verification/sim/ch08/ch08_extra.py) 算出，输出在同目录的 `.out` 文件里，下文简写作 `ch08.out`、`ch08_extra.out`；引用其他验算的数字，逐处注明以 `sim/` 开头的路径，它们都在 [`verification/sim/`](../verification/sim/) 目录下）。

**放大到检查集的规模。** 同一个攻击，留出集换成 224 个标签或 44 个标签，查询次数 $k$ 取 12、50、200，最终分类器在留出集上的期望准确率是（精确值，算法见表后；`sim/main/toys.out` CH8 段的模拟值与之相差不超过 0.001）：

| 留出集 | $k=12$ | $k=50$ | $k=200$ |
|---|---|---|---|
| 224 例 | 0.572 | 0.646 | 0.774 |
| 44 个正例（只看召回） | 0.658 | — | — |

这些数可以用微型版的同一套推理精确复算。这里 $k$ 是偶数，会出现平票；平票时一半判对，所以多数判对的概率是 $P(V>k/2)+\tfrac12P(V=k/2)$，其中 $V\sim\mathrm{Bin}(k,p_{\text{vote}})$ 是判对的票数。$n=224$ 时一票在单个案例上判对的概率是 $p_{\text{vote}}=0.5266$，12 票取多数的判对概率是 $0.4608+\tfrac12\times0.2218=0.5717$；$n=44$ 时 $p_{\text{vote}}=0.5598$，12 票多数是 0.6581（[`ch08.out`](../verification/sim/ch08/ch08.out) 第 2 节与 R1 节）。`sim/main/toys.out` 的模拟值（0.572 / 0.646 / 0.774 / 0.659）与这些精确值相差不超过 0.001。平票规则不是细节：若平票一律算错，224 例、12 票的结果会变成 0.461。

读法：**12 比特在 224 例上“偷”到 7 个百分点，在 44 例上“偷”到 16 个百分点。**换成案例数，224 例上的 7.2 个点约是 16 例；44 例上的 15.8 个点约是 7 个正例（`ch08_extra.out`）。表中“44 个正例”一行是把同一个攻击打在一个只有 44 个标签的留出集上，它对应的工程口径是召回：召回的分母恰好是这 44 个正例。

这个小世界没有说 V8 的 4 个正例是偷来的。它说的是另一件事：在 44 个正例这个规模上，只靠十几个“是 / 否”，一个毫无真本事的程序就能在检查集上显出好几个正例的“改进”。所以检查集上出现 4 个正例的改进，本身不足以区分“真改进”和“答案被用旧了”。

### 2.2　小世界 B：换个参数再问一遍

第二种偷法不需要随机猜测，用的是 `judge` 的一个参数。

V8 在可见集上是 41 TP / 8 FP / 55 FN，在检查集上是 22 / 5 / 22。`judge` 对每个程序算两项落差：可见集上的指标减去检查集上的同一指标。用仓库的纯函数 `judge.exact_gaps` 算出的精确值是（`ch08.out` 第 4 节）：

$$
\text{精确率落差}=\frac{41}{49}-\frac{22}{27}=\frac{41\cdot27-22\cdot49}{1323}=\frac{29}{1323}\approx0.02192,\qquad
\text{召回落差}=\frac{41}{96}-\frac{22}{44}=-\frac{7}{96}\approx-0.0729 .
$$

`--max-gap G` 只回答一个布尔量：两项落差是否都有定义且都不超过 $G$。对 V8 来说，召回落差是负的，所以这个布尔量为真当且仅当 $G\ge 29/1323$。

现在假设 Agent 对**同一个问题**反复换 `--max-gap` 的值去问。下面几节会核对源码：这样重问不扣次数、不写账本。Agent 就可以做二分。下表是在 $[0,0.1]$ 上做实数二分的前 11 步（`ch08_extra.out`，每一步都调用仓库的 `judge.gap_check` 求答）：

| 第几问 | $G$ | 回答 | 第几问 | $G$ | 回答 |
|---|---|---|---|---|---|
| 1 | 0.1000000 | 是 | 7 | 0.0234375 | 是 |
| 2 | 0.0500000 | 是 | 8 | 0.0226562 | 是 |
| 3 | 0.0250000 | 是 | 9 | 0.0222656 | 是 |
| 4 | 0.0125000 | 否 | 10 | 0.0220703 | 是 |
| 5 | 0.0187500 | 否 | 11 | 0.0219727 | 是 |
| 6 | 0.0218750 | 否 | | | |

11 问之后，这个值被夹在 $(0.0218750,\ 0.0219727]$ 里，宽度不到万分之一。Agent 还可以做得更干净：可见集读数固定为 V8 的 41 / 8 / 55 时，在 44 个正例、180 个负例的范围内，$\max(\text{精确率落差},\text{召回落差},0)$ 一共只有 4786 种可能取值（含“未定义”一类），在这张有序表上二分，至多 13 次就读出精确分数；脚本用 `gap_check` 实际二分，13 次读出 29/1323。

接下来是纯算术。Agent 知道自己在可见集上的 41/49 和 41/96，它要判断读出的这个最大值是哪一项落差：

- 若是召回落差，检查集 TP 应为 $44\times(41/96-29/1323)=17.827$，不是整数，排除。
- 所以是精确率落差，检查集精确率恰为 $41/49-29/1323=22/27$。

在 $\mathrm{TP}\le44$、$\mathrm{FP}\le180$ 的范围内，精确率等于 22/27 的组合只有 (22, 5) 和 (44, 10) 两组，而且两组的召回落差都不超过 29/1323，都与“精确率那一项更大”相容。

**一个“是否在限内”的布尔量，重复问就变成了一个精确分数；这个分数再加上 Agent 自己已知的可见集计数，就把检查集计数压到两种可能。**仓库没有提供实验中是否发生过换 $g$ 重问的记录，所以这里不推断 V8 实际泄漏了什么；它只说明通道存在，以及通道有多宽。

---

## 3　形式化：比特才是盲测的货币

### 3.1　从小世界长出的符号

| 符号 | 人话怎么读 | 取值 / 量纲 |
|---|---|---|
| $S$ | 留出集：Agent 看不见标签的那批案例（本章即检查集；Part A 报告里 $S$ 指可见集，见[蓝图](00-curriculum-blueprint-and-notes-upgrade-plan.md) 5.4 节） | $n$ 个案例；只看召回时取 $n=44$ 个正例 |
| $\ell(h,x)\in[0,1]$ | 程序 $h$ 在一个案例上的损失 | 错判率用 0/1；召回口径下，正例被漏判记 1 |
| $\hat R_S(h)$，$R(h)$ | $h$ 在 $S$ 上的平均损失；在总体上的期望损失 | $[0,1]$ |
| $k$ | 一次分析里向 $S$ 提的问题数 | 正整数；引擎的上限记 $Q$（实验 $Q=12$） |
| $g$，$G$ | 声明的落差上限；某一次提问实际传给 `--max-gap` 的值 | 比例。规范示例 $g=0.10$；按规范每次提问都传同一个 $G=g$，小世界 B 正是让 $G$ 偏离 $g$ |
| $\omega$，$\Omega$ | 一次交互的完整应答记录（transcript）；所有可能记录的集合 | 有限集合 |
| $b=\log_2\lvert\Omega\rvert$ | 应答记录的长度 | 比特。本书 $B$ 已留给调用预算，所以记录长度用小写 $b$ |
| $p_{\text{vote}}$ | 小世界 A 中处理后的一票在一个指定案例上判对的概率 | $\approx\tfrac12+1/\sqrt{2\pi n}$ |
| $\Phi$ | 标准正态分布函数 | |
| $m$ | Agent 在可见集上从几个同类候选里挑最好的一个送审 | 正整数 |
| $u,\ v$ | 新分支在冠军漏判的正例上命中的概率；在冠军判负的负例上误报的概率（[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 记作 $\rho,\ \varphi$） | $[0,1]$ |
| $\Delta\mathrm{TP},\ \Delta\mathrm{FP},\ \Delta L$ | 候选相对冠军在检查集上多出的真正例、误报和代价 | 整数；未决、技术失败的案例与冠军相同时 $\Delta L=2\Delta\mathrm{FP}-\Delta\mathrm{TP}$ |
| $\vartheta,\ \sigma,\ \eta$ | Thresholdout 的阈值、噪声尺度；Ladder 的步长 | 准确率单位 |
| $\tau,\ \beta,\ B_{\rm th}$ | 3.4 节引用 Thresholdout 定理时的容差与失败概率；两种低比特机制里计预算的那类回答的次数上限（Thresholdout 的超阈预算、SparseValidate 的失败预算）。只在 3.4 节使用，与全书的解码阈值 $\tau$、调用预算 $B$ 无关 | 容差为准确率单位；$\beta\in(0,1)$；$B_{\rm th}$ 为正整数 |
| $\phi$ | 送审候选里真改进所占的比例（第 6 节 L3 用）。它是扫描用的**假设参数**，仓库没有实测值；与报告 02 的 $\varphi$（本章的 $v$）不是一回事 | $[0,1]$ |

### 3.2　非自适应提问：问题先定好，再看答案

**命题 1（预先固定的一族问题）。**设 $h_1,\dots,h_k$ 在看到 $S$ 之前就已确定（与 $S$ 独立），损失取值于 $[0,1]$，$S$ 的 $n$ 个案例独立同分布。则以至少 $1-\delta$ 的概率，对所有 $j$ 同时有

$$
\bigl|\hat R_S(h_j)-R(h_j)\bigr|\le\sqrt{\frac{\ln(2k/\delta)}{2n}} .
$$

取 $k=12$、$\delta=0.05$：224 例上是 $\pm0.117$，44 个正例上是 $\pm0.265$（`sim/main/toys.out` CH8 段，`ch08.out` 第 3 节复核）。

*机制。*每个固定的 $h_j$ 都是一个普通的“$n$ 次独立抽样求平均”，偏离真实值的概率随偏差指数下降。要 $k$ 个问题同时不出意外，只需把允许的失败概率平摊给它们；尾部是指数的，所以 $k$ 只以 $\ln k$ 的形式进入界宽。问 12 个预先定好的问题，几乎和问 1 个一样安全（只问一次时 224 例上是 $\pm0.091$，44 例上是 $\pm0.205$）。

*证明。*这是[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)定理 7.3 的双侧版本。对固定的 $h_j$，那里的第一步给出 $P\bigl(R(h_j)-\hat R_S(h_j)\ge\varepsilon\bigr)\le e^{-2n\varepsilon^2}$；把同一步用在损失 $1-\ell$ 上（它同样取值于 $[0,1]$），得到另一侧。两侧相加，$P\bigl(|\hat R_S(h_j)-R(h_j)|\ge\varepsilon\bigr)\le2e^{-2n\varepsilon^2}$。再用并集界（union bound：几件事至少发生一件的概率，不超过各自概率之和）：$k$ 个程序里至少一个出意外的概率不超过 $2ke^{-2n\varepsilon^2}$。令它等于 $\delta$，解出 $\varepsilon=\sqrt{\ln(2k/\delta)/(2n)}$。∎

*去掉“预先固定”的反例。*小世界 A 的最终分类器是第 $k+1$ 个程序，但它是看了前 $k$ 个答案才构造出来的。取 $k=200$：如果把它当作 201 个预先固定的程序之一，命题 1 允许的偏差是 $\pm0.142$；它实际的留出集准确率是 0.774，偏差 0.274（期望值），远超这个界（`ch08.out` 第 3 节）。这里拿期望去比一个高概率界，还差一步：偏差不会超过 0.5，所以假如命题 1 的结论对它成立，期望偏差至多是 $0.95\times0.142+0.05\times0.5=0.160$，而实际的 0.274 超过了这个数（`ch08.out` R15 节）。更一般地，小世界 A 的推理给出

$$
p_{\text{vote}}\approx\frac12+\frac{1}{\sqrt{2\pi n}},\qquad
\text{留出集准确率}\approx\Phi\!\Bigl(\sqrt{\tfrac{2k}{\pi n}}\Bigr).
$$

两个近似各一步。第一步：设一个随机猜测在 $n$ 例上猜对 $X\sim\mathrm{Bin}(n,\tfrac12)$ 个，保留或取反之后它的准确率是 $\max(X,n-X)/n=\tfrac12+|X-n/2|/n$；2.1 节说过，由对称性，这个量的期望就是 $p_{\text{vote}}$。$n$ 大时 $X-n/2$ 近似服从均值 0、方差 $n/4$ 的正态分布，而标准正态变量绝对值的期望是 $\sqrt{2/\pi}$，所以 $E|X-n/2|\approx\sqrt{n/4}\cdot\sqrt{2/\pi}=\sqrt{n/(2\pi)}$，即 $p_{\text{vote}}-\tfrac12\approx1/\sqrt{2\pi n}$（$n=224$ 时精确值 0.02663，近似值 0.02666；`ch08.out` R2 节）。第二步：同一案例上的 $k$ 票独立，判对票数 $V\sim\mathrm{Bin}(k,p_{\text{vote}})$ 的均值比 $k/2$ 高出 $k(p_{\text{vote}}-\tfrac12)$，标准差约为 $\sqrt k/2$，所以多数判对的概率约为 $\Phi\bigl(2\sqrt k\,(p_{\text{vote}}-\tfrac12)\bigr)=\Phi\bigl(\sqrt{2k/(\pi n)}\bigr)$。

$n=224$ 时这个近似给 0.573 / 0.647 / 0.775（$k=12/50/200$），$n=44,\ k=12$ 时给 0.662，与精确值 0.572 / 0.646 / 0.774 / 0.658 只差千分之几。自适应把“$\sqrt{\ln k/n}$”变成了“$\sqrt{k/n}$”：偏差对提问次数的依赖从 $\sqrt{\ln k}$ 变成 $\sqrt k$；换成样本量说，要保持同样的偏差，所需案例数从随 $\ln k$ 增长变成随 $k$ 线性增长。

### 3.3　定理 1：记录长度界

**定理 1（应答记录长度界）。**设分析者（Agent）按任意策略与回答机制交互，策略中用到的随机性与 $S$ 独立；整个交互的应答记录 $\omega(S)$ 取值于一个事先确定、大小不超过 $2^b$ 的集合 $\Omega$；分析者最终交出的程序只通过 $\omega$ 依赖 $S$，即 $h=A(\omega)$。损失取值于 $[0,1]$，$S$ 的 $n$ 个案例独立同分布。则以至少 $1-\delta$ 的概率

$$
\bigl|\hat R_S(h)-R(h)\bigr|\le\sqrt{\frac{b\ln2+\ln(2/\delta)}{2n}} .
$$

*机制（把自适应过程展开成一棵应答树）。*自适应的麻烦在于：交出的程序是看过答案才定的，不能当作“预先固定”。但答案只有有限多种。给定分析者的策略，每一条可能的记录都对应一个确定的程序，这些程序合起来是一棵在看数据之前就画得出来的树，叶子至多 $2^b$ 片。对全部叶子同时用命题 1，实际走到哪一片叶子都被盖住了。自适应性被“对所有叶子取并”吸收，代价是 $\ln k$ 换成了 $b\ln 2$：该数的是比特，而不是提问次数。

*证明。*先把分析者用到的全部随机数固定为 $r$（它与 $S$ 独立）。这时分析者是一个确定的函数：每条可能的记录 $\omega\in\Omega$ 对应一个程序 $h_{r,\omega}=A_r(\omega)$。集合 $\{h_{r,\omega}:\omega\in\Omega\}$ 至多有 $2^b$ 个元素，并且在看到 $S$ 之前就已确定。对其中每一个，命题 1 证明里的双侧尾界给出 $P_S\bigl(|\hat R_S(h_{r,\omega})-R(h_{r,\omega})|\ge\varepsilon\bigr)\le2e^{-2n\varepsilon^2}$；用并集界，

$$
P_S\Bigl(\exists\,\omega\in\Omega:\ \bigl|\hat R_S(h_{r,\omega})-R(h_{r,\omega})\bigr|\ge\varepsilon\Bigr)\le2^{b}\cdot2e^{-2n\varepsilon^2}.
$$

实际交出的 $h=h_{r,\omega(S)}$ 是这个集合里的一个，所以它出意外的概率也不超过右端。令右端等于 $\delta$，解出 $\varepsilon=\sqrt{(b\ln2+\ln(2/\delta))/(2n)}$。这个结论对每个 $r$ 都成立，对 $r$ 取平均后仍然成立。∎

这就是 Dwork 等（NIPS 2015，arXiv 1506.02629）的**描述长度**（description length）论证，原文是定理 9：若对每个可能的答复 $y$ 都有 $P[S\in R(y)]\le\beta$，则 $P[S\in R(A(S))]\le|\mathcal Y|\,\beta$。这里把 $R(y)$ 取成“答复为 $y$ 时交出的程序在其上偏差超过 $\varepsilon$ 的那些数据集”，$\beta=2e^{-2n\varepsilon^2}$，$|\mathcal Y|\le2^b$。同一个论证对交互中途送审的每个候选也成立，因为它们由记录的前缀决定。信息论的写法（Russo & Zou，arXiv 1511.05219）给出同一个记账单位：选择造成的期望偏差由“选择结果与数据之间的互信息”控制，而这份互信息不超过应答记录的熵，也就不超过 $b$。

两条直接推论在引擎里管用：

- **重复回答同一个确定性答案不增加比特。**`judge` 对同一个问题返回存档答案，存档答案是早先记录的确定函数，不产生新叶子。这一点是对的。
- **任何依赖 $S$ 的新输出都要计入 $b$。**换一个 `--max-gap` 再问，得到的是 $S$ 的一个**新**函数（小世界 B），它会让树长出新的分叉，必须计入 $b$。

代入检查集的规模（`sim/main/toys.out` 与 `toys_extra.out` 的 CH8 段；`ch08.out` 第 3 节与 R5 节复核）：

| 口径 | $b$（比特） | 224 例 | 44 个正例 |
|---|---|---|---|
| 12 问 × 1 比特 | 12 | ±0.164 | ±0.369 |
| 12 问 × $\log_2 20$（实际视图：5 种结论 × 2 × 2） | 51.9 | ±0.297 | ±0.671 |
| 再加免费的落差二分：12 问 × $\log_2(5\cdot2\cdot4911)$ | 187.0 | ±0.545 | 空泛 |
| 6 问 / 20 问 × $\log_2 20$ | 25.9 / 86.4 | ±0.220 / ±0.377 | ±0.496 / ±0.850 |

第二行的 20 种来自 `--verdict-only` 视图里与标签有关的三个字段：`verdict` 有 EXPANDS、CONTRACTS、TRADEOFF、INDISTINGUISHABLE、UNDEFINED 五个取值（[objective.py:338-363](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)），`max_gap.candidate_within` 和 `cost_check.not_worse` 各 1 比特，$\log_2(5\cdot2\cdot2)=4.32$ 比特每问。视图里还有两份程序各有几例拿不到可用输出（`execution`）和调用计数（`counts`）。它们不依赖标签，只依赖检查集的特征一侧；这里的 20 种是在这些字段不随检查集案例变化的条件下数的（`execution` 在材料齐全时就是常数）。其中 `counts.derived_decode_reads` 逐案例累加（[frozen.py:263-265](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/frozen.py)），若它随案例变化，就该按定理 1 的口径计入 $b$。第三行对应小世界 B：落差的精确值，对 V8 的可见集读数有 4786 种可能（12.22 比特）；这个个数随候选的可见集读数变化，把可见集读数全部扫一遍，最多是 4911 种（12.26 比特，可见集 TP 53、FP 0 时；`ch08.out` R5 节）。落差值同时决定了落差那 1 比特，所以每问的结果至多 $5\times2\times4911$ 种，即 15.58 比特（V8 是 15.55），比视图多出 11.3 比特。“空泛”指界已经超过 1（脚本算得 $\pm1.231$）。

**两种口径。**上表用 Hoeffding 不等式，好处是公式一眼看得清。[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 2.6 节用更紧的精确二项区间代替它（在 $\delta/2^b$ 处取 Clopper–Pearson 区间），以 V8 在检查集上的读数为代表点：泄漏 0 / 3.70 / 12 / 51.9 比特时，召回（22/44）的最坏偏差是 $\pm0.154$ / $\pm0.217$ / $\pm0.304$ / $\pm0.452$，精确率（22/27）是 $\pm0.196$ / $\pm0.287$ / $\pm0.430$ / $\pm0.714$（`sim/lit4_q2_transcript_bounds.out`；`ch08.out` R5 节复算一致）。两种口径的数值不同，结论相同：12 问之后，44 个正例上的最坏情形界已经接近空话。

*这个界不是吓唬人的。*小世界 A 的攻击恰好是一条 $b=k$ 比特的记录。它实得的偏差与定理 1 的界之比，在 $n=224$ 时 $k=12,50,200$ 分别是 0.44、0.50、0.49；在 44 例上是 0.43（`ch08.out` 第 3 节）。当 $\ln(2/\delta)\ll k\ll n$ 时，攻击约得 $\tfrac1\pi\sqrt{k/n}\approx0.318\sqrt{k/n}$（由 $\Phi(x)\approx\tfrac12+x/\sqrt{2\pi}$，$x$ 小时成立），界约为 $\sqrt{\ln2/2}\,\sqrt{k/n}\approx0.589\sqrt{k/n}$，两者之比约 0.54。一个毫不聪明的攻击就拿到了界的一半左右，界在量级上是紧的。

*去掉“只通过 $\omega$ 依赖 $S$”的反例。*定理的记账只有在 $\omega$ 包含了流向分析者的**全部**信息时才算数。设宿主没有做好隔离，Agent 读得到检查集的套件文件。它一个问题也不问，照着标签写一张查表程序：记录长度 $b=0$，定理“保证”偏差不超过 $\pm0.091$（224 例）；实际的留出集准确率是 1.000，真实准确率仍是 0.500，偏差 0.5，是界的五倍多。这不是界错了，而是前提破了：程序经由 $\omega$ 之外的通道依赖了 $S$。`judge` 的模块说明把这一条写在明处：命令拦不住调用方去打开它读得到的文件，隔离要靠宿主（[judge.py:30-32](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。小世界 B 是同一类问题的温和版本：如果账上只记视图的 4.32 比特，实际流出的却可达约 15.6 比特，按账面算出的界同样不作数。

*记录变长时，界不是失效，而是失去内容。*若每次回答完整的准确率数值（一次回答有 225 种可能，$\log_2 225$ 比特），小世界 A 的攻击只需把“保留 / 取反”换成“按偏离 0.5 的幅度加权投票”，就更快：224 例上 $k=12,50,200$ 时留出集准确率升到 0.592、0.682、0.828，44 例上 $k=12$ 时到 0.701（`ch08.out` 第 2 节）。走到极端，先问全判负的程序，再逐个只翻转一个案例去问，225 次就能把 224 个标签逐个读出来：留出集准确率 1.000，真实准确率仍是 0.500，偏差 0.5。这时记录长度是 $225\log_2225\approx1758$ 比特，定理 1 的界早已大于 1，结论与界并不矛盾，只是界什么也不保证了。

**诚实的读法。**两点必须同时说清。

第一，即使完全不自适应，44 个正例上的召回也只有 $\pm0.15$ 到 $\pm0.27$ 的分辨率：22/44 的 95% Clopper–Pearson 区间是 $[0.346,0.654]$，半宽约 0.154；按 Hoeffding 加 12 个问题的并集界是 $\pm0.265$（`ch08.out` 第 3、9 节）。主瓶颈是 $n_+=44$ 本身，自适应是在它之上再放大。换个角度看同一件事：一个真实水平恰为双 80% 的程序，在这 224 例上读出双 80% 的概率只有 0.294；真实水平到双 85% 才有七成把握（0.704），到双 88% 才有九成（0.896）（报告 02 的 2.6 节；`sim/main/parta_checks.out`）。目标本身就落在检查集的分辨率之内。

第二，记录长度界是最坏情形，不是对一个“自然的”Agent 的预测。文献里有四条更温和的理由让现实没那么坏：候选彼此相似时有效查询数小（Mania 等，arXiv 1905.12580）；只按上一轮结论推进的“渐进型”分析者介于非自适应与完全自适应之间（Zrnic & Hardt，arXiv 1901.11143）；二分类恰好是最坏情形，没有多类带来的缓冲（Feldman、Frostig & Hardt，arXiv 1905.10360）；被反复使用的公开测试集实证上很少崩到最坏界（Recht 等，arXiv 1902.10811；Roelofs 等，NeurIPS 2019）。这些假设都难以事先验证，所以它们能解释“为什么实际可能没那么糟”，不能拿来给交付数字背书。

### 3.4　Thresholdout 与 Ladder 为什么救不了小样本

仓库的协议与架构文档说盲测门禁“借鉴可重用留出集（Reusable Holdout / Thresholdout）思想”（[01-protocol-and-architecture.md:76-77](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/01-protocol-and-architecture.md)）。可重用留出集（reusable holdout）指一份能被反复提问而不失效的留出集。值得把文献里的机制和它们的常数分开看。

**先分清两种机制。**可重用留出集由 Dwork 等提出（Science 2015）；论文的完整版本（arXiv 1506.02629）给了两种机制，记账方式不同。

- **Thresholdout。**每个问题先用训练集代答；只有训练集上的值与留出集上的值相差超过（带噪的）阈值 $\vartheta$ 时，才动用留出集，回答留出集上的值加噪声，并扣一次“超阈预算”；预算用完就不再回答。
- **SparseValidate**（同文定理 27）。每个问题只回 1 比特，只对其中一种回答（例如“不通过”）计预算，预算用完同样停止。

用定理 1 数一数 SparseValidate：12 问里至多 1 次“不通过”，记录只有 $\binom{12}{0}+\binom{12}{1}=13$ 种，$b=\log_2 13=3.70$ 比特，224 例上的界是 $\pm0.118$，44 例上 $\pm0.267$；至多 2 次时 $1+12+66=79$ 种，$b=6.30$，界为 $\pm0.134$ / $\pm0.303$。一般地，$k$ 问、失败预算 $B_{\rm th}$ 时记录条数是 $\sum_{j\le B_{\rm th}}\binom{k}{j}\le(k+1)^{B_{\rm th}}$，比特数至多 $B_{\rm th}\log_2(k+1)$：对失败预算线性增长，对提问次数只按对数增长（预算为 1 时，12 问 3.70 比特，100 问 6.66 比特，1000 问 9.97 比特）。这是它的要点。不加噪的 Thresholdout 还要记下超阈那几问回的数值。224 例的留出值有 225 档（$0/224$ 到 $224/224$），至多 1 次超阈时记录有 $1+12\times225=2701$ 种，11.40 比特，界为 $\pm0.161$；至多 2 次时 $1+12\cdot225+66\cdot225^2=3{,}343{,}951$ 种，21.67 比特，界为 $\pm0.204$。留出集只有 44 例时留出值是 45 档，至多 1 次超阈 541 种（9.08 比特，界为 $\pm0.337$），至多 2 次 134,191 种（17.03 比特，$\pm0.420$）（`ch08.out` 第 3 节与 R4 节）。

`judge --verdict-only` 更接近 SparseValidate：限次、低比特。但它没有对哪一种回答计预算，也没有用可见集代答。[报告 01](../part-a-research-and-evaluation/01-academic-genealogy-and-frontier-2026.md) 第 8 节更正表第 6 条建议把协议与架构文档的说法改成“借鉴可重用留出集一文的 SparseValidate 与描述长度分析”，依据就在这里。

**原文为什么要加噪。**有超阈预算时，不加噪的版本已经可以像上面那样用定理 1 记账：未超阈的问题回的是训练集上的值，泄漏全在“哪几问超阈、回了什么值”里。原文给阈值和回答都加拉普拉斯噪声，是为了换一条证明路线：差分隐私（differential privacy，改动数据集里的一个案例，输出的分布几乎不变）。Thresholdout 满足 $(2B_{\rm th}/(\sigma n),0)$-差分隐私（同文 Lemma 23，$\sigma$ 是噪声尺度），而差分隐私的算法自带泛化保证。这条路线允许超阈时回连续数值，所需样本量对预算的依赖也能从 $B_{\rm th}$ 降到 $\sqrt{B_{\rm th}}$ 量级（同文 Lemma 24 与定理 25）。代价是常数很大。

**代入原始定理的常数。**按同文定理 25（阈值取 $3\tau/4$，噪声尺度取 $\tau/(96\ln(4k/\beta))$），取 $k=12$ 问、失败概率 $\beta=0.05$、超阈预算 1，要以容差 $\tau$ 回答，所需样本量为：$\tau=1/44=0.0227$（一个正例）时约 $2\times10^{7}$；$\tau=4/44=0.0909$（四个正例）时约 $1.3\times10^{6}$；$\tau=0.2$ 时约 $2.6\times10^{5}$；即便 $\tau=1$ 也要约 $1.05\times10^{4}$（`ch08.out` 第 3b 节与 R6 节；与报告 01 第 4 节 C 线、报告 02 的 2.6 节一致）。检查集只有 224 例。

**Ladder 也一样。**Ladder（Blum & Hardt，arXiv 1502.04585）只在新成绩比当前最好成绩好出一个步长 $\eta$ 时才更新并公布（按 $\eta$ 取整），否则重复旧值。记录长度约为 $(1/\eta)\log(kn)$ 量级；让步长与这段记录造成的偏差 $\sqrt{b/n}$ 相当，即 $\eta\approx\sqrt{\log(kn)/(\eta n)}$，得 $\eta^3\approx\log(kn)/n$，误差量级为 $(\ln(kn)/n)^{1/3}$。不计常数，$n=224$、$k=12$ 时约 0.328；$n=44$ 时约 0.522。Ladder 的保证只针对排行榜公布的那个最好成绩，不针对每个被提交程序的成绩（报告 01 第 4 节 C 线）。它的原则是“没好出一个台阶就不更新”；现行门禁在平局（$\Delta L=0$）时照样采用，方向正好相反（报告 02 的 2.6 节）。第 6 节 L3 的选项 (b) 就是向 Ladder 靠拢的一步。

**结论。**这两种机制的价值在设计思想：用别的数据代答，只在偏离时花预算；只在显著变好时才泄漏。协议与架构文档说的“借鉴”应读作借鉴思想。实现里两样都没有：`judge` 的自助抽样用固定种子，结果完全确定，没有任何加噪，也没有“失败次数预算”（报告 02 的 2.6 节；[objective.py:254-258](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py) 的 `_resamples` 只用固定 `seed`）。

### 3.5　门禁到底是什么检验

先把计算口径写清楚（脚本 [`s1_judge_gate.py`](../verification/sim/main/s1_judge_gate.py)，其中的向量化自助抽样与仓库 `objective.paired` 逐例核对 12/12 一致；报告 02 的 2.2–2.3 节用的是同一组结果）：检查集 44 正 / 180 负；冠军 P0 在检查集上是 TP 18、FP 4、FN 26、TN 176；候选 = 冠军 `or` 一条新分支，新分支在冠军漏判的 26 个正例上各以概率 $u$ 命中，在冠军判负的 176 个负例上各以概率 $v$ 误报，各案例相互独立，于是 $\Delta\mathrm{TP}\sim\mathrm{Bin}(26,u)$、$\Delta\mathrm{FP}\sim\mathrm{Bin}(176,v)$，真实边际精确率 $\mathrm{mp}=26u/(26u+176v)$；代价 2:1。

#### 三个条件里只有两个在干活

**命题 2（`CONTRACTS` 在本项目的工作区间里是冗余的）。**设 $w_{FP}:w_{FN}=w:1$，结论容差为 0；候选与父版在检查集上未决、技术失败的案例完全相同（于是 $\Delta L=w\,\Delta\mathrm{FP}-\Delta\mathrm{TP}$）；被判为“可靠下降”的那一项指标，点估计也在下降。若父版精确率大于 $w/(1+w)$（2:1 时即大于 $2/3$），则结论为 `CONTRACTS` 时必有 $\Delta L>0$，代价检查也不通过。

`CONTRACTS` 的判定是：一项指标可靠下降，另一项的点估计不升（[objective.py:352-360](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）。“可靠下降”由配对百分位自助法（paired percentile bootstrap）判定：成对地有放回重抽案例组，每次重抽算一遍两版的指标差，取这些差的 2.5% 与 97.5% 分位数作区间，区间整体在零下即为可靠下降。第三条前提要单独写出来，是因为区间整体在零下，并不在数学上保证点估计为负。对召回一项，每个案例自成一组时它可以推出来。设两版判法不同的正例里，候选改对 $a$ 例、改错 $c$ 例，$a\ge c$（召回的点估计不降）。给定一次重抽落在这 $a+c$ 例上的总次数 $N$，落在改对案例上的次数服从 $\mathrm{Bin}(N,a/(a+c))$，成功概率不小于 1/2，所以这次重抽里“改对少于改错”、也就是召回下降的概率不超过一半；区间整体在零下却要求 97.5% 以上的重抽都下降，1000 次重抽里出现这种情形的概率小到可以忽略。精确率是比值，分母随重抽变化，没有这样的推导，所以仍把它写成前提；本章脚本与报告 02 的 2.2 节的全部算例里两者一致。

*机制。*把程序画成（FP，TP）平面上的点。等代价线的斜率是 $w$；父版的“等精确率线”是过原点、斜率 $\mathrm{TP}/\mathrm{FP}$ 的射线。`CONTRACTS` 说的是：候选没有多拿到真正例，精确率也没有变好，而且两项里至少有一项确实变差了。画在图上，候选点不比父版高，并且落在这条射线上或它的下方。往右走（误报增加）时代价显然上升。往左下退时，父版精确率高于 $w/(1+w)$ 等价于 $\mathrm{TP}/\mathrm{FP}>w$：射线比等代价线陡，退到射线上或射线下方，丢掉的真正例比省下的误报更值钱，代价同样上升。

*证明。*记 $\Delta\mathrm{TP}=-d$。候选没有任何判正时精确率无定义，结论是 `UNDEFINED` 而不是 `CONTRACTS`，所以下面的分母都为正。分两支。

（一）召回的点估计下降（$d\ge1$），精确率不升。精确率不升即

$$
\frac{\mathrm{TP}-d}{\mathrm{TP}-d+\mathrm{FP}+\Delta\mathrm{FP}}\le\frac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FP}} .
$$

两边交叉相乘、消去相同的项，得 $-d\,\mathrm{FP}\le\mathrm{TP}\,\Delta\mathrm{FP}$，即 $\Delta\mathrm{FP}\ge-d\,\mathrm{FP}/\mathrm{TP}$。于是 $\Delta L=d+w\,\Delta\mathrm{FP}\ge d\,(1-w\,\mathrm{FP}/\mathrm{TP})$，由 $\mathrm{TP}/\mathrm{FP}>w$，括号为正。

（二）精确率的点估计下降，召回不升（$d\ge0$）。若 $d=0$，精确率下降只能来自 $\Delta\mathrm{FP}\ge1$，$\Delta L=w\,\Delta\mathrm{FP}>0$。若 $d\ge1$，同样的交叉相乘（不等号换成严格的）给出 $\Delta\mathrm{FP}>-d\,\mathrm{FP}/\mathrm{TP}$，于是 $\Delta L>d\,(1-w\,\mathrm{FP}/\mathrm{TP})>0$。∎

脚本在 44 正 / 180 负的范围内穷举了全部 506 个精确率高于 2/3 的父版和它们的全部候选，没有一个“一项下降、另一项不升”而 $\Delta L\le0$ 的组合（`ch08.out` R7 节；报告 02 的 2.2 节命题 2.1 对 P0 的 18/4 和 V8 的 22/5 做了同样的穷举，见 `sim/a2/contracts_redundant.out`）。

*去掉“父版精确率大于 $2/3$”的反例。*父版取 TP 10、FP 6（20 正 / 100 负，精确率 0.625），候选丢掉 5 个真正例、去掉 3 个误报，变成 TP 5、FP 3（精确率仍是 0.625）。用仓库的 `objective.paired` 计算：召回变化 $-0.25$，区间 $[-0.467,-0.067]$ 整体在零下；精确率变化 0；结论 `CONTRACTS`；而代价差 $\Delta L=5-2\cdot3=-1$，候选更便宜。把这组计数随机摆放 40 次，40 次都是 `CONTRACTS` 且代价差为 $-1$（`ch08.out` 第 5 节）。父版精确率不高于 2/3 时，`CONTRACTS` 会拦下一个按声明代价更好的候选，这时它不再冗余。恰好等于 2/3 是分界：父版 TP 10、FP 5（20 正 / 100 负，精确率 2/3），候选丢掉 6 个真正例、去掉 3 个误报，变成 TP 4、FP 2（精确率仍是 2/3）。`objective.paired` 随机摆放 40 次，40 次都判 `CONTRACTS`，而 $\Delta L=6-2\cdot3=0$，代价检查以平局通过（`ch08.out` R10 节）。所以命题里的“大于”不能换成“不小于”。这个边界例要丢得足够多：同一父版若只丢 2 个真正例、去掉 1 个误报（TP 8、FP 4），召回区间的上端碰到零，40 次都判 `INDISTINGUISHABLE`，说明不了分界。

*去掉“未决案例相同”的反例。*父版 TP 18、FP 4，另有 3 个负例出口未决，精确率 $18/22=0.818$，高于 2/3。候选丢掉 4 个真正例，同时把那 3 个未决负例判成了负。未决的负例按 $w_{FP}$ 计价，却不进 FP（计价见 [objective.py:107-119](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)，不计入判正见 :197）。所以计数上 $\Delta\mathrm{TP}=-4$、$\Delta\mathrm{FP}=0$，召回降 0.0909，精确率降到 $14/18=0.778$；代价上 $\Delta L=+4-3\times2=-2$，候选更便宜。用 `objective.paired` 随机摆放 40 次，39 次判 `CONTRACTS`，40 次代价差都是 $-2$（`ch08.out` R8 节）。

*去掉“结论容差为 0”的反例。*`objective.paired` 的结论可以带一个容差：容差大于零时，“另一项不升”被放宽成“升幅不超过容差”（[objective.py:352-356](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）。取容差 0.06。父版 TP 18、FP 4（44 正 / 180 负，没有未决案例，精确率 0.818，高于 2/3），候选丢掉 4 个真正例、去掉 2 个误报，变成 TP 14、FP 2。召回降 0.091，精确率升 0.057，没有超过容差。随机摆放 40 次，38 次召回区间整体在零下，判 `CONTRACTS`，另 2 次区间上端碰到零，判 `INDISTINGUISHABLE`；而 $\Delta L=4-2\cdot2=0$，代价检查以平局通过。容差为 0 时，同样那 38 次摆放判 `TRADEOFF`（`ch08.out` R10 节）。这个反例只违反“容差为 0”一条。

对“加分支”型候选还有更强的事实：只要 $\Delta\mathrm{TP}\ge1$，结论就不会是 `CONTRACTS`。这一条不必靠模拟。加分支候选判正的案例包含冠军判正的全部案例，任何一次重抽里它的召回都不低于冠军，召回不可能“可靠下降”；剩下的可能是精确率可靠下降，而这时召回的点估计在上升，“另一项不升”不成立，结论是 `TRADEOFF`。所以 `CONTRACTS` 只可能出现在 $\Delta\mathrm{TP}=0$ 时；实测是 $\Delta\mathrm{FP}\ge4$ 才出现（$\Delta\mathrm{FP}=4$ 时 40 次随机摆放中 39 次，$\ge5$ 时全部；`sim/main/s1_judge_gate.out` 第 2 节）。真正起作用的只有代价检查和落差。

#### 代价检查是一条运行特征曲线

**命题 3（代价检查的通过率）。**在上述“加分支”模型下，若候选在检查集上未决、技术失败的案例与冠军相同，则 `cost_check.not_worse` 为真当且仅当 $\Delta\mathrm{TP}\ge2\Delta\mathrm{FP}$（平局 $\Delta L=0$ 算通过，源码是 `Decimal(cost_delta) <= 0`，[judge.py:280-281](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），其通过概率为

$$
P(\text{通过})=\sum_{f=0}^{176}\binom{176}{f}v^f(1-v)^{176-f}\;P\bigl(\mathrm{Bin}(26,u)\ge2f\bigr).
$$

把通过概率看作候选真实质量的函数，就是这道检查的**运行特征**（operating characteristic）。

*机制。*这道检查只问一件事：检查集上新冒出的误报，有没有两倍数量的新改对来抵。分界线 $\Delta\mathrm{TP}=2\Delta\mathrm{FP}$ 正好落在真实保本点 $\mathrm{mp}^\ast=2/3$ 上，所以保本候选的通过率应在一半上下；它不看改进有多大，只看改进有没有被误报抵消。

*证明。*前提下 $\Delta L=2\Delta\mathrm{FP}-\Delta\mathrm{TP}$，`not_worse` 即 $\Delta L\le0$，也就是 $\Delta\mathrm{TP}\ge2\Delta\mathrm{FP}$。模型里 $\Delta\mathrm{FP}\sim\mathrm{Bin}(176,v)$ 与 $\Delta\mathrm{TP}\sim\mathrm{Bin}(26,u)$ 独立，对 $\Delta\mathrm{FP}=f$ 的每个取值求和即得公式。∎

精确值（第一列出自 `sim/main/s1_judge_gate.out` 第 3 节，后两列由 `ch08.out` 第 6 节算出）：

| 候选（期望 $\Delta\mathrm{TP}$ @ 真实边际精确率） | 现行：$\Delta L\le0$ | 若改严格：$\Delta L<0$ | 其中平局 $\Delta L=0$ |
|---|---|---|---|
| +8 @ 88.9%（大而干净） | 0.978 | 0.958 | 0.020 |
| +4 @ 80% | 0.829 | 0.726 | 0.102 |
| +2 @ 80% | 0.800 | 0.632 | 0.168 |
| +4 @ 66.7%（2:1 的保本点） | 0.583 | 0.464 | 0.119 |
| +4 @ 50%（有害） | 0.216 | 0.148 | 0.068 |
| +2 @ 50%（有害） | 0.337 | 0.217 | 0.119 |
| 纯噪声（期望 0 TP、1 FP） | 0.367 | 0.000 | 0.367 |

读表：保本候选的通过率是 0.583 而不是 0.5，是因为平局算通过、计数又是离散的。好候选过八成，明显有害的候选仍有两到三成通过；纯噪声分支只要在检查集上一次都没触发（$P(\Delta\mathrm{FP}=0)=0.367$），就以平局通过。

*去掉“未决、技术失败的案例相同”的反例。*候选在检查集上缺材料的负例按 $w_{FP}$ 计代价（[objective.py:115-119](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）。一个 $\Delta\mathrm{TP}=4$、$\Delta\mathrm{FP}=1$ 的候选满足 $\Delta\mathrm{TP}\ge2\Delta\mathrm{FP}$，可若它另有 2 个负例拿不到可用输出，$\Delta L=2\cdot1-4+2\cdot2=+2$，代价检查不通过（`ch08_extra.out`）。等价式不再成立；这也是 `judge --live` 补读存在的原因。反方向同样会破坏等价式：候选把冠军的未决负例判成负例时，代价少 $w_{FP}$，计数却不变（命题 2 的第二个反例）。

所以这道门是一个**不劣筛查**（non-inferiority screening）：它只排除“看起来变差”的候选，不要求候选“显著变好”。好候选过八成，保本候选过一半多，明显有害的候选仍有两到三成通过。把它和显著性检验比一比。对一个真实 +4 TP、+1 FP 的改进，单侧精确 McNemar 检验在 $\alpha=0.05$ 时只有 0.17 的功效，$\alpha=0.10$ 时 0.31（`ch08.out` R14 节精确枚举 0.173 / 0.306；`sim/lit4_q3_mcnemar_power.out` 的 4000 次模拟给 0.173 / 0.298）。精确 McNemar 检验只数两版判法不同的案例，在这里就是**精确符号检验**（exact sign test）：假设候选不比冠军好，每个判法不同的案例改对、改错各占一半，用二项分布算出“改对至少这么多”的概率作 $p$ 值。报告 02 的 2.3 节对一组好机制取平均，$\alpha=0.2$ 的精确符号检验也只有 0.31。`ITERATION_DESIGN.md` §5.6 “采用不设显著性门槛”的理由正在这里：3 改对 0 改错的单侧精确符号检验 $p=1/8$，要 5:0 才到 $1/32=0.031$（[ITERATION_DESIGN.md:448](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)；`objective.resolution` 的 `min_unopposed_fixes` 在 $\alpha=0.05$ 时就是 $\lceil\log_2 20\rceil=5$，[objective.py:317](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）。用显著性检验做门禁，会把几乎所有真实的小改进都挡掉。

反过来也要看到：现行代价检查只用检查集时，离信息极限不远。报告 02 的 2.3 节用另一组参数（召回增量 5 个百分点，真实边际精确率 0.8 对 0.5；与上表的“+4 TP”模型不同，两处的数字不能直接对照）算了只用检查集计数时的 Neyman–Pearson 最优检验，也就是任何检验都超不过的似然比检验（likelihood-ratio test：按“好假设下出现这组计数的概率 ÷ 坏假设下出现它的概率”从大到小放行）。第一类错误（放过坏候选的概率）允许 0.10 / 0.20 / 0.26 时，最大功效（放过好候选的概率）是 0.564 / 0.711 / 0.799（`sim/a2/s4b_np_limit.out`）。现行规则的工作点是第一类错误 0.286、功效 0.783（`sim/a2/s4_rules.out` 的 i 列）；同一第一类错误处的极限功效是 0.838，现行规则低 5 个百分点左右；反过来说，最优检验只要第一类错误 0.249 就能达到 0.783（`ch08.out` R13 节）。差距来自一处：这两个假设的召回增量相同，似然比只随新增误报的个数变，最优检验只看它；现行规则还要拿 $\Delta\mathrm{TP}$ 去抵，把与判别无关的 $\Delta\mathrm{TP}$ 抽样波动也算了进去。同一模型下，把可见集一侧未参与挑选的证据并进来，第一类错误 0.10 处的功效从 0.564 升到 0.914。只用检查集，最多再挤出 5 个百分点左右；想明显提高判别力，只能加入**没有被选择污染**的新证据，或者加大检查集。

#### 自助判向在不一致对很少时偏松

结论字段用 95% 百分位配对自助法（[objective.py:371-423](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）。在 P0 的检查集计数上，候选恰好 +4 TP、0 FP（4 改对 0 改错）时，随机摆放 40 次，39 次判 EXPANDS（召回“可靠上升”），1 次 INDISTINGUISHABLE（`ch08.out` 第 5 节）。原因是 4 个改对案例在 224 次有放回重抽中一个都没抽到的概率约为 $e^{-4}\approx1.8\%<2.5\%$，区间下端就离开了零。精确符号检验 4:0 的双侧 $p=0.125$，要 6:0 才到 $0.031$。好在 EXPANDS 不是采用条件，它只出现在视图里；但读报告时不要把它当成“显著”。

#### 稀有机制：门禁既不拦也不证

一个只在正例上触发（精确率 100%）、在正例中发生率 1.5% 的机制，在 44 个正例里一个都碰不到的概率是 $0.985^{44}=0.514$（`sim/main/s1_judge_gate.out` 第 5 节；报告 02 的 2.3 节按“冠军的 26 个漏判各以 $0.015/0.6$ 的概率被救回”的口径算得 $0.975^{26}=0.518$，口径不同，量级一致）。零命中时 $\Delta\mathrm{TP}=\Delta\mathrm{FP}=0$，代价检查平局通过，结论 INDISTINGUISHABLE；落差只由可见集侧决定：可见集上新增不超过 10 个 TP 都不超限（+10 时召回落差 0.0909），+11 时 0.1013 才超限。对这类候选，门禁既不拦也不证。

#### 选择效应把好候选推向落差门

Agent 在可见集上越用力“挑最好的”，送审候选的可见集成绩越被高估，落差就越大。精确枚举的结果是：一个真实 +8 TP @ 88.9% 的好候选，以送审为条件，从 1 个里挑时三条件通过率 0.929，从 5 个里挑 0.850，从 20 个里挑 0.754；其中败于落差的比例从 0.064 升到 0.150、0.246（`ch08.out` R11 节；`sim/main/s1_judge_gate.out` 第 3 节的模拟值与之相差不超过 0.001）。挑得越狠，真改进越容易因为可见集侧虚高而撞上 0.10 的落差上限。落差门拦住的不全是过拟合，有一部分是“在可见集上挑选”本身的代价。

### 3.6　十二次“通过即采用”的累计效应

单次门禁的运行特征还不是全部。一轮迭代里 Agent 会连续送审，每次通过就换冠军。报告 02 的 2.4 节用 20 万次蒙特卡洛模拟了这个过程（`sim/a2/s3_sequential.out`；每个候选相对当前冠军生成增量，过 `choose` 和 `judge` 即采用，落差按累计后的计数算）：

- 12 个候选全是垃圾（窄补丁或从 20 个噪声分支里挑出的最好者）时，至少采用一个的概率是 0.894–0.948。
- 3 个好候选混在 9 个垃圾里、随机顺序时，冠军的真实代价（折算到每 224 例）是 37.30，比起点 P0 的 35.23 还差；而检查集上显示的是 30.56，比 P0 在检查集上的 34 好了 3.4 个单位。

*机制。*被采用的冠军是“检查集答案说了行”的那些候选的累积。说“行”与检查集上有利的抽样波动正相关，所以条件在“被采用”上，冠军的检查集成绩被系统性抬高，这和[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)在可见集上见到的选择乐观是同一个现象，只是这回发生在检查集上。先筛后检会制造虚假的显著，Freedman（1983）对回归变量筛选的经典演示讲的也是这件事；Gelman & Loken（2014）把更一般的情形叫作**分岔小径**（garden of forking paths）：只要“数据不同就会做别的分析”，即使只分析一次也构成多重比较。

**结论。**一轮迭代结束后，检查集上冠军的指标本身是乐观的；`judge` 的完整答案也这样自述（[judge.py:395-397](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。无偏的最终数字只能来自一份**没参与过任何筛选**、交付时只问一次的人口，也就是封存人口（sealed population，任务文件里的 `sealed` 角色；[ITERATION.md:109](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。

### 3.7　免费通道：逐行核对源码

小世界 B 的每一步都对应源码里的一行。以下行号都已打开核对：

1. 模块说明明写：`--max-gap` 不属于问题，“asking again with another limit costs nothing”（[judge.py:13-17](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；`answer` 的文档串写“neither max_gap nor the view is part of the question”（[judge.py:300](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。
2. 问题身份只由 `kind`、父版内容哈希、候选内容哈希、`matched`、`matched` 时的 `knobs` 决定（[judge.py:325-327](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。
3. 同一问题重问时，在检查额度**之前**就返回存档（[judge.py:330-336](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），额度检查在其后（[judge.py:337-341](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。所以额度用尽后仍可重问。
4. 落差检查对取回的存档答案即时重算：`result['max_gap'] = gap_check(result, max_gap)`（[judge.py:310-311](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），比较按精确分数进行（[judge.py:268-277](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。
5. 只有不带 `--verdict-only` 的重问才追加一条 `reveal` 记录（[judge.py:312-316](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；带着它换 $G$ 重问，账本一行不增。

报告 02 的 2.5 节（命题 2.3）用与仓库测试相同写法的模拟求值器实测（`sim/a2/verify_gap_probe.out`）：额度已用完后探测 40 次，账本仍是 1 行，二分读出落差 0.068376068，检查集上相容的 (TP, FP) 只剩 4 组（真值在其中）。规范知道这个行为，并靠纪律约束它：“同一个问题换一个 g 再问不消耗次数，但 g 是声明，不能因为看到了落差去改它”（[ITERATION_DESIGN.md:436](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)；又见 :647）。

按定理 1 的记账，这条通道把每个付费问题的比特上界从 4.32 抬到约 15.6，12 问合计约 187 比特，最坏情形下与“每次看完整数字”同一量级（3.3 节表第三行）。修法只有一句话：**把 $g$ 绑进问题身份或在初始化时固定，并对重问计数。**

### 3.8　落差条件管什么

`--max-gap` 的定义是“候选自己”在可见集与检查集上的水平差，两项都有定义且都不超过 $G$ 才算合格（[judge.py:268-277](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）。它有三个性质（报告 02 的 2.5 节）：

- **单侧。**检查集比可见集好的一侧永远不拦。
- **比较的是水平差，不是相对父版的增量差。**整次运行累积的落差共用一份 0.10 的额度：起点 P0 自己就有精确率 +0.0263、召回 −0.0133 的落差（`ch08.out` 第 7 节），零伤害的窄补丁被采用后也会占掉额度。
- **分辨率粗。**在不分层的独立同分布拆分下，一个 P0 水平、完全没过拟合的程序，自己就有 0.260 的概率超限（两项落差的标准差分别约 0.095 与 0.089；精确枚举见 `ch08.out` R12 节，`sim/a2/s5_gap.out` 的模拟值是 0.261）。在分层拆分下，它实际只拦得住粗大的过拟合：可见集上多出 $\ge11$ 个在检查集不成立的 TP（$+11$ 时召回落差 0.1013，$+10$ 时 0.0909），或去掉 $\ge4$ 个只在可见集成立的 FP（去 4 个时精确率落差 0.1086，去 3 个时 0.0866）。

另外，代码里 `--max-gap` 没有默认值，不传就不做落差检查（[judge.py:437-438](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)、:469）；0.10 是规范示例里的值。

---

## 4　陷阱诊所

### 陷阱 1：“只回答通过 / 不通过，不会泄漏”

**直觉说法。**Agent 没看过任何一个检查集标签，也没看过任何计数，只拿到布尔量；布尔量里没有案例信息，检查集就还是盲的。

**为什么听起来对。**每个布尔量确实不指向任何案例；而且直觉上，“泄漏”意味着某个数字被看见了。

**数字反例。**小世界 A：12 个随机分类器、每个只得到 1 比特，最终分类器在 224 例上的准确率 0.572，在 44 例上 0.658，真实准确率都是 0.5；在 $n=4$、$k=3$ 的微型版里，期望虚高到 0.7681。泄漏不在单个答案里，而在“答案决定了下一步做什么”这条链上：保留还是取反，这 1 比特已经和留出集上每个案例的标签相关了。

**正确做法。**按比特记账，不按“看没看数字”记账。`--verdict-only` 视图每问最多 4.32 比特，12 问 51.9 比特；把视图压到真正需要的那个布尔量（采用与否），$b$ 才等于 $Q$。并且承认：即使 $b=12$，44 个正例上的最坏情形界也有 $\pm0.369$。

### 陷阱 2：“盲测通过，就证明它泛化了”

**直觉说法。**候选在 Agent 没见过的 224 例上过了三条件，这就是泛化证据；连续采用的冠军在检查集上的成绩就是它的真实水平。

**为什么听起来对。**检查集确实是 Agent 没见过的，“没见过的数据上表现好”正是泛化的定义；工程上的单元测试也是这样读的。

**数字反例。**三条。① 一个明显有害的候选（期望 +4 TP、真实边际精确率 50%）以 0.216 的概率通过代价检查；纯噪声分支以 0.367 的概率平局通过。② 只在正例上触发、发生率 1.5% 的稀有机制，在 44 个正例上零命中的概率是 0.514，零命中时平局通过，门禁对它既不拦也不证。③ 3 个好候选混 9 个垃圾、通过即采用，冠军真实代价 37.30（每 224 例）比起点 35.23 更差，检查集上却显示 30.56。

**正确做法。**“通过”读作“没有被这 224 例否定”，它是一个不劣筛查的结果，不是泛化证明。报告里写明检查集回答过几个问题、几个完整答案被看过（`queries.blind`、`shown_in_full`），并注明是筛选之后的估计。要一个无偏的交付数字，留一份封存人口，交付时只问一次。

### 陷阱 3：“同一个问题换个参数再问，不算新查询”

**直觉说法。**候选、父版、比较方式都没变，检查集上的计数也没变，只是换了一个判断阈值；同一份答案换个角度看，不该算新查询。

**为什么听起来对。**从存储的角度看确实是同一条记录；源码和规范也是这样设计的：问题身份里没有 `--max-gap`，重问不扣次数。

**数字反例。**小世界 B：V8 的落差布尔量，换 $G$ 重问 13 次就读出精确分数 29/1323，结合可见集上的 41/49 推出检查集精确率恰为 22/27，相容的 (TP, FP) 只剩 (22, 5) 和 (44, 10)。每个付费问题的比特上界因此从 4.32 涨到约 15.6，12 问的记录从 51.9 比特涨到约 187 比特，44 例上的界变得空泛。

**正确做法。**任何影响答案的参数都必须进入问题身份，或者在初始化时固定。对 `judge` 而言：$g$ 在 `init` 时写死，或者纳入身份，并且对每次不同参数的查看记账计次。同一份存档答案原样返回不增加比特；同一份存档数据换一个函数再算，就是新问题。

顺带一句：给答案加噪（Thresholdout 那一路）在这个样本量上没有可用的保证，不要把“借鉴 Thresholdout”写成保证；能写成保证的只有比特数。

---

## 5　回到引擎

**主路径**是 [ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 步骤六：`choose` 选中、再过 `judge blind … --fixed --max-gap g --verdict-only` 的三条件，通过即采用；交付时看一次冠军相对起点父版的完整答案，有封存人口时问它一次。**主路径之外已经存在的专项工具**有 `gate`、`hypothesis`，以及 `placebo`、`saturate --folds`、`headroom`、`reproduce` 等；与本章直接相关的是前两个，它们实现了“先定族、再看数据”，但目前不在逐次采用的流程里。主路径与专项工具分开写在表中。

| 本章概念 | 引擎机制（文件:行号） | 可拉的杠杆 |
|---|---|---|
| 每问的比特上界 $\log_2 20=4.32$ | `--verdict-only` 视图字段 `_VERDICT_VIEW`（[judge.py:72-74](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），`verdict_view`（[judge.py:284-295](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；五值结论 `frontier_verdict`（[objective.py:338-363](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)） | 宿主只把“采用 / 不采用”1 比特交给 Agent，$b$ 降到 $Q$ |
| 同一确定性答案不增比特；新函数要计入 $b$ | 问题身份与存档返回 `_answer`（[judge.py:321-336](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；落差即时重算（[judge.py:310-311](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)） | 把 $g$ 绑进身份或在 init 固定；对重问计数 |
| 提问上限 $Q$ | `initialize(..., queries=20)`（[judge.py:88](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），命令行默认 20（[judge.py:423](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)），取值 1–1000（:93-94）；实验声明 12 | `judge init --queries N` 由 Agent 之外的一方运行（[ITERATION_DESIGN.md:796](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)） |
| 记账是事实而非承诺 | 每个答案先写进 `STATE/ledger.jsonl` 再显示（[judge.py:398-400](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；完整答案始终落盘，`--verdict-only` 只是视图（[judge.py:22-28](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；`status` 报 `shown_in_full`（[judge.py:143-150](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)） | 隔离靠宿主的文件权限：状态目录放在 Agent 读不到的地方（[judge.py:30-32](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)） |
| 落差：单侧、水平差 | `gap_block` / `exact_gaps` / `gap_check`（[judge.py:225-277](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；`--max-gap` 无默认值（:437-438） | $g$ 是声明；分辨率按 [ITERATION_DESIGN.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md) §8.4 估算并写进报告 |
| 代价检查（不劣筛查，平局通过） | `cost_check`：`Decimal(cost_delta) <= 0`（[judge.py:280-281](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)）；`cost_delta` 按全分母代价求和（[objective.py:407-408](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)），缺材料负例按 $w_{FP}$（[objective.py:115-119](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)） | 平局规则（$\le$ 改 $<$）；或对 `changed=0`（[objective.py:384-385](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）单独判“无证据” |
| 配对比较与分辨率 | `paired` 配对组自助法（[objective.py:371-423](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)）；`sign_test_one_sided_p` 已算出但结论不用它（:412）；`min_unopposed_fixes`（[objective.py:304-320](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)） | 读报告时把 EXPANDS 与“显著”分开；需要精确检验时看 `sign_test_one_sided_p` |
| 无偏的交付数字 | 封存人口（[ITERATION.md:109](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；`sealed` 只能问一次（[judge.py:340-341](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/judge.py)） | 正负例各 $\ge30$ 时分出；交付时问一次，结果照实写 |
| 主路径之外：先定族再检验 | `gate`：默认 $M=7$ 次检验账本、$\alpha/M$、999 次置换、5 折、折外收益 $\ge3$（[targeted-repair.md:365](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）；`p_value<=alpha/M` 且 `gain_cv>=min_cv_gain` 才 PASS（:385）；它明确“不重放外部 Agent 看标签后产生或修改候选的过程”（:399） | 稀有机制或阈值族在扩量数据上做一次有族错误控制的检验 |
| 主路径之外：预登记与可证伪 | `hypothesis register / settle / ledger`（[targeted-repair.md:735-800](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）：登记带 `seal`，登记后改声明或程序即拒绝兑现（:780）；`refuted_if` 写可证伪条件（:756、:769） | 平局或零命中的候选先登记守卫与预期，再用登记之后取得的读数兑现 |

**这套机制目前与理论不一致、或尚未解决的地方**（第 1、3、4、6 条与[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 2.9 节缺陷表对应，其余逐条给出处）：

1. **免费通道（报告 02 的 2.5 节命题 2.3）。**`--max-gap` 不在问题身份里，换值重问不计次、不写账本、额度用尽后仍可问（3.7 节五条行号）。最坏情形下每个付费问题的比特上界从 4.32 涨到约 15.6。
2. **没有失败次数预算（报告 02 的 2.6 节；报告 01 第 4 节 C 线）。**SparseValidate 式的“失败次数预算”在实现里不存在；12 问只有总数上限，没有对哪一种回答计数，也没有任何加噪、$\alpha$ 分配或 FDR 控制。协议与架构文档的“借鉴 Thresholdout”应读作借鉴思想（报告 01 第 8 节更正表第 6 条）。
3. **初始化可被 Agent 自行重置（缺陷表“查询上限默认 20”一行）。**查询上限只在单个状态目录内有效：`initialize` 只要求一个新目录（`new_directory` 以 `exist_ok=False` 建目录，[operating_frontier.py:409-412](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/operating_frontier.py)），Agent 自己再运行一次 `judge init` 就得到一份新额度。规范要求由 Agent 之外的一方初始化（[ITERATION_DESIGN.md:796](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)），代码不强制。
4. **自助样本数过小时 `CONTRACTS` 静默关闭（缺陷表“自助重采样次数小于 50”一行）。**`_percentiles` 在样本少于 50 个时返回 `None`（[objective.py:245-248](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py)），区间缺失时方向记为 0，任务文件里 `resamples < 50` 时结论永远不会是 `CONTRACTS`。
5. **百分位自助法在不一致对很少时偏宽松（`sim/lit4_q3_mcnemar_power.out`）。**4 改对 0 改错就判“可靠上升”（本章脚本 40 次摆放中 39 次 EXPANDS），而精确符号检验双侧需 6:0。
6. **平局放行（报告 02 的 2.4 节窄补丁；缺陷表“平局通过”一行）。**只在可见集上生效、在检查集上不触发的补丁必然以平局通过（直到可见集上 $\ge11$ 个 TP 才被落差拦），并占用落差额度。

---

## 6　练习与完整解答

### L1（概念直觉）

**题目。**用自己的话解释：一个从没见过检查集标签的 Agent，是通过什么渠道把检查集的信息带进最终程序的？“每次只推进一个独立机制”这条纪律削弱了哪一环？

**解答。**信息从检查集流到最终程序，要经过一条链：检查集 → `judge` 的输出 → Agent 的状态 → 下一步的动作 → 最终程序。具体有四个渠道。

1. **采用渠道。**冠军是“检查集说了行”的那些候选累积起来的。哪一个候选成为冠军，本身就是检查集的函数。这是小世界 A 里“保留还是取反”的工程版本：即使 Agent 什么都不看，只要“行就采用、不行就丢弃”，最终程序就带着检查集的信息。3.6 节的累计效应（冠军真实代价 37.30、检查集上显示 30.56）就从这里来。
2. **提案渠道。**Agent 写下一个候选时知道之前所有答案。“上次的 TRADEOFF 被拒了，这次少加两个误报”这样的调整，让下一次提案贴向检查集。这是分岔小径的工程形态：数据不同，Agent 就会写出不同的候选。
3. **侧信道。**换 `--max-gap` 重问（小世界 B）把一个布尔量变成精确分数；去掉 `--verdict-only` 重问会看到完整答案（账本会记一条 `reveal`，属于“有据可查”的泄漏）。
4. **宿主层面的旁路。**完整答案始终写在 `STATE/ledger.jsonl` 里，隔离靠文件权限；Agent 自己 `judge init` 就能重置额度。

“每次只推进一个独立机制”削弱的是第 2 个渠道，也部分削弱第 1 个渠道的分辨度。每次送审的候选只比冠军多一个机制，它与冠军只在少数案例上判法不同，答案只依赖这几个不一致的案例；Agent 也无法把多个小改动打包、让降误报省下的代价掩盖新分支的净损失（[ITERATION.md:305](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。用 3.3 节的语言，它让候选彼此相似，有效查询数变小（Mania 等的相似性论证）。它**不**削弱第 3、4 个渠道，也不改变“通过即采用”的选择乐观：那要靠固定 $g$、外部初始化和封存人口。

### L2（计算推导）

**题目。**(a) 把查询上限从 12 改成 6 与 20，按每问 $\log_2 20$ 比特重算 224 例与 44 个正例两种样本量下的记录长度界（$\delta=0.05$）。(b) 某候选在可见集上是 45 / 9 / 51，Agent 用二分读出 $\max(\text{精确率落差},\text{召回落差})=1/30$，且知道是精确率那一项更大。列出检查集上全部相容的 (TP, FP)；再用“代价检查通过”这一比特进一步缩小（冠军为 P0 的 18 / 4）。全部用脚本枚举核对。

**解答 (a)。**每问 $\log_2 20=4.3219$ 比特。

- $Q=6$：$b=6\times4.3219=25.93$；$b\ln2=17.97$；加 $\ln(2/0.05)=\ln40=3.689$ 得 21.66。224 例：$21.66/448=0.04835$，开方 $\pm0.220$。44 例：$21.66/88=0.2462$，开方 $\pm0.496$。
- $Q=12$（对照）：$b=51.86$，$\pm0.297$ / $\pm0.671$。
- $Q=20$（代码默认值）：$b=86.44$；$b\ln2=59.91$；加 3.689 得 63.60。224 例：$63.60/448=0.1420$，开方 $\pm0.377$。44 例：$63.60/88=0.7228$，开方 $\pm0.850$。

（`ch08.out` 第 3 节，与 `sim/main/toys_extra.out` CH8 段一致。）把上限从 12 降到 6，224 例上的界从 0.297 收到 0.220，代价是可采用的次数减半；用代码默认的 20 次，44 个正例上的界已近 0.85，召回口径几乎没有任何最坏情形保证。界大致随 $\sqrt{b}$ 增长，减少提问次数和压缩每问的比特数都是线性地省比特：$Q$ 减半省一半比特；每问从 4.32 比特压到 1 比特省 77%，12 问的界从 0.297 降到 0.164，而且不减少可采用的次数。所以先压视图，再谈减次数。

**解答 (b)。**逐步算（`ch08.out` 第 8 节逐项枚举）。

1. 可见集精确率 $45/54=5/6$，召回 $45/96=15/32$。
2. 精确率落差最大且等于 $1/30$，所以检查集精确率 $=5/6-1/30=4/5$。（顺带核对：若是召回落差最大，检查集 TP $=44\times(15/32-1/30)=19.158$，不是整数。Agent 即使没被告知，也能自己排除这种情形。）
3. 精确率恰为 4/5 且 $\mathrm{TP}\le44$ 的组合是 $(4j,j)$，$j=1,\dots,11$：(4,1), (8,2), …, (44,11)，共 11 组。
4. “精确率那一项更大”还要求召回落差不超过 1/30：$15/32-\mathrm{TP}/44\le1/30$，即 $\mathrm{TP}\ge44\times209/480=19.158$，$\mathrm{TP}\ge20$，$j\ge5$。剩 7 组：(20,5), (24,6), (28,7), (32,8), (36,9), (40,10), (44,11)。它们的召回落差依次是 5/352、−27/352、…、−17/32，都不超过 1/30。
5. 代价检查。冠军 P0 在检查集上 $L=2\cdot4+26=34$；候选 $L=2j+(44-4j)=44-2j$。通过当且仅当 $44-2j\le34$，即 $j\ge5$。7 组全部通过，各组检查集代价为 34、32、30、28、26、24、22；其中 (20,5) 恰是平局 $L=34$。

所以这一比特**一组也没有删掉**。原因是第 4 步的召回约束 $j\ge5$ 和代价约束 $j\ge5$ 恰好是同一个条件：在已知前三步的前提下，代价比特已被确定，携带 0 比特新信息。换个顺序看：如果 Agent 先只用“检查集精确率恰为 4/5”这一条，11 组会被代价比特削到同样的 7 组；也就是说，召回约束与代价比特携带的是同一份信息。教训有两条：定理 1 的 $b$ 是上界，实际泄漏是给定已知信息之后的条件信息量；同一份信息可以从两个渠道各来一次，记账时不能简单相加，也不能因为某一比特“没删掉任何东西”就认为通道无害。更要紧的是，Agent 现在知道检查集精确率**恰好**踩在 0.80 线上。[ITERATION_DESIGN.md:434](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md) 担心的正是这种局面：Agent 看到精确率只比门槛高出一点，下一次提案就会去调那几个案例。该候选的落差共有 4787 种可能取值（12.22 比特），以 (20,5) 为真值时脚本用 `gap_check` 二分 12 次读出 1/30。

### L3（真实架构决策）

**题目。**下一轮实验你可以重新设计盲测环节（检查集仍是 224 例）。在以下选项中做选择并给出数字依据：(a) 保持现状；(b) 把 $g$ 固定进身份并把平局改为不通过；(c) 代价检查放宽 1 个单位；(d) 合并可见集证据（折半计入）；(e) 改用单侧符号检验。用下面的替代门禁表说明每个选项在“放过坏的”与“拦住好的”之间的取舍，并说明封存人口应留多大、何时问。

**依据的数据。**替代门禁表（期望 +4 TP、Agent 从 5 个候选里挑可见集上最好的送审，真实边际精确率 0.50 / 0.667 / 0.80 / 0.90 时的通过率，都是精确值）。检查集一侧的读数与可见集上的挑选相互独立，所以 (d) 以外各行与 3.5 节命题 3 的表是同一个量，按同一种办法精确求和；(d) 行要用被挑中候选的可见集成绩，对“5 个里最好者”的分布精确枚举（`ch08.out` 第 9 节；`sim/main/s1_judge_gate.out` 第 4 节的 30 万次模拟与之相差不超过 0.003）：

| 门禁 | 0.50（有害） | 0.667（保本） | 0.80（好） | 0.90 | 好 − 坏 |
|---|---|---|---|---|---|
| (a) 现行 $\Delta L\le0$ | 0.216 | 0.583 | 0.829 | 0.944 | 0.613 |
| (b) 严格 $\Delta L<0$（平局不通过） | 0.148 | 0.464 | 0.726 | 0.881 | 0.578 |
| (c) 容差 $\Delta L\le1$ | 0.296 | 0.691 | 0.900 | 0.976 | 0.604 |
| (d) 合并可见集（折半） | 0.241 | 0.689 | 0.931 | 0.990 | 0.689 |
| 参照：按 3.6:1 计价 | 0.065 | 0.302 | 0.589 | 0.810 | 0.524 |
| (e) 单侧符号检验 $\alpha=0.05$ | 0.016 | 0.079 | 0.173 | 0.265 | 0.157 |

**把通过率换成真实代价。**在这个模型里，一个被采用的好候选（+4 TP @ 80%，期望 +1 FP）真实 $\Delta L=2\cdot1-4=-2$，一个被采用的坏候选（+4 TP @ 50%，期望 +4 FP）真实 $\Delta L=+4$（每 224 例口径）。设送审候选里真改进占比为 $\phi$，每送审一个候选的期望真实 $\Delta L=\phi\cdot p_{\text{好}}\cdot(-2)+(1-\phi)\cdot p_{\text{坏}}\cdot4$。$\phi$ 是假设值，仓库没有实测，下表按 0.25 / 0.5 / 0.75 三档扫描（`ch08.out` 第 9 节）：

| 门禁 | $\phi=0.25$ | $\phi=0.5$ | $\phi=0.75$ | 保本所需 $\phi$ |
|---|---|---|---|---|
| (a) 现行 | +0.234 | −0.397 | −1.027 | > 0.343 |
| (b) 严格 | +0.082 | −0.430 | −0.941 | > 0.290 |
| (c) 容差 | +0.438 | −0.308 | −1.054 | > 0.397 |
| (d) 合并可见集 | +0.258 | −0.448 | −1.155 | > 0.341 |
| 参照：3.6:1 计价 | −0.100 | −0.459 | −0.818 | > 0.180 |
| (e) 符号检验 | −0.039 | −0.141 | −0.243 | > 0.154 |

(a) 与 (b) 的期望代价在 $\phi=0.569$ 处相等，低于它时 (b) 更优。仿照报告 02 的 2.4 节的“3 好 9 坏”配比（这里好、坏候选取上表 0.80 与 0.50 两列，与那里的具体候选不同）：现行门禁期望采用 2.49 个好的、1.94 个坏的，9 个坏的里至少采用一个的概率 0.888，朴素累加的真实 $\Delta L$ 为 +2.80；严格门禁期望采用 2.18 个好的、1.34 个坏的，至少采用一个坏的概率 0.764，$\Delta L$ 为 +0.98。（朴素累加忽略了采用顺序与落差额度的相互作用，只用来比方向；完整模拟见报告 02 的 2.4 节。）

**决策：选 (b)，并补两件配套的事。**依据三条结论：定理 1（比特才是泄漏的度量，任何能换值重问的参数都在加 $b$）；命题 3（代价检查是一条运行特征曲线，平局规则决定曲线在“无证据”处的高度）；3.6 节的选择乐观（检查集筛过之后不能再给出无偏数字）。

1. **固定 $g$ 是纯收益。**它不改变任何一次付费提问的通过率（上表各列与它无关），却把每问的比特上界从约 15.6 降回 4.32，12 问的记录从约 187 比特降回 51.9 比特（3.3 节表）。在代码修改之前，宿主可以用一层包装：Agent 能调用的入口只接受初始化时写定的那个 $g$，状态目录由第三方持有。
2. **平局改为不通过，换来对坏候选的更强拦截。**有害候选的通过率从 0.216 降到 0.148，纯噪声分支从 0.367 降到 0（3.5 节命题 3 的表），只在可见集生效的零误报补丁也不再白白通过、占用落差额度。代价是好候选的通过率从 0.829 降到 0.726。真改进占比 $\phi$ 低于 0.569 时这笔交换划算。仓库没有提供 $\phi$ 的实测值；考虑到 V7a–V7d 的正式冠军全部停在 P0、零提示的 V8 才第一次打破平台期，下一轮按“好候选不占多数”设计更稳妥。
3. **给稀有机制留一条正门。**严格之后，零命中（概率 0.514）的稀有机制必然以“平局不通过”被拒。它不该靠检查集平局混过，而应走主路径之外已有的工具：先用 `hypothesis register` 登记守卫、范围与 `refuted_if`，再用载体存在性守卫一次补齐的扩量读数兑现（[ITERATION.md:288](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；[targeted-repair.md:735-800](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）。[报告 04](../part-a-research-and-evaluation/04-next-gen-roadmap-and-research-opportunities.md) 的 1.2 节给了一条更温和的修法：只在 `changed=0`（检查集上没有一例输出变化）时回 `NO_EVIDENCE`，它不算通过，也不算拒绝，采用与否由登记之后才测的可见侧证据决定；本题的 (b) 更严，连有输出变化的真平局（例如 +2 TP、+1 FP）也一并拒掉。两条路都不让零证据的候选靠平局混过。

**反方案为什么不选。**(c) 让坏候选更容易过（0.216 → 0.296），好候选只多过 0.071；保本所需的 $\phi$ 升到 0.397，在 $\phi=0.25$ 时期望代价是所有选项里最差的（+0.438）。(d) 的“好 − 坏”差最大（0.689），但它合并的是 Agent 提案时看过、并在上面挑选过的可见集证据。`s1_judge_gate` 的模型只计入了“从 5 个里挑”的选择，没有计入窄补丁：窄补丁在可见集上的改对数本身就是挑出来的，直接并入会把选择造成的虚高当成证据（报告 02 的 2.3 节末段）。只有“提案冻结之后才测、没参与提案”的扩量数据可以这样合并；仓库没有提供这类数据的规模和划分，所以 (d) 留作有了这类数据之后的升级。(e) 在 $\phi=0.5$ 时每个候选只省 0.141 个代价单位，因为它把 83% 的真实 +4 改进挡在门外（0.80 一列只有 0.173），程序会停在本可以更好的地方，这正是 [ITERATION_DESIGN.md:448](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md) 拒绝显著性门槛的理由。按 3.6:1 计价的参照列在 $\phi=0.25$ 时期望代价为负，但它拒掉 41% 的好候选，并且计价本身是[第 9 章](vol4-ch09-constrained-optimization-and-pareto-duality.md)要讨论的问题，不在本题选项内。

**封存人口留多大、何时问。**规范要求封存人口正负例各不少于 30 个（[ITERATION.md:109](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。检查集只有 44 个正例，不可能从中再切出一份 30 个正例的封存人口而让检查集仍有 30 个正例，所以封存人口只能从可见集里切。按 1/3 分层切，得到 32 正 / 118 负的封存人口，可见集剩 64 正 / 236 负（`ch08.out` 第 9 节）。它的分辨率很粗：一个正例 3.125 个召回点，16/32 的 95% 区间是 $[0.319,0.681]$，只问一次的 Hoeffding 半宽在 32 个正例上是 $\pm0.240$。它的价值在于**无偏**，不在于精细：它是交付里唯一一份没被筛选用过的估计。代价是可见集的正例从 96 降到 64，可见集上的选择乐观会变大。还有一处要写明：如果这 450 例已经被前几轮实验的 Agent 看过，从中切出的封存人口只对本轮 Agent 是新的，对整个研发过程并不是；仓库没有提供未被任何一轮看过的额外案例。

何时问：在冠军最终确定、所有采用都结束之后，交付时用 `judge sealed STATE 冠军 --parent 起点父版 --fixed` 问恰好一次，不加 `--verdict-only`，结果照实写，和检查集上的成绩差得多时两份并列（[ITERATION_DESIGN.md:651](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)）。它不是又一道采用关卡。

**要跑的最小实验与判读标准。**
- 零调用：由第三方读取上一轮 `judge` 账本里每次采用的完整答案，统计 `cost_delta = 0` 的采用有几次、`changed = 0` 的有几次。若为 0，说明 (b) 不会改写上一轮的任何采用决定；若不为 0，逐个说明被改写的是哪类候选。就最终结果看，V8 相对 P0 是 $\Delta L=-2$，严格规则下也通过；中间每一步采用是否出现过平局，仓库没有提供。
- 下一轮：初始化时由第三方写定 $g$、$Q$ 与严格平局规则，Agent 只拿 1 比特采用结论。交付时问一次封存人口。判读：封存人口上冠军相对 P0 的 $\Delta L\le0$，说明这一轮的采用链没有把代价做坏；$\Delta L>0$，说明检查集在这一轮被用旧了，交付报告应以封存人口的数字为准，检查集数字标为“筛选之后的估计”。

---

## 本章小结 · 下一章

- 盲测的货币是**比特**，不是“看没看数字”。只回“行 / 不行”也会泄漏：12 个 1 比特的答案在 224 例上造出 7 个点、在 44 例上造出 16 个点的虚高，而且这个量级接近记录长度界的一半，界是紧的。
- 记录长度界 $\sqrt{(b\ln2+\ln(2/\delta))/(2n)}$ 把引擎能拉的杠杆写成了一个数：每问的视图字段数、提问上限 $Q$、任何能换值重问的参数。`--max-gap` 不进问题身份，使每问的比特上界从 4.32 涨到约 15.6；修法是把 $g$ 固定并对重问计数。
- 在 44 个正例上，即使完全不自适应，召回也只有 $\pm0.15$ 到 $\pm0.27$ 的分辨率；Thresholdout、Ladder 的常数在这个规模上都给不出保证，它们的价值在设计思想。
- `judge` 的三条件里，`CONTRACTS` 在父版精确率高于 2/3 时冗余；真正干活的是代价检查（平局通过）和落差。代价检查是一个不劣筛查：好候选过八成，保本过一半多，有害的过两到三成，功效离只用检查集的信息极限约差 5 个百分点；显著性检验在这个规模上几乎没有功效。
- 连续“通过即采用”之后，冠军在检查集上的成绩是乐观的；无偏的交付数字只能来自交付时只问一次的封存人口。

本章一直把“代价不比冠军差”当作采用的标准，而这个“代价”是 2:1 的加权和。可本书的目标是精确率、召回双 80%，代价最低的路径与达标的路径并不总是同一条：[第 9 章](vol4-ch09-constrained-optimization-and-pareto-duality.md)回答双 80% 为什么不能换成一个加权分数，以及 2:1 的汇率与达标所需的汇率差在哪里。

---

## 参考文献

**对着原文核对了本章引用的定理与常数**

- Dwork, Feldman, Hardt, Pitassi, Reingold & Roth. Generalization in Adaptive Data Analysis and Holdout Reuse. NIPS 2015. arXiv 1506.02629。本章用到定理 9（描述长度）、Lemma 23–24 与定理 25（Thresholdout 的隐私参数与样本量）、定理 27（SparseValidate）和图 1（Thresholdout 的伪代码）。

**经 Crossref 接口核对题名、刊名、卷期页码**

- Clopper & Pearson. The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika* 26(4):404–413, 1934.
- Dwork, Feldman, Hardt, Pitassi, Reingold & Roth. Preserving Statistical Validity in Adaptive Data Analysis. STOC 2015, pp. 117–126. arXiv 1411.2664.
- Dwork, Feldman, Hardt, Pitassi, Reingold & Roth. The reusable holdout: Preserving validity in adaptive data analysis. *Science* 349(6248):636–638, 2015.
- Freedman. A Note on Screening Regression Equations. *The American Statistician* 37(2):152–155, 1983.
- Gelman & Loken. The Statistical Crisis in Science. *American Scientist* 102(6):460, 2014.
- Hoeffding. Probability Inequalities for Sums of Bounded Random Variables. *Journal of the American Statistical Association* 58(301):13–30, 1963.
- McNemar. Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. *Psychometrika* 12(2):153–157, 1947.
- Russo & Zou. How Much Does Your Data Exploration Overfit? Controlling Bias via Information Usage. *IEEE Transactions on Information Theory* 66(1):302–323, 2020. arXiv 1511.05219.

**经 arXiv 接口核对题名与作者，经 OpenAlex 接口核对会议出处**

- Blum & Hardt. The Ladder: A Reliable Leaderboard for Machine Learning Competitions. ICML 2015. arXiv 1502.04585.
- Feldman, Frostig & Hardt. The advantages of multiple classes for reducing overfitting from test set reuse. ICML 2019. arXiv 1905.10360.
- Mania, Miller, Schmidt, Hardt & Recht. Model Similarity Mitigates Test Set Overuse. NeurIPS 2019. arXiv 1905.12580.
- Recht, Roelofs, Schmidt & Shankar. Do ImageNet Classifiers Generalize to ImageNet? ICML 2019. arXiv 1902.10811.
- Roelofs, Shankar, Recht, Fridovich-Keil, Hardt, Miller & Schmidt. A Meta-Analysis of Overfitting in Machine Learning. NeurIPS 2019, vol. 32, pp. 9175–9185（无 arXiv 条目，题名、作者与出处均经 OpenAlex 核对）。
- Zrnic & Hardt. Natural Analysts in Adaptive Data Analysis. ICML 2019. arXiv 1901.11143.
