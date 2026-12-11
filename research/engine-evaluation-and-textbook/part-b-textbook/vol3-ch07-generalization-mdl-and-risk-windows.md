# 第 7 章　开发集上更好，凭什么新案例上也更好：选择乐观、描述长度与风险窗口

> **本章回答的工程问题**：从一堆候选里挑出可见集上最好的那个，它的分数虚高多少；“更短的程序更可信”这句话在 450 例上有没有定理背书；`choose` 的“风险窗口内取最小 $K$”到底是什么原则，保证什么，不保证什么。
>
> **前置**：[第 4 章](vol2-ch04-signal-detection-and-calibration.md)的小样本区间（二项分布的波动量级、一个正例对应多少个百分点）。**读完能做的不同选择**：不再把 $K$ 当泛化证书，也不再把风险窗口 $\varepsilon_w$ 当置信区间；可见集上的改进只当探索线索；检查集上的盲测是有运行特征的不劣筛查，不是证明，无偏的交付数字留给只问一次的封存人口（[第 8 章](vol3-ch08-adaptive-data-analysis-and-reusable-holdouts.md)）；遇到“只是变短了”的候选，先算清它值不值一次盲测查询。

---

## 1　工程困境：88 字节换来了什么

先交代本章用到的两批数据。**可见集**是任务文件里的 `visible` 角色，`ITERATION.md` 称它拟合人口：Agent 可以打开它的原图和标签，候选在它上面冻结重放，由 `choose` 选版。净水基准里它有 450 例，96 个正例、354 个负例。**检查集**是 `check` 角色，`ITERATION.md` 称它检查人口：224 例（44 个正例、180 个负例），Agent 不打开，只能通过 `judge` 提问；向它提一次问，本章叫一次盲测查询。

**第一件事：两次回撤。** 仓库的文献与架构文档记录了一次早期教训：把概念层的连续概率向量直接交给分类器、对带噪的末端标签自由拟合权重，训练集上的精确率和召回率都上去了，盲测却“剧烈回撤”，幅度是 17.3 个百分点（[02-literature-and-nesy-gepa.md:13](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/02-literature-and-nesy-gepa.md)）。回撤的是哪一项指标、在哪一份数据上，仓库未提供。协议与架构文档记了同一类现象的另一种形态：允许 Agent 围绕开发集的单人噪标写窄文本补丁，开发集虚高 15–20 个百分点，盲测集崩塌（[01-protocol-and-architecture.md:36](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/01-protocol-and-architecture.md)）。两次都不是有人作弊：每一步改动在开发数据上看都是改进。

**第二件事：一次“同分压缩”。** V8 是零业务提示的自治演化实验。复盘文档列出 Agent 自主探索的 9 种范式，其中一种是“复杂度同分压缩 $K: 4928 \to 4840$”（[03-iteration-experiments-postmortem.md:78](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/03-iteration-experiments-postmortem.md)）：可见集上分数不变，程序的可达描述少了 88 字节。这 88 字节换来了什么，有两种直觉。一种说“更短的程序更可信，泛化更有保证”；另一种说“可见集上逐案一样，什么都没变”。这次压缩后来是否被采用、是否花过盲测查询，仓库未提供。

**第三件事：仓库自己不肯替 $K$ 担保。** `ITERATION.md` 写得很直白：$K$“是工程上的代理量，只用于同一次选版内部比较，不是泛化保证”（[ITERATION.md:116](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；风险预算 ε 在 `hold` 下“从一到两个错判的代价起步……这个起点还没有经过实测校准”（[ITERATION.md:125](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。`choose` 的报告里也写着：结论“只对这批程序、这批案例成立，对没有参与选版的案例什么也没说”（[choose.py:445-450](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）。既然 $K$ 不是保证，`choose` 为什么还要在窗口里偏好更小的 $K$；ε 没校准过，1 和 2 这两个数又从何而来。

**第四件事：外面的人也在同一个坑里。** 一项 2026 年的预印本对一个深度研究 Agent 做 GEPA 式的提示词进化，训练集与验证集各只有 24 个任务，另留 500 个主题不相交的任务作留出集。三个随机种子上，验证集增益是 +0.202、+0.290、+0.147，留出集增益只有 +0.079、+0.130、+0.112，前者是后者的 2.6、2.2、1.3 倍。赢下的提示词里将近一半是背下来的答案，但受控消融显示这部分内容即使在它记下的原题上也不带来奖励；作者因此把落差归因于“噪声裁判下的小样本选择”，而不是记忆（Lumer 等 2026，预印本）。另一项在 MLE-bench 上研究研究型 Agent 的工作发现，最终解如果按测试分而不是验证分来选，奖牌率高 9–13 个绝对百分点（Toledo 等 2025）。两项工作量的不是同一个量：前一个是增益被高估的倍数，后一个是按验证分选版丢掉的成绩。它们指向同一件事：在几十例的验证集上挑最好的，这个动作本身就在制造乐观（[报告 01](../part-a-research-and-evaluation/01-academic-genealogy-and-frontier-2026.md) 的 4.3 节 E 线汇总了这批 2023–2026 年的实证）。

这四件事放在一起，现有直觉解释不了：每个候选单独看都是诚实测量的，计数没有错，代价没有算错，为什么“最好的那个”系统性地比它真实的样子好看；更短的程序为什么不能自动更可信；一个没校准的 ε 又在保护什么。本章要回答的问题可以压成一句话：**选出来的分数里，有多少是“选”出来的。** 它拆成三问：选择本身制造了多少虚高；描述长度能不能抵消这部分虚高；风险窗口内取最小 $K$ 这条规则，在什么意义上是对的。

---

## 2　手算小世界：四张纸就能复现的现象

本节只用算术与几个临时记号，不引入定理。每个数都可以用纸笔或计算器复现；要逐点求和的几个数（小世界 B 的大规模版本）由脚本 [`ch07.py`](../verification/sim/ch07/ch07.py) 算出，全章数字的输出在同目录的 `ch07.out` 里。

### 2.1　小世界 A：瞎猜的学生

一份 10 道判断题的试卷，一个完全瞎猜的学生每题对的概率是 1/2。他答对至少 9 道的概率：

$$
P(\ge 9)=\frac{\binom{10}{9}+\binom{10}{10}}{2^{10}}=\frac{10+1}{1024}=\frac{11}{1024}=1.07\%.
$$

一个人考到 9 分，很难用运气解释。现在让 100 个瞎猜的学生同时考，挑出分数最高的那个。他至少答对 9 道的概率是“不是所有人都低于 9 道”：

$$
1-\left(1-\frac{11}{1024}\right)^{100}=66.04\%.
$$

| 参考的学生数 | 最好者答对 ≥9 道的概率 |
|---|---|
| 1 | 1.07% |
| 10 | 10.24% |
| 100 | 66.04% |
| 1000 | 约 100%（四位小数下为 1.0000） |

再算一个期望：一个瞎猜学生的期望分是 5 道；100 个人里最好者的期望分约 8.75 道。把这位“状元”拉去考一份新卷子，他的期望分回到 5 道。两者之差 3.75 道题，也就是 37.5 个百分点，完全是“从 100 人里挑最好的”这个动作造出来的，没有一个学生真的会做题。

翻译成引擎的语言：学生是候选程序，试卷是可见集，100 个学生是 Agent 在这一轮写过、试过、调过阈值又丢掉的全部方案。虚高的大小取决于**看了多少个**，而不取决于其中有没有好的。

### 2.2　小世界 B：选择乐观到底有多大

先算一个能在纸上做完的版本。两个候选，各自在 4 个正例上测召回，真实召回都是 0.5，测量互相独立。一个候选判对的正例数服从二项分布：

| 判对 $k$ 个 | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 概率 | 1/16 | 4/16 | 6/16 | 4/16 | 1/16 |
| 累计 $F(k)$ | 1/16 | 5/16 | 11/16 | 15/16 | 1 |

挑两者中判对较多的那个，它的期望判对数用“尾和公式” $E[\max]=\sum_{k\ge1}P(\max\ge k)$，而 $P(\max\ge k)=1-F(k-1)^2$：

| $k$ | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| $P(\max\ge k)$ | $1-(1/16)^2=255/256$ | $1-(5/16)^2=231/256$ | $1-(11/16)^2=135/256$ | $1-(15/16)^2=31/256$ |

求和得 $652/256=163/64\approx2.547$ 个正例，即期望召回 $2.547/4=0.637$。真实召回是 0.5，只是“二选一”就虚高了 13.7 个百分点。

放大到真实规模。可见集有 96 个正例，起点 P0 的召回是 $38/96=0.396$。由[第 4 章](vol2-ch04-signal-detection-and-calibration.md)，一个固定候选在 96 个正例上测出的召回，标准差是

$$
\sigma=\sqrt{\frac{0.396\times0.604}{96}}=0.0499,
$$

约 5 个百分点，接近 5 个正例。设有 $m$ 个与 P0 同水平、真实召回都等于 0.396、测量噪声互相独立的“零效应”候选，在可见集上挑召回最高的那个。赢家召回的期望可以用上面的尾和公式按二项分布逐点求和，得到精确值：

| 候选数 $m$ | 最好者召回的平均虚高 | 折合正例 | 正态近似界 $\sigma\sqrt{2\ln m}$ |
|---|---|---|---|
| 10 | +7.7pp | 约 7 个 | 10.7pp |
| 50 | +11.3pp | 约 11 个 | 14.0pp |
| 200 | +13.9pp | 约 13 个 | 16.2pp |

候选数从 10 涨到 200（20 倍），虚高只从 7.7 涨到 13.9 个百分点：它随 $m$ 增长得很慢，但起步就已经是好几个正例。最后一列为什么是 $\sigma\sqrt{2\ln m}$、严格的上界是多少，见 3.1 节的引理 7.2。

上表把候选当成彼此独立，高估了现实。真实的候选都从同一个父版改出来，只在少数案例上判向不同。设每个候选只在 $D$ 个正例上与父版不同，每处改动是好是坏各半（零效应），那么候选之间比的只是这 $D$ 处的差别，噪声按 $\sqrt D$ 缩放，而不是按 96 个正例的全量波动缩放。同样逐点求和：$D=8$、$m=50$ 时最好者的召回增益平均 +6.27 个百分点，约 6 个正例；$D=8$、$m=10$ 时约 4.2 个正例；$D=4$、$m=10$ 时约 2.9 个正例。

结论：**可见集上“+2 到 +4 个 TP”的改进，与从十几个零效应候选里挑最大值的结果无法区分。** 这不是说这样的改进一定是假的，而是说单凭可见集分不出来。

### 2.3　小世界 C：两段码

换一个角度看“简单”。设想要把一批案例的参考标签发给一个知道案例内容、但不知道标签的接收者。办法是先发一个程序，接收者用它给每个案例判一遍；再补发“程序在哪几例上判错了”。第二部分分两步：先发错了几个，错误数 $k$ 只能是 $0,1,\dots,n$ 中的一个，要 $\log_2(n+1)$ 比特；再发是哪 $k$ 个，在 $\binom nk$ 种可能里指出一种，要 $\log_2\binom nk$ 比特。总码长就是

$$
\text{总码长}=\text{程序的比特数}+\log_2\binom nk+\log_2(n+1).
$$

三个程序：h0“全判无责”，描述只要 2 比特；hA 一条规则，12 比特；hB 一张近似查表，30 比特。先在 8 例上，三者分别错 3、2、0 例：

| 程序 | 程序比特 | $\log_2\binom{8}{k}$ | $\log_2 9$ | 总码长 |
|---|---|---|---|---|
| h0（错 3） | 2 | $\log_2 56=5.807$ | 3.170 | **10.98** |
| hA（错 2） | 12 | $\log_2 28=4.807$ | 3.170 | 19.98 |
| hB（错 0） | 30 | $\log_2 1=0$ | 3.170 | 33.17 |

再把数据放大十倍到 80 例，三者的错误率不变，分别错 30、20、0 例：

| 程序 | 程序比特 | $\log_2\binom{80}{k}$ | $\log_2 81$ | 总码长 |
|---|---|---|---|---|
| h0（错 30） | 2 | 72.910 | 6.340 | 81.25 |
| hA（错 20） | 12 | 61.617 | 6.340 | 79.96 |
| hB（错 0） | 30 | 0 | 6.340 | **36.34** |

8 例时，hB 用 30 比特描述自己，却只省下几个比特的错误清单，最划算的是什么都不做的 h0。80 例时，同一张 30 比特的表要解释的案例多了十倍，错误清单的成本涨得比程序成本快得多，hB 反而最短。hA 在 80 例上只比 h0 短 1.29 比特，几乎持平。

这个小世界只说明一件事：**复杂度的“价格”要拿它解释了多少案例来衡量，单看字节数没有意义。** 同一个复杂程序，数据多十倍才“配得上”。

### 2.4　小世界 D：风险窗口

最后，把 `choose` 的最后两步亲手走一遍。四个候选同处一个选择范围（例如都没过双 80% 门槛，状态 `GOAL_NOT_MET`），任务代价 $L=2\mathrm{FP}+\mathrm{FN}$，复杂度 $K$ 以字节计：

| 候选 | $L$ | $K$（字节） |
|---|---|---|
| Pa | 30 | 4900 |
| Pb | 31 | 4700 |
| Pc | 33 | 4500 |
| Pd | 29 | 5200 |

规则只有两步：第一步圈窗口，范围内最低的代价 $L_{\min}=29$（Pd），窗口是所有 $L\le L_{\min}+\varepsilon_w$ 的候选；第二步在窗口里取 $K$ 最小的。

| $\varepsilon_w$ | 窗口条件 | 窗口内 | 取 $K$ 最小 |
|---|---|---|---|
| 0 | $L\le29$ | Pd | **Pd**（5200） |
| 1 | $L\le30$ | Pa、Pd | **Pa**（4900） |
| 2 | $L\le31$ | Pa、Pb、Pd | **Pb**（4700） |
| 3 | $L\le32$ | Pa、Pb、Pd | **Pb**（4700） |
| 4 | $L\le33$ | Pa、Pb、Pc、Pd | **Pc**（4500） |

这张表直接用仓库的 `choose.select` 跑过一遍，结果逐行一致。读法：$\varepsilon_w$ 是“为了更小的程序，最多愿意让出多少代价”。$\varepsilon_w=4$ 时，选中的 Pc 比 Pd 多付 4 个代价单位（相当于 2 个误报或 4 个漏判），换来小 700 字节。

小世界 C 说，这 700 字节值不值，取决于 $n$；小世界 B 说，这 4 个代价单位本身可能只是噪声。下一节要把这两句话变成可以计算的命题。

### 2.5　四个小世界合起来说了什么

A 和 B 说：只要是“在同一份数据上挑最好的”，赢家的分数就系统性偏高，偏高量随候选数缓慢增长，起步就是几个正例。C 说：简单与否要拿“解释了多少案例”来定价。D 说：`choose` 并没有给简单定价，它只是先划一条代价线，再在线内挑最短。三件事分别对应下一节的赢家诅咒、Occam 界和约束式描述长度。

---

## 3　形式化：从小世界长出来的三条命题、一条引理与两条定理

### 3.1　真实风险、经验风险与赢家诅咒

**符号登记。** 案例 $(x,y)$ 从一个固定但未知的分布中独立抽取。一份完整程序 $h$ 在案例上的单例代价记作 $c_h(x,y)$：只看对错时取 0 或 1；按引擎的 2:1 口径时，误报、无可用输出的负例记 2，漏判（含无可用输出的正例）记 1，取值在 $\{0,1,2\}$。

- **真实风险**（true risk）$R(h)=E[c_h(x,y)]$：$h$ 在源源不断的新案例上的平均代价，人话是“它上线以后真正的错判水平”。量纲与单例代价相同。
- **经验风险**（empirical risk）$\hat R_S(h)=\frac1n\sum_{i=1}^n c_h(x_i,y_i)$：在一份有 $n$ 个案例的数据 $S$ 上测出来的平均代价。引擎里 $\hat R_S(h)=L(h)/n$。
- **候选集合** $\mathcal H$，有限时记 $m=|\mathcal H|$。本章的 $m$ 只指候选个数，与第 10 章的 $m_c$ 无关。
- $\hat h_S=\arg\min_{h\in\mathcal H}\hat R_S(h)$：在 $S$ 上分数最好的那个，即“赢家”。

**命题 7.1（选择乐观，selection optimism）。** 设 $\mathcal H$ 有限，其中每个程序都在看到 $S$ 之前确定；$S$ 由 $n$ 个独立同分布的案例组成，与定义真实风险 $R$ 的是同一个分布。则

$$
E_S\big[\hat R_S(\hat h_S)\big]\;\le\;\min_{h\in\mathcal H}R(h)\;\le\;E_S\big[R(\hat h_S)\big].
$$

人话：赢家在选它的那份数据上的分数，平均不会比全体候选里真实最好的那个更差，通常更好看；而赢家的真实水平，平均不会比真实最好的那个更好。中间的缺口就是**赢家诅咒**（winner's curse）。

*机制。* 每个候选在 $S$ 上的分数等于它的真实水平加一份噪声。单看一个候选，噪声有正有负，平均为零。“挑分数最好的”却专挑噪声碰巧朝有利方向偏的那个，于是赢家的分数里，噪声不再对称。

*证明。* 记 $h^\circ$ 为真实风险最小的程序，$R(h^\circ)=\min_hR(h)$。无论 $S$ 抽到什么，赢家的分数都不高于 $h^\circ$ 的分数：$\hat R_S(\hat h_S)=\min_h\hat R_S(h)\le\hat R_S(h^\circ)$。两边对 $S$ 取期望；$h^\circ$ 事先固定，$S$ 又来自定义 $R$ 的那个分布，所以右边等于 $R(h^\circ)$，这就是左半边。右半边更直接：无论 $S$ 抽到什么，$\hat h_S$ 都是 $\mathcal H$ 中的一个，$R(\hat h_S)\ge\min_hR(h)$，取期望即得。∎

左半边什么时候是严格的小于：只要有正概率出现“另一个候选在 $S$ 上的分数压过了 $h^\circ$”。候选越多、水平越接近、噪声越大，这个概率越高。

*去掉前提的反例。* 左半边用到“$S$ 与定义真实风险的是同一个分布”。去掉它，左半边可以反过来。只有一个固定程序（$m=1$），它在上线人口里的漏判率是 0.5；$S$ 却只从难例子里抽，在那里它的漏判率是 0.7。于是 $E_S[\hat R_S(\hat h_S)]=0.7>0.5=\min_hR(h)$：分数不是偏乐观，而是偏悲观。引擎里，可见集与检查集在“参考标签 × 起点父版判定”的四格内按组分层抽取（[ITERATION.md:107](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），两者是同一个池子的两份随机样本，这个前提在它们之间成立；池子本身代不代表上线人口是另一回事，仓库未提供这方面的数据。

*注：换一份数据会怎样。* 命题说的是“挑选和打分用同一份数据”时的量。换一份独立的数据 $S'$ 给赢家重新打分，$E[\hat R_{S'}(\hat h_S)]=E[R(\hat h_S)]$，乐观立即消失。小世界 A 就是数字版：100 个学生里的状元，在选他的那份卷子上期望 8.75 道，在新卷子上期望 5 道。这正是 `hold` 要分出检查集的理由。

**引理 7.2（$m$ 个噪声的最大值）。** 设 $Z_1,\dots,Z_m$ 都满足：对任意实数 $\lambda$，

$$
E\big[e^{\lambda Z_j}\big]\le e^{\lambda^2\sigma^2/2}.
$$

满足这个条件的变量称为方差代理 $\sigma^2$ 的**次高斯**（sub-Gaussian）变量，人话是“尾部不比标准差为 $\sigma$ 的正态分布更重”。这个条件已经迫使 $E[Z_j]=0$：由 Jensen 不等式 $e^{\lambda E[Z_j]}\le E[e^{\lambda Z_j}]$，得 $\lambda E[Z_j]\le\lambda^2\sigma^2/2$，对 $\lambda>0$ 和 $\lambda<0$ 分别除以 $\lambda$ 再令 $\lambda\to0$，得 $E[Z_j]\le0$ 且 $E[Z_j]\ge0$。$Z_j$ 之间可以任意相关。则

$$
E\Big[\max_{j\le m}Z_j\Big]\le\sigma\sqrt{2\ln m}.
$$

*机制。* $m$ 个噪声里总有一个碰巧偏高，所以最大值的期望为正。但次高斯变量超过 $t$ 的概率像 $e^{-t^2/(2\sigma^2)}$ 那样衰减，要让 $m$ 个里大约有一个超过 $t$，$t$ 只需涨到 $\sigma\sqrt{2\ln m}$ 附近。虚高因此只随 $\sqrt{\ln m}$ 增长，这是小世界 B 里“候选多 20 倍，虚高不到 2 倍”的来历。

*证明。* 对任意 $\lambda>0$，由 Jensen 不等式和“最大值不超过总和”：

$$
e^{\lambda E[\max_j Z_j]}\le E\big[e^{\lambda\max_j Z_j}\big]\le\sum_{j=1}^m E\big[e^{\lambda Z_j}\big]\le m\,e^{\lambda^2\sigma^2/2}.
$$

取对数得 $E[\max_j Z_j]\le\frac{\ln m}{\lambda}+\frac{\lambda\sigma^2}{2}$，令 $\lambda=\sqrt{2\ln m}/\sigma$ 即得。证明里没用到独立性，所以相关的候选也被这个上界管住，只是对相关候选它更松。∎

**一条借来的事实（Hoeffding 引理）。** 取值在 $[0,1]$ 的随机变量 $X$，减去均值后是方差代理 $1/4$ 的次高斯变量：$E[e^{\lambda(X-E X)}]\le e^{\lambda^2/8}$（Hoeffding 1963）。理由两句：$\psi(\lambda)=\ln E[e^{\lambda(X-EX)}]$ 在 $\lambda=0$ 处的值和一阶导数都是 0；它的二阶导数等于 $X$ 在“按 $e^{\lambda x}$ 重新加权”之后的分布下的方差，而取值在 $[0,1]$ 的变量方差不超过 $1/4$，由泰勒公式 $\psi(\lambda)\le\lambda^2/8$。$n$ 个这样的独立变量取平均，各自的指数矩相乘，方差代理变成 $1/(4n)$。引理 7.2 在引擎里的用法和下面两条定理，都只从这一条事实出发。

*在引擎里管什么。* 取 $Z_j=$ 候选 $j$ 的可见集召回减去真实召回。按上面的事实，96 个正例时方差代理是 $1/384$，$\sigma_H=\sqrt{1/384}=0.0510$，引理给出的上界是 10.95 / 14.27 / 16.61 个百分点（$m=10,50,200$）。小世界 B 的精确值 7.7 / 11.3 / 13.9 都在界下，界比精确值高出 20%–42%。小世界 B 表里的 $\sigma\sqrt{2\ln m}$ 一列（10.7 / 14.0 / 16.2）用的是二项分布的标准差 0.0499，不是方差代理，所以它只是这条上界的正态近似，比精确值高 17%–39%。更贴近的近似是 $\sigma$ 乘以 $m$ 个标准正态最大值的期望（7.68 / 11.23 / 13.71 个百分点）。

*去掉前提的反例。* 次高斯条件里含着“以 0 为中心”，也就是每个候选的可见集分数对它自己是无偏测量。若候选是 Agent 看着可见集的标签写出来的，这一条就不成立。极端例子：一张把 96 个可见集正例逐个记住、新案例上退回 P0 行为的查表程序，可见集召回 1.0，真实召回 0.396，虚高 60.4 个百分点；此时 $m=1$，上界给出 0。看着标签造候选造成的虚高，不能靠清点候选个数来估计。后面的 $K$、`--min-support` 和检查集，都是冲着这个缺口来的。

### 3.2　定理 7.3：有限类一致界

**定理 7.3（有限类一致界，uniform bound for a finite class）。** 设单例代价取值在 $[0,1]$；候选集合 $\mathcal H$ 有限，且在看到 $S$ 之前固定；$S$ 由 $n$ 个独立同分布的案例组成。则对任意 $\delta\in(0,1)$，以至少 $1-\delta$ 的概率，**所有** $h\in\mathcal H$ 同时满足

$$
R(h)\le\hat R_S(h)+\sqrt{\frac{\ln|\mathcal H|+\ln(1/\delta)}{2n}}.
$$

$\delta$ 是允许“出意外”的概率；根号项称为界宽，量纲同单例代价。按 2:1 代价计时单例代价在 $[0,2]$，界宽乘 2。

*机制。* 每个候选单独看，分数偏离真实水平超过 $t$ 的概率都很小，而且随 $t$ 指数下降。要让全体候选同时不偏离，只需把允许的失败概率 $\delta$ 平摊给 $|\mathcal H|$ 个候选，每个分到 $\delta/|\mathcal H|$；尾部是指数的，所以失败概率缩小 $|\mathcal H|$ 倍，界宽里只多出一个 $\ln|\mathcal H|$。“同时成立”是关键：既然所有候选的界同时成立，事后挑哪个都不破坏它，选择乐观被预先付了账。

*证明。* 第一步，单个程序。对固定的 $h$，记 $Z=R(h)-\hat R_S(h)$。由 3.1 节那条借来的事实，$Z$ 是方差代理 $1/(4n)$ 的次高斯变量。对任意 $\lambda>0$，由 Markov 不等式，

$$
P(Z\ge t)=P\big(e^{\lambda Z}\ge e^{\lambda t}\big)\le e^{-\lambda t}E\big[e^{\lambda Z}\big]\le e^{-\lambda t+\lambda^2/(8n)},
$$

取 $\lambda=4nt$，指数成为 $-4nt^2+2nt^2=-2nt^2$，即 $P(R(h)-\hat R_S(h)\ge t)\le e^{-2nt^2}$。这就是 Hoeffding 不等式（Hoeffding 1963）。第二步，**并集界**（union bound）：$|\mathcal H|$ 个程序中至少一个出意外的概率，不超过各自出意外的概率之和 $|\mathcal H|e^{-2nt^2}$。令它等于 $\delta$，解出 $t=\sqrt{(\ln|\mathcal H|+\ln(1/\delta))/(2n)}$。∎

*数字（单侧，$\delta=0.05$）：*

| 候选集合 | $\lvert\mathcal H\rvert$ | $n$ | 界宽 |
|---|---|---|---|
| 一个事先固定的程序 | 1 | 450 | 0.0577 |
| 4 个布尔事实上的全部规则表 | $2^{16}=65{,}536$ | 450 | 0.1251 |
| 5 个布尔事实上的全部规则表 | $2^{32}$ | 450 | 0.1673 |
| `probe_matrix` 的 44 个网格点 | 44 | 24（一次试读） | 0.3758 |
| 同上 | 44 | 450 | 0.0868 |

4 个布尔事实有 $2^4=16$ 种取值组合，每种组合判正或判负，共 $2^{16}$ 张规则表。候选数从 1 涨到 65,536，界宽只从 0.0577 涨到 0.1251，这是“有限、事先固定”的威力。反过来，`probe_matrix` 在 0.30–0.80 的 11 个阈值与 4 个惩罚系数上共 44 个网格点（[probe_matrix.py:20-21](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/probe_matrix.py)），只在 24 例试读上挑最好的，界宽 0.3758：按 95% 的单侧保证，挑出的那个网格点的真实错判率可能比试读读数高出 0.376，将近 38 个百分点。

*去掉前提的反例。* 前提是“$\mathcal H$ 在看数据之前固定”。用小世界 A：考完试，再宣布“我的候选集合只有状元一个人”，于是 $|\mathcal H|=1$，$n=10$、$\delta=0.05$ 时界宽 $\sqrt{\ln20/20}=0.387$。答对 9 道的状元经验错误率 0.1，定理“保证”他的真实错误率不超过 0.487，低于 0.5，这是错的。这种错误发生的概率就是“100 人中有人答对 ≥9 道”的概率 66.04%，远远超过承诺的 5%。诚实的做法是把 100 个学生都算进 $\mathcal H$：界宽 $\sqrt{(\ln100+\ln20)/20}=0.6165$，状元的上界 0.716，不小于 0.5，定理成立。只把“看起来有希望的”几个算进去，与只算状元一个人是同一个错误。

*它在引擎里管哪件事。* Agent 读过可见集的原图和标签之后才写候选（[ITERATION.md:7](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；[ITERATION_DESIGN.md:219](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)），主路径上的候选集合从来不是事先固定的，定理 7.3 管不到它。它管得到的是“固定候选族”：专项工具 `gate` 正是在一个事先给定的候选族上重做选择并做置换检验，并在 `evidence_scope` 里写明“不重放外部 Agent 看标签后产生或修改候选的过程”（[targeted-repair.md:399](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）。

### 3.3　定理 7.4：Occam 界与前缀码

程序空间不是有限的，不能直接用 $\ln|\mathcal H|$。办法是给每个程序一个码长，用码长代替“候选个数”。

**定义（前缀码，prefix code）。** 一套给程序编号的二进制码，任何一个码字都不是另一个码字的开头，接收者读到码字结尾时就知道它结束了。程序 $h$ 的码长记作 $\ell(h)$ 比特。例：0、10、110、111 四个码字互不为开头，是前缀码；0、01、1 不是，因为 0 是 01 的开头。

**克拉夫特不等式**（Kraft inequality）。前缀码的码长满足 $\sum_h 2^{-\ell(h)}\le1$。

*证明。* 把长 $\ell$ 比特的码字 $c$ 读作二进制小数 $0.c$，让它占据区间 $[0.c,\ 0.c+2^{-\ell})$；这个区间里装的正是 $[0,1)$ 中所有二进制展开以 $c$ 开头的数。两段区间若有公共点，这个点的二进制展开同时以两个码字开头，较短的码字就是较长码字的开头，与前缀码矛盾。所以各码字的区间互不相交，又都落在 $[0,1)$ 里，总长度 $\sum_c2^{-\ell(c)}$ 不超过 1。∎

上面的例子：$\tfrac12+\tfrac14+\tfrac18+\tfrac18=1$，区间恰好铺满；而 0、01、1 的 $\tfrac12+\tfrac14+\tfrac12=\tfrac54>1$，不可能是前缀码。不等式说的是：短码字是稀缺资源，给一个程序 1 比特的码字，就占掉了全部“码空间”的一半。

**定理 7.4（Occam 界）。** 设单例代价在 $[0,1]$；程序的前缀码在看到 $S$ 之前固定；$S$ 由 $n$ 个独立同分布案例组成。则以至少 $1-\delta$ 的概率，所有程序 $h$ 同时满足

$$
R(h)\le\hat R_S(h)+\sqrt{\frac{\ell(h)\ln2+\ln(1/\delta)}{2n}}.
$$

*机制。* 定理 7.3 把失败概率 $\delta$ 平摊给每个候选；程序有无穷多个时，平摊下来每份都是 0。办法是不均匀地摊：码长 $\ell$ 的程序分到 $\delta\,2^{-\ell}$，短的多拿，长的少拿，克拉夫特不等式保证总数不超支。分到的预算越少，这个程序的界就越宽，宽出来的正是 $\ell(h)\ln2$。码长在这里的身份是先验：事先愿意在哪些程序上多押一点。

*证明。* 给每个程序一份“失败预算” $\delta_h=\delta\,2^{-\ell(h)}$。对每个 $h$ 单独用定理 7.3 证明里的 Hoeffding 不等式，取 $t_h$ 使 $e^{-2nt_h^2}=\delta_h$，即 $t_h=\sqrt{\ln(1/\delta_h)/(2n)}=\sqrt{(\ell(h)\ln2+\ln(1/\delta))/(2n)}$。至少一个程序出意外的概率不超过 $\sum_h\delta_h=\delta\sum_h2^{-\ell(h)}\le\delta$，最后一步是克拉夫特不等式。∎

定理 7.3 是它的特例：$|\mathcal H|$ 个程序用等长码，每个 $\log_2|\mathcal H|$ 比特。这个“带权并集界”的思想来自 Blumer 等（1987）的 Occam 剃刀论证，教程式的整理见 Langford（2005）。

*去掉前提的反例。* 前提是“码在看数据之前固定”。仍用小世界 A，$n=10$、$\delta=0.05$。考完以后为状元量身定做一套码：状元 1 比特，其余学生用更长的码字，克拉夫特不等式照样成立。状元的界宽 $\sqrt{(\ln2+\ln20)/20}=0.4295$；若状元答对 10 道，经验错误率 0，定理“保证”真实错误率不超过 0.429，低于 0.5，这是错的。100 个学生里有人全对的概率是 $1-(1023/1024)^{100}=9.31\%$，1000 个学生时是 62.36%，都超过承诺的 5%。码给得越偏向赢家，越接近 3.2 节“只算状元一人”的 0 比特情形（66.04%）。

*它在引擎里管哪件事。* $K$ 之所以必须用固定字典，原因就在这里。`selection.lock.json` 固定 codec、字典、参数和数据角色，续跑不允许换锁；背景字典只接受版本化的通用语法字典或空字典，“不接受任意业务文本作为免费背景”（[fit-first.md:185-188](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）；代码层面，业务规则和候选载荷不能进背景字典（[fit_structure.py:98-101](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)）。如果允许把冠军的题面片段塞进字典，冠军的 $K$ 会变短，那正是“事后为赢家定码”。

*为什么 $8K$ 比特可以当前缀码长。* `fit_structure` 用锁定的参数（级别 9、`wbits=15`、固定字典）把规范描述压成一条完整的 zlib 流，$K$ 就是这条流的字节数（[fit_structure.py:109, 158-160, 172](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)）。要说明两件事。

其一，不同的描述得到不同的码字。压缩是无损的，解压能还原原文，两份不同的描述不可能压成同一条流；代码里的回环校验（[fit_structure.py:161-163](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)）是这件事的运行时护栏。

其二，没有一个码字是另一个码字的开头。zlib 流自己标明了结尾：压缩数据的最后一块带着“最后一块”的标记，解码器读完这一块的结束码，再读固定 4 字节的校验和，就停下。假如码字 $s$ 是码字 $t$ 的真前缀，解码器读 $t$ 时，在前 $|s|$ 个字节上的行为与读 $s$ 时完全一样，会在第 $|s|$ 个字节处宣布结束；可 $t$ 自己也是一条完整的流，结尾在第 $|t|$ 个字节处。同一个确定性的解码器不可能在同一份输入上停在两个地方，矛盾。脚本对“自带结尾”做了演示：用仓库锁定的参数压缩 207 份输入，在每个码字后面接上随机字节，解码器都在原处停下、还原原文，并把多出的字节原样剩下。

于是全部码字构成一套以字节为单位的前缀码。克拉夫特不等式按字节重述是 $\sum_h256^{-K(h)}\le1$，也就是 $\sum_h2^{-8K(h)}\le1$：$8K$ 比特是合法的前缀码长。

两点限定。第一，求和的对象是规范描述，不是源程序：只在命名、别名链、格式上不同的几份源程序折叠成同一份描述，共用一个码字。描述写进了从公开出口可达的全部结构、测量合同和解码器，所以在同一套运行时配置下它们的行为相同，在定理 7.4 里本来就是同一个假设；这句话里的“同一套运行时配置”有一个缺口，见 5.2 节第 4 条。第二，论证只在同一把锁（codec、级别、字典、规范化版本、zlib 实现版本）之内成立：换锁就是换码，跨锁比较 $K$ 没有意义。

### 3.4　把 $K$ 代进去

取可见集的 $n=450$、$\delta=0.05$、对错口径，把 $\ell(h)=8K$ 代入定理 7.4：

| $K$ | 码长 | 界宽 |
|---|---|---|
| 4928 字节 | 39,424 比特 | **5.511** |
| 4840 字节 | 38,720 比特 | **5.461** |
| 88 字节（只算两者之差） | 704 比特 | **0.739** |

错误率最大是 1，界宽 5.511 意味着这条界什么也没说。把 88 字节单独拿出来，界宽仍有 0.739。反过来问：要让界宽不超过 0.10，码长最多是

$$
\ell_{\max}=\frac{0.01\times900-\ln20}{\ln2}=8.66\ \text{比特},
$$

大约 1 字节。要让 88 字节的界宽降到 0.10，需要 $n\ge24{,}549$。摊到每个可见集案例上：4928 字节相当于每例 60.73 奈特，88 字节相当于每例 1.08 奈特。文献里非空泛的压缩界（Dziugaite 与 Roy 2017；Lotfi 等 2022、2024）都出现在码长相对样本数很小的场合，这与定理 7.4 的公式一致。

**结论。** 在 450 例这个样本量上，“更短 ⇒ 更泛化”没有定理背书，只是一个事先约定的偏好。这与仓库的自我定位完全一致：$K$ “既不是语义复杂度，也不是泛化界”（[fit_structure.py:4-5](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)），“只用于同一次选版内部比较”（[ITERATION.md:116](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。

### 3.5　$K$ 合法地是什么

$K$ 不是证书，但也不是随便定的偏好。它有三种合法的读法。

**(a) 约束式（字典序）描述长度。** 小世界 C 是两段码最小描述长度（minimum description length, MDL；Rissanen 1978；Grünwald 2007）：把程序码长和错误清单码长相加，取总和最小。小世界 D 是另一种形态：先要求拟合不差于一条线，再在线内取最简。后者与 Kolmogorov **结构函数**（structure function）是同一条“复杂度—拟合”边界的两种读法：结构函数固定模型复杂度的上限，问数据最好能被拟合到什么程度（Vereshchagin 与 Vitányi 2004）；`choose` 的风险窗口反过来，固定“代价不超过 $L_{\min}+\varepsilon_w$”，在满足它的程序里取 $K$ 最小的。两者都是约束式的，都不需要把复杂度和拟合换算成同一种单位。

**(b) 一条可陈述的小保证。**

**命题 7.5（窗口的证书保证）。** 设对每个程序有一张“证书” $B(h)=F(L(h)/n,\,K(h))$，其中 $L$ 就是圈窗口所用的那个任务代价，$F$ 对两个参数都不减，且对 $a\ge0$ 有 $F(x+a,k)\le F(x,k)+a$。记风险窗口 $W=\{h:L(h)\le L_{\min}+\varepsilon_w\}$，$h^\ast=\arg\min_{h\in W}K(h)$，$h_{L_{\min}}$ 是取到 $L_{\min}$ 的程序。则

$$
B(h^\ast)\le B(h_{L_{\min}})+\varepsilon_w/n.
$$

定理 7.4 的右端（经验项加上一个随码长增长的根号项）就满足这两个条件。人话：被选程序的证书，至多比 $L$ 最小的那个差 $\varepsilon_w/n$，而且常常更好。

*机制。* 窗口规则对被选的程序只承诺两件事：它不比 $L$ 最小者长；它的代价至多多出 $\varepsilon_w$。一张随代价和码长都不减的证书，在第一件事上只会变好，在第二件事上至多变差 $\varepsilon_w/n$。

*证明。* $h_{L_{\min}}$ 本身在窗口里，而 $h^\ast$ 是窗口里 $K$ 最小的，所以 $K(h^\ast)\le K(h_{L_{\min}})$；$h^\ast$ 在窗口里，所以 $L(h^\ast)\le L_{\min}+\varepsilon_w$。于是

$$
B(h^\ast)=F\big(\tfrac{L(h^\ast)}n,K(h^\ast)\big)\le F\big(\tfrac{L(h^\ast)}n,K(h_{L_{\min}})\big)\le F\big(\tfrac{L_{\min}+\varepsilon_w}n,K(h_{L_{\min}})\big)\le F\big(\tfrac{L_{\min}}n,K(h_{L_{\min}})\big)+\tfrac{\varepsilon_w}n.
$$

三步依次用到 $F$ 对码长不减、$F$ 对代价不减、$F(x+a,k)\le F(x,k)+a$；最右端就是 $B(h_{L_{\min}})+\varepsilon_w/n$。∎

命题不需要假设候选是怎样生成的：定理 7.4 对所有程序同时成立，前提只是码在看数据前锁定，而 3.3 节已说明引擎锁定了它。

*它不保证什么。* 第一，它只比较证书，不比较真实风险：不保证 $R(h^\ast)\le R(h_{L_{\min}})$。第二，在本样本量下证书本身空泛。用小世界 D 演示（2:1 代价单例范围是 $[0,2]$，界宽乘 2）：

$$
B(\text{Pd})=\tfrac{29}{450}+2\sqrt{\tfrac{8\times5200\ln2+\ln20}{900}}=11.386,\qquad
B(\text{Pb})=\tfrac{31}{450}+2\sqrt{\tfrac{8\times4700\ln2+\ln20}{900}}=10.832.
$$

Pb 的证书确实更好，但两者都远超单例代价的最大值 2，比较的是两个空洞的数。

*去掉前提的反例。* 命题要求证书的经验项与窗口用**同一个损失**。窗口按 2:1 代价 $L=2\mathrm{FP}+\mathrm{FN}$ 圈定，证书若改用错误率，取 $B^\prime(h)=\text{错判数}/n+\sqrt{(8K\ln2+\ln20)/(2n)}$，保证就失效。$n=450$、$\varepsilon_w=1$：$h_{L_{\min}}$ 有 14 个误报、1 个漏判，$L=29$，错判 15 个，错误率 0.0333；$h^\ast$ 有 0 个误报、30 个漏判，$L=30$，在窗口内，设它只比 $h_{L_{\min}}$ 短 1 字节（4899 对 4900）而当选，它错判 30 个，错误率 0.0667。两者的根号项只差 0.0006，于是 $B^\prime(h^\ast)-B^\prime(h_{L_{\min}})=0.0333-0.0006=0.0328$，约是 $\varepsilon_w/n=0.0022$ 的 15 倍。精确率、召回率同理不受窗口保护。这就是 `fit-first.md` 那句话的确切含义：“风险窗口限制的是所声明人口和损失上的取舍，不是统计风险上界”（[fit-first.md:159](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）。

**(c) 以 P0 为中心的编辑码。** 与其把整份程序编码，不如把程序写成“P0 加若干编辑”，码长只算编辑部分 $\Delta K$。这是合法先验的条件是：中心 P0 在看可见集之前就已固定。引擎恰好满足：P0 由独立的 `draft` 起草，`draft` 整组排除在可见集、检查集和封存人口之外（[ITERATION.md:15](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），首轮冻结读数由数据持有方在起草者未见的剩余人口上取得（[ITERATION.md:37](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。但中心一旦换成被可见集选出的冠军，码就依赖了数据，定理 7.4 的反例再次成立。补救只有一种：链式码，总码长等于 $\Delta K(\text{P0}\to C_1)+\Delta K(C_1\to C_2)+\cdots$，各轮编辑长度**累计**，不能每轮清零。V8 的 88 字节是相对 V8 冠军量的，冠军本身是在可见集上选出来的，所以这 88 字节严格说连合法码长都算不上；即使假装它合法，界宽也有 0.739。从 P0 起累计的编辑长度要用到 P0 的 $K$，仓库未提供。

### 3.6　为什么不用 $L+\lambda K$

把复杂度按固定权重加进损失，选版目标变成 $L+\lambda K$。仓库拒绝这个形式（[ITERATION.md:128](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；[ITERATION_DESIGN.md:265](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)），理由有三层。

**第一层：量纲没有天然汇率。** $L$ 的单位是代价，$K$ 的单位是字节，$\lambda$ 是“每字节抵多少代价”。两段码倒是给了一个“自然”汇率：$n=450$、错判数在 P0 的 65 个（7 个误报加 58 个漏判）附近时，多错一例，错误清单多出

$$
\log_2\binom{450}{66}-\log_2\binom{450}{65}=\log_2\frac{450-65}{66}=2.544\ \text{比特}.
$$

于是 1 字节（8 比特）约等于 3.14 个错判，88 字节约等于 277 个错判。照搬两段码选版，系统会为了省 88 字节接受 277 个错判，这在业务上荒谬。毛病不在两段码，而在 zlib 码与任务的先验不对齐：通用压缩码的码长不反映“哪种程序在这个业务里更可能是对的”，它给出的汇率也就无法解释。

**第二层：选择对 $\lambda$ 极其敏感。** `ITERATION_DESIGN.md` §4.1 的合成候选（400 例，代价 1:1；§4.4 用它们讨论 $\lambda$）：$\lambda=0.01$ 时 $L+\lambda K$ 最低的是 B（49.00，精确率只有 0.867）；$\lambda=0.05$ 时是 A（104.50，父版 105.00）；$\lambda=0.06$ 时是父版 P（117.00，A 为 118.00），召回只有 0.60。$\lambda$ 动 0.01，选择就从 A 翻回父版。在小世界 D 上，几个分界点是：Pd 与 Pa 在 $\lambda=1/300$ 处持平，Pa 与 Pb 在 $1/200$，Pb 与 Pc 在 $1/100$。要选 Pa，必须声明 $\lambda\in(1/300,1/200)$，即“一个代价单位值 200 到 300 字节”，没有人能对业务方解释这句话；而 $\varepsilon_w=1$ 读作“愿意为更小的程序让出 1 个代价单位（一个漏判，或半个误报）”，可以直接解释。

**第三层：两者在数学上不是同一个旋钮。**

**命题 7.6（加权式只选得到下凸包上的点）。** 把每个候选画成平面上的点 $(K(h),L(h))$，候选有限多个。对任意 $\lambda\ge0$，使 $L+\lambda K$ 最小的候选里总有一个是这些点的**下凸包**（lower convex hull）的顶点；严格在下凸包上方的点，对任何 $\lambda\ge0$ 都不是最小者。

*机制。* $L+\lambda K=c$ 是一条斜率为 $-\lambda$ 的直线。最小化 $c$ 就是把这条直线从下方往上推，最先碰到的一定是点集的下边界，凹进去的点永远轮不到。

*证明。* 设点 $p=(K_p,L_p)$ 严格在下凸包上方：存在候选点 $u$、$v$ 与 $s\in[0,1]$，使 $K_p=sK_u+(1-s)K_v$，而 $L_p>sL_u+(1-s)L_v$。对任意 $\lambda\ge0$，

$$
L_p+\lambda K_p>s\,(L_u+\lambda K_u)+(1-s)\,(L_v+\lambda K_v)\ge\min\{L_u+\lambda K_u,\ L_v+\lambda K_v\},
$$

所以 $p$ 不是最小者。再看第一句：最小者不在下凸包上方，就只能在下凸包上；若它落在某条边的内部，线性函数在它那里的值是两个端点处的值的加权平均，它既然最小，两个端点也同样最小，而端点是顶点。∎

$-\lambda$ 恰好等于某条边的斜率时，整条边上的候选同时最小，平局规则可能选中边上的非顶点，但它仍在下凸包上。

*去掉前提的反例。* 前提是目标对 $(K,L)$ 是**线性的**。风险窗口不是线性目标，它可以选到凸包内侧的点。三个候选 X$(K=4500,L=33)$、Y$(4900,32)$、Z$(5200,29)$：线段 XZ 在 $K=4900$ 处的高度是 30.71，Y 的 32 在它上方，Y 不在下凸包上。在 $\lambda\in[0,0.05]$ 上细扫，加权式只会选 X 或 Z；而 $\varepsilon_w=3$ 时窗口是 $\{L\le32\}=\{Y,Z\}$，取 $K$ 较小的 Y。选到凸包内侧的点本身无所谓好坏，要点是：窗口与加权是两种不同的原则，不是“同一件事换个参数”。小世界 D 的四个点恰好都在下凸包上，所以那里两种形式能选到的点集相同，这不是一般情形。

**仓库也有一个有原则的 $\lambda$。** 专项工具 `placebo` 与 `weight` 给出一种置换标定的正则强度。`placebo` 在相同出口格内按独立组打乱被评出口的参考值，默认做 $R=19$ 份安慰剂（种子 1 到 19，[targeted-repair.md:302-315](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）；`weight` 对网格上每个 $w$（默认 0.0025 到 0.16）最小化 $L+wK$，数一数安慰剂运行里选中程序的训练损失严格低于起点的次数 buy，取使 $(1+\text{buy})/(1+R)\le0.05$ 的最小 $w$ 作 $w^\ast$（[targeted-repair.md:328](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）。默认 19 份时 $(1+0)/20=0.05$，即要求 buy 为 0：复杂度的价格高到“纯噪声标签上一点拟合收益都买不到”。它只用于宿主 `fit` 的 `regularized_frontier` 模式（目标 $J=L+\text{weight}\times K$，[fit-first.md:53](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)），不在主路径上；文档自己说它“只标定这份候选搜索与编码下的选择偏好，不认证语义搜索或泛化”（[targeted-repair.md:330](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）。主路径上若由人看着可见集去调 $\lambda$，那又是一个看着数据调的自由度。

### 3.7　风险窗口不是置信带

既然 $\varepsilon_w$ 的单位是代价，很自然会想把它理解成“噪声带”：差距小于 $\varepsilon_w$ 就当作打平。这一节说明这个读法为什么不对。

**$L$ 本身的波动。** P0 在一份新抽的 450 例可见集上，$L=2\mathrm{FP}+\mathrm{FN}$ 的标准差是

$$
\mathrm{sd}(L)=\sqrt{96\cdot\tfrac{38}{96}\cdot\tfrac{58}{96}+4\cdot354\cdot\tfrac{7}{354}\cdot\tfrac{347}{354}}=\sqrt{22.96+27.45}=7.10,
$$

漏判部分贡献 4.79，误报部分贡献 5.24。

**配对差的波动。** 但 `choose` 比较的是同一批案例上的父版和候选，该看的是两者的配对差。设候选 = 父版 OR 一个新分支：新分支以概率 $\rho$ 救回父版的每个漏判，以概率 $\varphi$ 在父版判负的每个负例上误报。可见集上救回 $a\sim\mathrm{Bin}(58,\rho)$ 个，新增误报 $b\sim\mathrm{Bin}(347,\varphi)$ 个，候选相对父版的代价优势是 $\Delta_{\text{vis}}=a-2b$。参数由两个可以解释的量换算：$q$ 是新分支真实的边际精确率，$\Delta r$ 是它在全体 140 个正例上带来的真实召回增量，$\rho=\Delta r/0.6$，$\varphi=140\Delta r(1-q)/(523q)$（674 例净水基准上 P0 合并召回 0.4、判负的负例 523 个）。候选多了一条分支，$K$ 比父版大，所以 `choose` 选它当且仅当 $\Delta_{\text{vis}}>\varepsilon_w$，否则留下更简单的父版。精确卷积结果：

| $q$ | $\Delta r$ | $E[a]$ | $E[b]$ | $E[\Delta_{\text{vis}}]$ | $\mathrm{sd}(\Delta_{\text{vis}})$ | 留父版 $\varepsilon_w{=}0$ | $\varepsilon_w{=}1$ | $\varepsilon_w{=}2$ | $\varepsilon_w{=}7$ |
|---|---|---|---|---|---|---|---|---|---|
| 0.8 | +2pp | 1.93 | 0.46 | 1.00 | 1.93 | 0.368 | **0.597** | 0.795 | 1.000 |
| 0.8 | +5pp | 4.83 | 1.16 | 2.51 | 3.01 | 0.241 | **0.353** | 0.484 | 0.958 |
| 0.8 | +9pp | 8.70 | 2.09 | 4.52 | 3.96 | 0.153 | 0.217 | 0.295 | 0.773 |
| 0.8 | +15pp | 14.50 | 3.48 | 7.53 | 4.97 | 0.082 | 0.114 | 0.154 | 0.485 |
| 0.9 | +5pp | 4.83 | 0.52 | 3.80 | 2.55 | 0.093 | 0.175 | 0.297 | 0.929 |
| 1.0 | +2pp | 1.93 | 0.00 | 1.93 | 1.37 | 0.140 | 0.420 | 0.695 | 0.999 |

把网格放大到边际精确率 0.6–1.0、召回增量 2–15 个百分点，配对差的标准差在 1.4–6.9 之间，$\varepsilon_w=1$ 只相当于 0.15–0.73 个标准差（[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 2.7 节）。

**读法。** 一个真实边际精确率 0.8、召回 +5 个百分点的分支，已经高于 2:1 的保本点 $\mathrm{mp}^\ast=2/3$，是真改进；它在 $\varepsilon_w=1$ 下因为“父版更简单且落在窗口内”而被错留父版的概率是 0.353，$\varepsilon_w=0$ 时 0.241，$\varepsilon_w=2$ 时 0.484。召回只多 2 个百分点的同类分支，$\varepsilon_w=1$ 下被错留父版的概率已经过半（0.597）。按 2:1 的整数代价，$\varepsilon_w=1$ 等于要求候选至少净降 2 个代价单位，即一个误报的代价。$\varepsilon_w$ 是一个事先声明的“愿意为简单付多少代价”：调大它是在买简单，不是在买可信。它既不是置信区间，也不对应任何覆盖概率。这张表也只看风险窗口一关，没有计入 `--min-support` 的拦截。

### 3.8　证明留给谁：检查集的分辨率

定理 7.3、7.4 的前提归结成一句：**程序固定在前，数据新鲜在后**。主路径上能满足这一句的只有检查集：Agent 不打开它，候选到了 `judge` 那里已经固定。但即便程序固定、真实落差为 0，检查集上的点估计也有波动。`ITERATION_DESIGN.md` §8.4 用精确二项计算了这件事：候选真实召回在可见集和检查集上都是 0.7，检查集有 $n$ 个正例，观测落差超过 $g$ 即检查集上的召回**严格低于** $0.7-g$，概率为 $P(X/n<0.7-g)$，$X\sim\mathrm{Bin}(n,0.7)$：

| 检查集正例数 $n$ | $g=0.10$ | $g=0.05$ |
|---|---|---|
| 30 | 0.0845 | 0.2696 |
| 60 | 0.0362 | 0.1618 |
| 100 | 0.0125 | 0.1161 |
| 200 | 0.0010 | 0.0542 |

文档自陈了四处简化（[ITERATION_DESIGN.md:639](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)）：把可见集上的召回当作没有误差的真实值；把正例当作相互独立；没有计入分层抽取；只算召回，不算分母更小、波动更大的精确率。所以表中是下限式的参考。读法：30 个正例时，一个毫无过拟合的程序也有约 27% 的概率被 $g=0.05$ 判成超限。检查集能“证明”的分辨率，由它的规模决定，与第 4 章的区间宽度是同一件事。检查集被反复提问之后还剩多少“新鲜”，是[第 8 章](vol3-ch08-adaptive-data-analysis-and-reusable-holdouts.md)的题目。

---

## 4　陷阱诊所

### 陷阱 1：“可见集上分最高的就是最好的”

**直觉说法。** 每个候选都在同一批 450 例上冻结重放，计数精确，没有抽样误差；谁的 $L$ 低，谁就更好。

**为什么听起来对。** 对**一个**事先固定的程序，可见集上的分数确实是无偏估计（命题 7.1 的证明用到的正是这一点）。冻结重放也确实消除了读数的随机性。工程师很容易把“测量没有误差”误当成“比较没有偏差”。

**数字反例。** 小世界 B：10 个零效应候选里挑召回最好的，平均虚高 7.7 个百分点，约 7 个正例。换成代价口径（可见集 96 正 354 负，漏判率 58/96、误报率 7/354，所有候选真实水平与 P0 相同），10 个候选里最低 $L$ 的期望是 61.4，比真实的 72.0 低 10.6；50 个候选时低 15.3。作为对照，V6 相对 P0 在可见集上恰好是 $L$ 从 72 降到 61，也是 11。V6 在检查集上也从 34 降到 28（净增 8 个 TP、1 个 FP；若恰好是 8 处改对、1 处改错，单侧符号检验 $p\approx0.02$），这支持它确有改进。但这是“过了门禁才留下”的读数，本身偏乐观：[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 2.4 节把 V6 的召回增量合并估计为约 +13.6 个百分点，而不是检查集上的 +18.2。只看可见集，这 11 个代价单位与“挑了十个零效应候选里最好的那个”分不开。反过来，V8 在可见集上只从 72 降到 71，在检查集上却从 34 降到 32。可见集上的改进幅度在两个方向上都不是可靠的指示。外部实证指向同一种乐观：验证增益是留出增益的 1.3–2.6 倍，按验证分选版少拿 9–13 个百分点的奖牌率（第 1 节）。

**正确做法。** 可见集上的改进只当作“值得送去盲测的线索”，不当作结论。清点这一轮实际看过多少个方案（包括丢掉的），用小世界 B 的表估计虚高量级；对“+2 到 +4 个 TP”这一档的改进尤其要警惕。`hold` 下 `--min-support 3` 拦掉只靠一两个独立组得来的改对，步骤六要求每次只推进一个独立机制（[ITERATION.md:305](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），交付报告要注明检查集上的这组成绩是筛选之后的估计（[ITERATION.md:424](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。

### 陷阱 2：“$K$ 小了 88 字节，泛化就更有保证”

**直觉说法。** Occam 剃刀：同样的可见集成绩下，更短的程序更可能抓住了真规律；V8 的同分压缩至少让泛化更稳一点。

**为什么听起来对。** 定理 7.4 的确说“码长越短，界越窄”；小世界 C 也确实显示简单的程序在小数据上更划算；文献里的非空泛压缩界讲的也正是“短码”。

**数字反例。** 3.4 节：$n=450$ 时 4928 字节的界宽 5.511，4840 字节 5.461，两者都空泛；88 字节单独算也有 0.739；要把界宽压到 0.10，码长最多 8.66 比特。再看 3.5(c)：这 88 字节是相对一个在可见集上选出的冠军量的，中心依赖数据，连合法码长都算不上。即便把一切都算成合法，88 字节换来的“更好的证书”也是从 5.511 到 5.461，两个都是空话。

**正确做法。** 正确的说法是：“在事先声明的风险窗口内，按事先固定的编码偏好更短的程序。”这是一条约束式的选择规则（3.5(a)），它保证被选程序的证书不比 $L$ 最小者差 $\varepsilon_w/n$（命题 7.5），而在这个样本量上证书本身没有内容。所以同分压缩的价值是工程上的：更少的条件、读取和分支，更少的可出错位置，更便宜的维护；它不是泛化证据，不能在报告里写成“提高了泛化性”。

### 陷阱 3：“风险窗口 $\varepsilon_w$ 就是噪声带，设成一个标准差比较科学”

**直觉说法。** 可见集上 $L$ 的标准差约 7，差距小于一个标准差的候选在统计上分不开，那就让 $\varepsilon_w=7$，分不开时取更简单的。

**为什么听起来对。** 它像一条稳健统计的常识，而且 `ITERATION.md` 自己也说“拟合人口上一两个案例的差别不构成证据”（[ITERATION.md:125](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；拟合人口即可见集）。

**数字反例。** 第一，用错了标准差：$\mathrm{sd}(L)=7.10$ 是单个程序在新抽样下的波动，`choose` 比的是配对差，它的标准差只有 1.4–6.9，与机制大小有关。第二，即使就按 7 来设，后果见 3.7 节表的最后一列：边际精确率 0.8、召回 +5 个百分点的真改进，被“更简单的父版”压住的概率是 0.958；召回 +9 个百分点时 0.773；即使召回 +15 个百分点，也有 0.485。几乎所有中小改进都会被压住。

**正确做法。** 把 $\varepsilon_w$ 当作业务声明：为了更小的程序最多愿意让出多少任务代价。`hold` 从一到两个错判的代价起步，报告里写明所用的值（[ITERATION.md:125](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；运行中不改，要改就开新的一次运行（[ITERATION.md:126](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）。“分不分得开”的问题交给检查集和 `judge`，不交给 $\varepsilon_w$。同理，若改用加权式，看着可见集去调正则系数 $\lambda$，也是又一个看着数据调的自由度。

---

## 5　回到引擎

### 5.1　概念 ↔ 引擎机制 ↔ 可拉的杠杆

先分清两类：前七行是**主路径规则**，`choose` 和步骤六每轮都在用；后面标“专项”的是已经存在、但不在主路径上的工具。

| 本章概念 | 引擎机制（出处） | 可拉的杠杆 |
|---|---|---|
| 选择乐观：可见集结论只对这批案例成立 | `choice.json` 的 `interpretation`（[choose.py:445-450](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）；“以为选出的程序在新案例上同样好”列为常见错误（[ITERATION_DESIGN.md:161](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)） | 不在可见集上宣称泛化；`hold` 下以 `judge` 结论为采用依据 |
| 选版四步：参选 → 可行池 → 风险窗口 → 窗口内最小 $K$ | [ITERATION.md:57-68](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；`select`（[choose.py:219-240](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）：窗口 $=\{\text{cost}\le\text{lowest}+\text{budget}\}$，按 $(K,L,\text{顺序})$ 取最小 | `--goal`、候选给出顺序（平局时父版最前） |
| $\varepsilon_w$ 是声明，必填，单位是任务代价 | `--risk-budget` 为必填参数（[choose.py:464-466](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）；解析为非负精确小数（[choose.py:105-113](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）；取法与“未经校准”（[ITERATION.md:122-126](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)） | `fit` 取 0；`hold` 取 1–2 个错判代价并写进报告；改值要开新运行 |
| 参选资格与支持数门槛：拦住看着一两个组写的补丁 | `exclusions`（[choose.py:199-216](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）：`NEEDS_MEASUREMENT`、`NEW_TECHNICAL_OUTPUT`、`NEW_UNRESOLVED`、`HARMS_PROTECTED_CASE`、`SUPPORT_BELOW_MINIMUM`；`--min-support` 默认 1（[choose.py:474-477](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)） | `hold` 下 `--min-support 3`、`--protect` |
| 纯简化候选只能靠更小的 $K$ 获胜 | `claims_no_gain`：一例都没改对且误报不比父版少，免支持度门槛（[choose.py:162-170](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)）；推理见 [ITERATION.md:120](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) | 同分压缩走这条路径；`hold` 下当选后仍要过步骤六（[ITERATION.md:337](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)） |
| $K$ 的定义、规范化与固定编码（定理 7.4 的前提） | 服务给出 `reachable-description/1`，CLI 按固定字典压缩（[ITERATION.md:116](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；规范化消除格式、非语义定义名、别名链、数字尾随零，只有真正删除可达结构才抵扣（[fit-first.md:173-188](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）；拒绝业务字典（[fit_structure.py:98-101](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)） | `selection.lock.json` 一次锁定，续跑不换锁 |
| 独立起草的 P0 是合法的先验中心 | `draft` 整组排除在评测人口之外（[ITERATION.md:15](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；首轮读数在起草者未见的人口上取得（[ITERATION.md:37](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)） | 若要给编辑长度统计含义，从 P0 起累计，不按冠军清零 |
| 证明交给新鲜数据 | 检查集与落差（[ITERATION.md:103-112](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；分辨率表与四处简化（[ITERATION_DESIGN.md:622-641](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)） | 检查集规模、$g$；交付时写明正例数与步长 |
| 专项：置换标定的正则强度 | `placebo`（[targeted-repair.md:302-315](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）+ `weight`（[targeted-repair.md:317-330](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）：$R=19$，$(1+\text{buy})/(1+R)\le0.05$；只供宿主 `fit` 的 `regularized_frontier` | `--runs`、`--grid`、`--level` |
| 专项：固定候选族的置换检验（定理 7.3 的工程版） | `gate`（[targeted-repair.md:356-399](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）：默认 $M=7$ 次检验共用账本、阈值 $\alpha/M$、999 次置换、5 折 `gain_cv` ≥ 3；明言不重放外部 Agent 看标签后产生候选的过程 | `--tests`、`--alpha`、`--permutations`、`--folds`、`--min-cv-gain`、`--ledger` |

`gate` 有两处设计直接对应本章的定理。一是它在每次置换里“重新选择整个族的最大收益”（[targeted-repair.md:385](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)），把选择乐观算进了零分布，相当于在置换世界里重演小世界 A；二是 $M$ 次检验共用一个账本，满 $M$ 次即拒绝（[targeted-repair.md:393](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)），这是并集界在流程上的落实。默认 999 次置换的分辨率 $1/1000$ 小于 $\alpha/M=0.05/7$，所以配置合法；分辨率不够的配置会被拒绝（[targeted-repair.md:385](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md)）。

### 5.2　这套机制目前与理论不一致、或尚未解决的地方

1. **$\varepsilon_w$ 没有校准程序。** 仓库自承起点未经实测校准（[ITERATION.md:125](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)；[ITERATION_DESIGN.md:263](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION_DESIGN.md)）。3.7 节的表给出了“$\varepsilon_w$ 每加 1，真改进被父版压住的概率增加多少”，这是做校准时该看的量，但主路径上没有命令输出它。`fit-first` 也说明本模式“没有估计泛化置信区间，也没有学习一个最优正则系数”（[fit-first.md:154-157](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）。

2. **$K$ 计的是语法长度，提问文字的长度也算在内。** 读取节点把完整测量合同和 decoder 写进描述，函数调用只写实现名（[ReachableDescription.java:151-162](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/ir/ReachableDescription.java)）。于是题面多一句话就多若干字节，而语义复杂度未必变化；反过来，“训练同值不能证明两个概念等价”，规范化“不等于搜索了所有语义等价表达中的最短程序”（[fit-first.md:178, 187-188](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）。[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 1.8 节在六七百字节的测试描述上实测过 $K$ 的抖动：6 个读取取 `or` 的 24 种随机排列，$K$ 落在 715–719 字节之间；`and` 的两个操作数互换，多 2 字节；从描述里随机删掉 1–11 字节，3000 次里有 2146 次 $K$ 反而变大，最多多 10 字节；把两个条件合并进一道题的题面，$K$ 少 37 字节（−5.7%）。报告据此建议 $K$ 差在 10 字节以内不作决胜依据。V8 的 88 字节在这条线之上；但这条线是在六七百字节的描述上量的，重排造成的抖动若随描述长度按比例放大，到 4,928 字节约是 28 字节，是否如此仓库没有实测。合并题面那一行还说明：在窗口内偏好小 $K$，会轻微鼓励把逻辑塞进提示词。

3. **解码阈值等旋钮的选择是拟合自由度，却几乎不进 $K$。** 阈值常数按十进制字符计费：把 0.8 改成 0.8137，$K$ 只多 6 字节（[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 1.8 节）。在 24 例试读上从 44 个网格点挑一个，按定理 7.3 已有 0.3758 的界宽（3.2 节），这部分选择不在任何“候选数”里登记。

4. **个别运行时配置不在测量身份与 $K$ 内。** [报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 1.8 节指出，复杂度可以藏到描述之外。Provider 池模块决定“问题由谁回答”，换模块时 DSL 里的题目、解码、回执和重放都不变（[provider-contract.md:76](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md)）；模块内部的提示词包装、系统提示、采样设置既不进 $K$，也不进测量身份，只有模块回报的模型标识与 DSL 声明不一致时才报 `measurement_mismatch`（[provider-contract.md:94](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md)）。这是 $K$ 的空子，也是测量身份的覆盖缺口。

5. **主路径不登记 $m$。** 小世界 B 的虚高由“看过多少个方案”决定，但 `choose` 只看到交给它的候选，Agent 写过又丢掉的方案没有强制记账。`gate` 在固定族上做到了这一点，主路径没有。

---

## 6　练习与完整解答

### 练习 1（L1 概念直觉）

为什么 Occam 界要求编码在看数据之前固定？举一个违反它的具体做法，并说明仓库用什么约束避免。

**解答。** Occam 界的证明是给每个程序预先分配失败预算 $\delta\,2^{-\ell(h)}$，再用克拉夫特不等式保证预算总和不超过 $\delta$。“预先”是关键：每个程序的界是否失败，是一个依赖数据的随机事件；只有分配方式与数据无关时，“所有失败事件的概率之和不超过 $\delta$”这笔账才成立。若码长依赖数据，就可以等看完分数再把短码字发给碰巧表现好的程序，它的界因而变窄，而它表现好恰恰是因为运气，于是界失败的概率远超 $\delta$。3.3 节的数字：10 题卷子、100 个瞎猜学生，事后给状元 1 比特码，界宽 0.4295，状元全对时“保证”真实错误率不超过 0.429，这种错误的发生概率是 9.31%；1000 个学生时是 62.36%，都超过承诺的 5%。

违反它的具体做法有三种。其一，看完可见集上谁赢以后，把冠军的题面片段、业务词表加进 zlib 预置字典，冠军的 $K$ 立刻变短。其二，看完结果再挑压缩级别或 codec，选那个让自己候选最短的。其三，以“相对当前冠军的编辑长度”作为码长，每轮把中心重置为新冠军。

仓库的约束：$K$ 由服务的 `reachable-description/1` 给出、CLI 不自己计算程序结构（[ITERATION.md:116](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)）；`selection.lock.json` 固定目标、背景、codec/字典、策略参数和数据角色，续跑不允许换锁，背景只接受版本化通用语法字典或空字典（[fit-first.md:185-188](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit-first.md)）；代码拒绝业务规则和候选载荷作为背景（[fit_structure.py:98-101](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/fit_structure.py)）。第三种做法仓库没有直接禁止，因为主路径根本不使用编辑长度；若有人想给编辑长度统计含义，应以独立起草的 P0 为中心并累计各轮编辑（3.5(c)）。此外 $\varepsilon_w$ 必须在运行前声明、运行中不改（[ITERATION.md:46, 126](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），这堵住了“看完结果再挑窗口宽度”这条相邻的分岔。

### 练习 2（L2 计算推导）

(a) 两个新程序：hX 用 18 比特描述、错 5 例；hY 用 40 比特描述、错 1 例。在 $n=20$ 与 $n=200$（错例数等比例放大为 50 与 10）下分别算两段码总长，并比较。

(b) 可见集有 96 个正例，$m=30$ 个零效应候选的真实召回都是 0.396。分别用“$\sigma$ 乘 $m$ 个标准正态最大值的期望”（或直接模拟）与 $\sigma\sqrt{2\ln m}$ 两种方式估计最好者的虚高，并换算成正例数。

(c) 复算 `ITERATION_DESIGN.md` §8.4 表中 $n=100$、$g=0.05$ 一格。

**解答 (a)。** 总码长 = 程序比特 + $\log_2\binom nk$ + $\log_2(n+1)$。

| | 程序比特 | $\log_2\binom nk$ | $\log_2(n+1)$ | 总长 |
|---|---|---|---|---|
| $n=20$，hX（错 5） | 18 | $\log_2 15504=13.920$ | $\log_2 21=4.392$ | **36.31** |
| $n=20$，hY（错 1） | 40 | $\log_2 20=4.322$ | 4.392 | 48.71 |
| $n=200$，hX（错 50） | 18 | 158.313 | $\log_2 201=7.651$ | 183.96 |
| $n=200$，hY（错 10） | 40 | 54.318 | 7.651 | **101.97** |

20 例时 hX 短 12.40 比特，简单的程序胜；200 例时 hY 短 81.99 比特，更复杂、更准的程序胜。hY 多出的 22 比特程序成本是固定的，它少错的 4/20 = 20% 的案例在 200 例上对应 40 例，错误清单的差距随 $n$ 增长，小世界 C 的结论重现。

**解答 (b)。** 单个候选的标准差 $\sigma=\sqrt{0.396\times0.604/96}=0.0499$。

- 正态近似：$m$ 个标准正态最大值的期望是 $\int x\,m\,f(x)\,\Phi(x)^{m-1}\,dx$（$f$、$\Phi$ 是标准正态的密度与分布函数），数值积分得 $m=30$ 时为 2.043，虚高 $\approx0.0499\times2.043=10.20$ 个百分点。按二项分布逐点求和的精确值是 +10.28 个百分点，约 9.9 个正例。
- 引理 7.2 的界：$\sqrt{2\ln30}=2.608$。用二项标准差得 $0.0499\times2.608=13.02$ 个百分点，约 12.5 个正例，这是正态近似；用 Hoeffding 的方差代理 $\sigma_H=0.0510$ 得 13.31 个百分点，约 12.8 个正例，这才是严格的上界。

两个界比精确值高 27% 和 29%，是引理 7.2“偏松但不依赖独立性”的代价。工程读法：30 个零效应候选里挑最好的，就能凭空造出约 10 个正例的可见集召回增益，是 P0 已有 38 个 TP 的四分之一以上。

**解答 (c)。** 阈值 $(0.7-0.05)\times100=65$；口径是**严格**低于，所以事件是 $X\le64$，$X\sim\mathrm{Bin}(100,0.7)$。逐项：

$$
P(X\le64)=P(X\le59)+\sum_{k=60}^{64}P(X=k)=0.0125+(0.0085+0.0130+0.0191+0.0268+0.0362)=0.1161.
$$

其中 $P(X\le59)=0.0125$ 恰好就是同一行 $g=0.10$ 那一格（阈值 60，严格低于即 $X\le59$），可以同样逐项求和得到。用正态近似核对：均值 70，标准差 $\sqrt{100\times0.7\times0.3}=4.583$，连续性校正后 $\Phi((64.5-70)/4.583)=0.1150$，与精确值 0.1161 接近；同样的近似给出 $P(X\le59)\approx\Phi((59.5-70)/4.583)=0.0110$，与 0.0125 同量级。若把“低于”误写成“不高于”，事件变成 $X\le65$，概率是 0.1629，比表中数大 40%：这类口径差在小样本上不能忽略。

### 练习 3（L3 真实架构决策）

V8 的“同分压缩”候选：$K$ 从 4928 降到 4840，可见集上逐案输出与冠军完全相同。运行声明为 `hold`、目标双 80%、代价 2:1、盲测提问上限 $Q=12$。要不要花一次盲测查询去采用它？给出决定与理由，并讨论 $\varepsilon_w$ 取 0 还是 1 对这类候选的影响。

**决定。** 不单独为它花一次盲测查询。先在可见集上零调用地逐案核对它与冠军的全部公共输出**及出口状态**完全相同；再按“相同”的来源分两种处理：若等价是由构造保证的（对所有输入成立），把它作为下一次有实质改动的候选的底稿一并提交；若只是在可见集上碰巧相同，把它留在档案里，交给交付前的简化核对，不与实质改动捆绑。

**依据一：它走的是哪条路径。** 它一例都没改对，误报与冠军相同，`claims_no_gain` 为真（[choose.py:162-170](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py)），免 `--min-support` 门槛，只能靠更小的 $K$ 获胜。它的 $L$ 与冠军相同（V8 在可见集上 $L=2\times8+55=71$），所以只要冠军在窗口里它就在窗口里，按 $(K,L,\text{顺序})$ 以 4840 < 4928 当选。`hold` 下当选不等于采用，还要过步骤六的三项盲测条件（[ITERATION.md:120, 337](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），这正是题目问的那一次查询。

**依据二：这次查询在什么条件下不带任何信息。** 若它在检查集上也逐案与冠军相同，配对比较里没有任何不一致对，结论只能是 `INDISTINGUISHABLE`；代价差为 0，`cost_check.not_worse` 平局通过；候选的两项落差等于冠军自己的落差，而冠军被采用时已经过了这一关。三项结果在提问之前就确定了，答案的信息量为 0 比特，却消耗 12 次中的 1 次。[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 3.7 节估算过额度的紧张程度：上限 12 次、留 1 次给交付，可用于采用的是 11 次；需要 8 次采用、单次接受率 0.8 时，额度够用的概率是 $P(\mathrm{Bin}(11,0.8)\ge8)=0.839$。在一个已知答案上白花一次，可用次数降到 10，够用的概率降到 $P(\mathrm{Bin}(10,0.8)\ge8)=0.678$，少了 16 个百分点。拿一次额度换一个已知答案，是纯损失。

**依据三：先核对的是什么。** 只核对被评出口的判向是不够的。第 1 章说过，形式上等价的改写可能改变状态标签：守卫 $c$ 未定、$X$ 为真时，`{"$if": c, "then": X, "else": X}` 按同值合流得到真，而逻辑上等价的“$(c\wedge X)\vee(\neg c\wedge X)$”按强 Kleene 规则得到未定（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 37–40 行的 `$if` 规则）。压缩若把这类结构改写了，判向相同的案例可能从已解析变成未决或反过来，`NEW_UNRESOLVED`、`NEW_TECHNICAL_OUTPUT` 以及未决负例按 $w_{FP}$ 计的代价都会受影响。所以要逐案比对全部公共输出的值与出口状态（resolved / unresolved / error / not_applicable / incomplete），这一步只用冻结重放，零调用。

**依据四：两种“相同”为什么要分开处理。** 若压缩是由构造保证的等价（例如删掉的条件被其余条件逻辑蕴含，或只合并了重复读取的引用），它在检查集上也必然逐案相同，捆绑进下一个实质候选不会掩盖任何东西，盲测结论全部归于那个实质改动，又省下一次查询。若只是可见集上碰巧相同（例如删掉的分支在可见集上从未触发），它在检查集上可能起作用，这时它是一个“未知收益”的真实改动。与实质改动捆绑会触犯“每次只推进一个独立机制、打包提交会让一处收益掩盖另一处的净损失”这条规则（[ITERATION.md:305](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），所以不捆绑，留给交付前的简化核对：那一步本来就要为每一处新增条件写去掉或合并它的候选交给 `choose`，当选者照样过步骤六（[ITERATION.md:337-339](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），一次查询可以覆盖最终的那份简化。

**$\varepsilon_w$ 取 0 还是 1。** 对逐案完全相同的压缩，两者没有区别：它的 $L$ 等于冠军，$\varepsilon_w=0$ 时也在窗口里。区别出现在两类相邻的候选上，用 `choose.select` 在设想的数字上跑过：

- **有损压缩。** 设一个压缩版本顺带丢了 1 个 TP，$L$ 从 71 升到 72、$K=4790$。它一例都没改对、误报不比冠军少，仍满足 `claims_no_gain`，同样免支持度门槛。$\varepsilon_w=0$ 时窗口只有冠军，冠军留任；$\varepsilon_w=1$ 时窗口是 $\{71,72\}$，有损压缩当选。也就是说，$\varepsilon_w=1$ 允许“为省字节丢一个漏判”的候选不受支持数约束地进入盲测。相反，把一个误报改成无可用输出的压缩，误报比冠军少，`claims_no_gain` 为假，要受门槛限制。
- **被压住的真改进。** 设同一轮还有一个实质候选，救回 3 个正例、多 1 个误报（边际精确率 0.75，高于保本点 2/3），$L=70$、$K=5010$。$\varepsilon_w=0$ 时窗口只有它，它当选；$\varepsilon_w=1$ 时窗口是 $\{70,71,71\}$，压缩版以最小的 $K$ 当选，实质候选落选。没有压缩版时，$\varepsilon_w=1$ 下当选的是冠军本身，实质候选同样落选；压缩版的存在只是把“留任冠军”变成“换上一个要花查询的压缩版”。

所以对这类候选：$\varepsilon_w=0$ 让复杂度只在 $L$ 完全相同的程序之间起作用，最干净；$\varepsilon_w=1$ 是文档推荐的 `hold` 起点，它额外放进有损压缩、压住 $\Delta L=-1$ 的真改进（3.7 节：边际精确率 0.8、召回 +5 个百分点时错留父版的概率从 0.241 升到 0.353）。$\varepsilon_w$ 是整次运行的声明，不能为了这一个候选临时改；若在运行开始前就预见到大量同分压缩，可以在声明时选 0，并在报告里写明理由。

**最小实验与判读标准。** 实验只用冻结重放，零调用：(1) 对冠军与压缩版在可见集上做逐案、逐出口的值与状态比对，判读标准是差异数为 0；(2) 检查两者的 `reachable-description/1` 差异是否只是删除了被其余条件蕴含的结构，判读标准是能写出与数据无关的等价论证；(3) 把压缩版与本轮其他候选一起交给 `choose`，确认 `claims_no_gain` 为真、`excluded_reasons` 为空。三项都成立，按“构造等价”处理；(1) 成立而 (2) 不成立，按“可见集上碰巧相同”处理。

**反方案为什么不选。** 反方案一“立刻单独提交盲测”：在构造等价时答案已知，白耗一次额度；在只是可见集上相同时，它确实可能带来信息，但能被查出的只有“删掉的结构在检查集上有害”，这件事交付前的简化核对会再查一次，提前花额度没有必要。反方案二“直接视同冠军、不经盲测就替换”：违反 `hold` 下“`choose` 选中后须过步骤六才采用”的规则（[ITERATION.md:337](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md)），并且在只是可见集上相同时确有风险。反方案三“因为 $K$ 小了 88 字节，在报告里写泛化更稳”：陷阱 2 已经说明，这 88 字节对应的界宽是 0.739，没有任何定理背书。

---

## 本章小结 · 下一章

1. 在同一份数据上挑最好的，赢家的分数系统性偏高（命题 7.1）。偏高量随候选数缓慢增长（引理 7.2），在可见集的 96 个正例上，10 到 200 个零效应候选就能造出 7 到 13 个正例的虚高；相似候选时约按 $\sqrt D$ 缩放。“+2 到 +4 个 TP”的可见集改进单独不构成证据。
2. 有限且事先固定的候选族可以付 $\ln|\mathcal H|$ 买到一致界（定理 7.3）；可数程序空间用事先固定的前缀码付 $\ell(h)\ln2$（定理 7.4）。两条定理都要求“先固定、后看数据”，事后圈定候选或事后定码都会让界失效。
3. zlib 流自带结尾、压缩无损，所以 $8K$ 比特是合法的前缀码长，但只在同一把锁内。把它代进 Occam 界，$n=450$ 时界宽 5.511；88 字节单独算也有 0.739；界宽要到 0.10，码长最多 8.66 比特。$K$ 不是泛化证书。
4. $K$ 合法的身份是约束式描述长度里的决胜规则：窗口内取最小 $K$，保证被选程序的证书不比 $L$ 最小者差 $\varepsilon_w/n$（命题 7.5），只对窗口所用的那个损失成立。它与 $L+\lambda K$ 是不同的原则（命题 7.6）；两段码的“自然汇率”是 1 字节约 3.14 个错判，不能照搬。
5. $\varepsilon_w$ 不是置信带。$\varepsilon_w=1$ 只相当于配对差的 0.15–0.73 个标准差；一个边际精确率 0.8、召回 +5 个百分点的真改进，在 $\varepsilon_w=1$ 下被更简单的父版压住的概率是 0.353。调大它买到的是简单，不是可信。

本章反复落到同一个结论：能给出证明的只有在程序固定之后才被打开的数据，也就是检查集。但检查集也会被问：`judge` 每回答一次，Agent 就多知道一点它，下一次提案就可能贴向它。问了 12 次之后它还剩多少“新鲜”，每次回答泄露多少比特，三项门禁到底能证明什么，是[第 8 章](vol3-ch08-adaptive-data-analysis-and-reusable-holdouts.md)的题目。

---

## 参考文献

**经 Crossref 接口核对题名、刊名、卷期页码**

- Hoeffding. *Probability Inequalities for Sums of Bounded Random Variables*. Journal of the American Statistical Association 58(301):13–30, 1963.
- Blumer, Ehrenfeucht, Haussler, Warmuth. *Occam's Razor*. Information Processing Letters 24(6):377–380, 1987.
- Rissanen. *Modeling by shortest data description*. Automatica 14(5):465–471, 1978.
- Vereshchagin, Vitányi. *Kolmogorov's Structure Functions and Model Selection*. IEEE Transactions on Information Theory 50(12):3265–3290, 2004.

**经 arXiv 接口核对题名与作者（会议名按 arXiv 条目的备注著录）**

- Dziugaite, Roy. *Computing Nonvacuous Generalization Bounds for Deep (Stochastic) Neural Networks with Many More Parameters than Training Data*. UAI 2017, arXiv:1703.11008.
- Lotfi, Finzi, Kapoor, Potapczynski, Goldblum, Wilson. *PAC-Bayes Compression Bounds So Tight That They Can Explain Generalization*. NeurIPS 2022, arXiv:2211.13609.
- Lotfi, Finzi, Kuang, Rudner, Goldblum, Wilson. *Non-Vacuous Generalization Bounds for Large Language Models*. ICML 2024, arXiv:2312.17173.

**对着原文核对了本章引用的数字**

- Toledo 等. *AI Research Agents for Machine Learning: Search, Exploration, and Generalization in MLE-bench*. arXiv:2507.02554, 2025。引用的是“按测试分而不是验证分选最终解，奖牌率高 9–13 个绝对百分点”。
- Lumer, Sen, Subbiah, Paul. *Reflective Prompt Optimization of a Deep-Research Agent: A Topic-Disjoint, Multi-Seed Protocol for Measuring Transferable Gains and Prompt-Level Overfitting*. arXiv:2610.12601, 2026（预印本）。引用的是数据划分（训练与验证各 24 个任务、留出 500 个）和三个种子的验证增益与留出增益。

**仅作书目核对**

- Langford. *Tutorial on Practical Prediction Theory for Classification*. Journal of Machine Learning Research 6:273–306, 2005.
- Grünwald. *The Minimum Description Length Principle*. MIT Press, 2007.
