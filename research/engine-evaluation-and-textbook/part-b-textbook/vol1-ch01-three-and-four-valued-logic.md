# 第 1 章　一个“否”有四种来历：三值逻辑、信息序与四态值

> **本章回答的工程问题**：外部读数读不出来（没材料 / 定不下来 / 调用失败）时，规则层该怎样传播这件事，才能既不偷偷站队、又能省调用、还能放心地在旧回执上重放？
>
> **前置**：无。**读完能做的不同选择**：把“未知时怎么办”从每个读取点的隐式默认，改成出口处一条看得见、按代价选的 `$default`；改写程序之前就知道哪些“逻辑等价”的改写会改变出口的状态标签，从而改变候选的参选资格。

---

## 1　工程困境：模型说“没看到污渍”

这套引擎在 800 例真实多模态售后判责基准上做过多代自动迭代。复盘文档 [03-iteration-experiments-postmortem.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/03-iteration-experiments-postmortem.md) 第二节记下了早期暴露的五类系统级缺陷，其中两类与本章直接相关。

**第一件事：未决成了逃生舱。** 复盘第 2 条（`03-iteration-experiments-postmortem.md:33-34`）写道：当未决输出在某种计分口径下比判错便宜时，候选程序倾向于把难判的负例改成 `unknown`，用这种办法把精确率“虚抬”上去。负责迭代的 Agent 并没有作弊的意图，它只是在优化分数，而分数恰好奖励了弃权。后来锁定“全分母硬核算”，再在选版工具 `choose` 里加上 `NEW_UNRESOLVED` 硬拦截，这个问题才根治。

这件事让人不安的地方在于：说“不知道”本来是诚实的行为。一个读数确实拿不准时，程序如实输出“未决”，这比瞎猜强。可同样的诚实，换一个记账口径就成了刷分手段。那么，诚实的“不知道”到底有什么用？如果它的价值不在分数上，又在哪里？

**第二件事：关键词守卫在无文本案例上“拿到的不是否”。** 复盘第 4 条（`03-iteration-experiments-postmortem.md:37-38`）记录：早期候选从开发集错案里摘抄买家口语词，拼成 `string.contains_any` 一类的守卫，放在 `$if` 的条件位置，决定要不要发起后续的专项视觉读取。结果有两重失败：其一，在检查集遇到新措辞时大面积失灵（复盘把可见集和检查集分别叫作“开发集”和“盲集”）；其二，它漏掉了 **13%–16% 完全没有买家文本的纯图案例**，这些案例占真阳性的 **20%–26%**。换成“P0 未确诊或低门槛视觉线索”作守卫后，专项调用仍节省 96%（41 次对 1,020 次），也不再受措辞漂移影响。

第二重失败值得多看一眼。对一个没有任何买家文本的案例，“买家文本里是否出现这些词”这个问题的正确回答不是“否”，而是“这里根本没有可读的材料”。守卫把后者当成前者处理，于是这批案例的专项读取从来没有被触发，真阳性就这样悄悄漏掉了。程序没有报错，日志里也看不到异常，每个案例都“正常地”得到了一个结论。

**把两件事放在一起，就得到本章的核心画面。** 设想一道视觉题“图中是否有污渍”，模型的结论是“没看到污渍”。这句话至少有四种来历：

| 来历 | 例子 | 这时“否”意味着什么 |
|---|---|---|
| 看了，确实没有 | 清晰的整件实拍，模型以高概率答“否” | 一个有证据的否定 |
| 根本没有这类材料 | 买家只上传了吊牌照片，没有拍到衣物本体 | 问题在这个案例上无从问起 |
| 看了，但定不下来 | 照片模糊，“是”与“否”的概率都没过阈值 | 真值存在，只是这次没读出来 |
| 调用失败 | 服务端返回了无法解析的内容 | 测量本身坏了，与案例无关 |

把四种来历都压成 `false`，程序照样能跑，精确率和召回也照样能算出来。问题在于，这样做产生的偏差往哪个方向去，并不取决于“读不出来”本身，而取决于这个事实出现在规则的哪一侧。下一节会用一个八个案例的小世界把这件事算出来：同一个“未知当否”，放在 `not` 下面会替卖方认责，放在 `not` 外面会替卖方免责。

于是本章要回答的问题是：**外部读数读不出来的时候，规则层应该输出什么、怎样传播、在哪里收口，才能同时做到三件事——不在读取点偷偷替业务站队；不派发那些结论已经用不到的调用；把程序放到一批旧回执上重放时，得到的结论不会被“后来补读到的东西”推翻。**

---

## 2　手算小世界：八个案例、两个事实、一条规则

### 2.1　规则与三张表

考虑一条极简的判责规则：

$$\text{liable} = D \text{ and not } B$$

$D$ 表示“检出商品缺陷”，$B$ 表示“痕迹是买家造成的”。有缺陷且不是买家造成，卖方有责。$D$ 与 $B$ 都来自模型读数，每个读数可能是 T（是）、F（否），也可能是 U（这次没读出来）。

在动用任何形式定义之前，先约定 U 参与运算的规则。一条好记的口诀是：**把 U 分别换成 T 和 F 各算一次；两次结果相同，就取这个结果；不同，就是 U。** 按这条口诀逐格填表：

| `not` | 结果 |
|---|---|
| T | F |
| F | T |
| U | U |

| `and` | T | F | U |
|---|---|---|---|
| **T** | T | F | U |
| **F** | F | F | F |
| **U** | U | F | U |

| `or` | T | F | U |
|---|---|---|---|
| **T** | T | T | T |
| **F** | T | F | U |
| **U** | T | U | U |

举两格验算。`F and U`：把 U 换成 T 得 `F and T = F`，换成 F 得 `F and F = F`，两次相同，结果 F。`T and U`：换成 T 得 T，换成 F 得 F，两次不同，结果 U。`or` 表同理。表中最重要的是两类格子：`F and 任何东西 = F`，`T or 任何东西 = T`。F 对 `and`、T 对 `or` 起“一票定局”的作用，这个现象叫**吸收**，被吸收掉的那一侧是什么都无所谓。（本章的核对脚本是 [`ch01.py`](../verification/sim/ch01/ch01.py)，输出在同目录的 `ch01.out`，下文的“脚本第几段”都指它。第 1 段逐格核对了这三张表与口诀的一致性，不符格数为 0。）

### 2.2　八个案例，逐行手推

八个案例的事实与参考结论如下（“有责”为正类）。表中最后两列是本节要推出的东西：一列按上面三张表直接求值（下文称“保留未决”做法），另一列先把所有 U 改成 F 再求值（“未知一律当否”做法）。

| 案例 | $D$ | $B$ | 参考 | 保留未决 | 未知一律当否 |
|---|---|---|---|---|---|
| 1 | T | F | 有责 | T | T |
| 2 | T | F | 有责 | T | T |
| 3 | T | U | 有责 | U | T |
| 4 | U | F | 有责 | U | F |
| 5 | T | U | 无责 | U | T |
| 6 | T | T | 无责 | F | F |
| 7 | U | T | 无责 | F | F |
| 8 | F | U | 无责 | F | F |

逐行推一遍。

- 案 1、2：$\text{not } F = T$，$T \text{ and } T = T$。两种做法相同。
- 案 3：$\text{not } U = U$，$T \text{ and } U = U$，保留未决得 U。未知当否：$B$ 改为 F，$\text{not } F = T$，$T\text{ and }T = T$。
- 案 4：$\text{not } F = T$，$U \text{ and } T = U$，保留未决得 U。未知当否：$D$ 改为 F，$F \text{ and } T = F$。
- 案 5：与案 3 的观测完全相同，两种做法分别得 U 与 T。
- 案 6：$\text{not } T = F$，$T \text{ and } F = F$。两种做法相同。
- 案 7：$\text{not } T = F$，$U \text{ and } F = F$。$D$ 未知不影响结果，F 把它吸收了。
- 案 8：$\text{not } U = U$，$F \text{ and } U = F$。$B$ 未知不影响结果，$D=F$ 把它吸收了。

请特别留意案 6、7、8：**它们都只凭一个事实就定了值**。案 6 和案 7 靠 $B=T$（于是 $\text{not }B = F$），案 8 靠 $D=F$。其中案 7、案 8 各有一个事实未知，但这个未知对结论毫无影响。这一观察是后面“惰性求值为什么安全”的种子：如果某个事实已经被吸收，那么为它发起的读取可以不发；即使发了、读回来是 T 还是 F，结论也不会变。

### 2.3　三种记账口径：保留未决为什么“看起来最好”

现在给这几种做法打分。先说清口径，它与引擎的计分代码一致（[objective.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py) 的 `classify` 与 `cost`，`objective.py:107-125, 176-202`）：

- 只有**已解析且判正**才算判正。
- 未决的正例计入 FN。
- 未决的负例在计数上不算 FP（不拉低精确率），但在代价上按误报收费，即按 $w_{FP}$ 计。
- 实验取 $w_{FP}{:}w_{FN}=2{:}1$。

除了上面两列，再加一种做法：只把 $B$ 的未知当成“是买家造成的”（即 $B$ 未知时按 T 处理），$D$ 的未知照样保留。这种做法在案 3、5 上得 $T\text{ and not }T = F$，在案 4 上仍是 U，其余不变。

| 做法 | TP | FP | FN | 未决 | 精确率 | 召回 | 引擎口径 $L$ |
|---|---|---|---|---|---|---|---|
| 保留未决 | 2 | 0 | 2 | 3 | 2/2 | 2/4 | **4** |
| 未知一律当否 | 3 | 1 | 1 | 0 | 3/4 | 3/4 | **3** |
| 只把 $B$ 未知当“是买家造成”，$D$ 未知保留 | 2 | 0 | 2 | 1 | 2/2 | 2/4 | **2** |

逐项核对第一行。TP 是案 1、2。FN 是案 3、4：它们是正例，输出未决，按口径计入 FN。案 5 是未决的负例，不计入 FP，所以精确率是 $2/(2+0)=1$；但它在代价上按 $w_{FP}=2$ 收费。于是 $L = 1 + 1 + 2 = 4$。

第二行：TP 为案 1、2、3，FP 为案 5，FN 为案 4，$L=2\times1+1=3$。

第三行：TP 为案 1、2，案 3 被判“不判责”成为 FN，案 4 未决也计 FN，案 5 判“不判责”，判对了。$L=1+1=2$。

**第一个反直觉点就在这里。** 如果像早期那样只在“已解析的案例”上记账，保留未决做法的代价是 0（三个未决案例都不进账，脚本 `sim/main/toys_extra.out` 的 CH1 段把这个数记为 `L_naive_resolved_only=0`），精确率 100%，看起来是三种里最好的。这正是复盘第 2 条说的逃生舱：把难负例改成未决，它就从分母里消失了。

引擎现在的口径把未决负例按误报计价，于是在代价上，**弃权永远不比猜便宜**。原因很直接：对一个案例，猜“有责”最多付 $w_{FP}$（如果它其实是负例），猜“无责”最多付 $w_{FN}$（如果它其实是正例）；未决则正例付 $w_{FN}$、负例付 $w_{FP}$，等于把两种猜法各自最坏的那一半都收了。在这套口径下，保留未决的 $L=4$ 反而是三种做法里最差的。`choose` 还多加了一道闸：候选的未决数一旦多于父版，就以 `NEW_UNRESOLVED` 直接排除，不进入比较（[choose.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py) `choose.py:206-207`）。

所以，**三值逻辑的价值不在于弃权能得分**。它的价值要到下一个观察里去找。

### 2.4　价值在于“看得见格子”

看案 3 与案 5。它们的观测完全相同（$D=T$，$B=U$），参考结论却相反：案 3 有责，案 5 无责。不论程序怎么写，只要它只看 $D$ 和 $B$ 这两个读数，就无法把这两个案例分开。对这个“格子”，程序只有三种确定性的处置：

| 对 $(D=T, B=U)$ 格的处置 | 案 3（有责） | 案 5（无责） | 格内代价 |
|---|---|---|---|
| 默认 $B=F$：两案都判责 | 对 | FP，付 2 | **2** |
| 默认 $B=T$：两案都不判责 | FN，付 1 | 对 | **1** |
| 保留未决 | 付 1 | 付 2 | **3** |

“未知一律当否”在这个格子里恰好选了最贵的确定性处置。原因是 $B$ 出现在 `not` 下面：把 $B$ 当否，等于默认“痕迹不是买家造成的”，也就是替卖方认了责。如果把规则改写成某个事实出现在 `not` 外面，同样的“未知当否”就会替卖方免责。“读不出来就当没有”有没有偏差、偏向哪边，取决于这个事实在规则里的**极性**，而不取决于“读不出来”这件事本身。

把这个格子推广一下。设格内正例占比为 $q$，每个案例的期望代价是：

$$
\text{判责}:\ w_{FP}(1-q) = 2(1-q),\qquad
\text{不判责}:\ w_{FN}\,q = q,\qquad
\text{未决}:\ 2(1-q) + q .
$$

判责更优当且仅当 $2(1-q) < q$，即

$$
q > \frac{2}{3} = \frac{w_{FP}}{w_{FP}+w_{FN}} .
$$

脚本第 3 段列出了三个 $q$ 值上的每例代价：$q=1/2$ 时判责 1、不判责 1/2、未决 3/2；$q=2/3$ 时判责与不判责都是 2/3，未决 4/3；$q=3/4$ 时判责 1/2、不判责 3/4、未决 5/4。未决的代价恰好是两种确定处置之和，所以永远不是最小的那一个。在案 3、5 组成的格子里 $q=1/2<2/3$，不判责更优，与上表一致。

$2/3$ 这个数在后面的章节还会反复出现：它是 $2{:}1$ 代价下的贝叶斯阈值（[第 4 章](vol2-ch04-signal-detection-and-calibration.md)），也是一处改动边际精确率的保本点 $\mathrm{mp}^\ast$（[第 9 章](vol4-ch09-constrained-optimization-and-pareto-duality.md)）。这里它第一次出现，身份是“一个格子该默认成哪边”的分界线。

“保留未决”的价值由此显现：它让这个格子**被看见**。如果读取点就把 $B$ 的未知悄悄改成 F，那么案 3、5 在后续所有统计里都只是两个普通的“判责”案例，没有任何东西提醒你这里有一个应当按代价做的决定。

### 2.5　默认值放在哪里：读取点还是出口

上一节的第三种做法（只把 $B$ 的未知当成 T）在读取点下了默认，代价 $L=2$。另一种做法是读取点保留未知，只在出口对整个结论下一次默认。出口处还剩下的未决案例是案 3、4、5，其中正例两个、负例一个，未决池的正例占比 $q=2/3$，恰好落在保本点上。脚本第 2、3 段给出两种出口默认的成绩：

| 出口默认 | 输出（案 1–8） | TP | FP | FN | 精确率 | 召回 | $L$ |
|---|---|---|---|---|---|---|---|
| `if_unknown: true` | T T T T T F F F | 4 | 1 | 0 | 4/5 | 4/4 | 2 |
| `if_unknown: false` | T T F F F F F F | 2 | 0 | 2 | 2/2 | 2/4 | 2 |

两者 $L$ 都是 2（未决池判责代价 $2\times1=2$，不判责代价 $1\times2=2$），与读取点默认打平。在加权代价上打平，在精确率/召回双门槛上却一个达标、一个不达标，这正是“门槛为什么不能折算成加权分数”的一个缩影，[第 9 章](vol4-ch09-constrained-optimization-and-pareto-duality.md)会专门讨论。

代价打平之后，读取点默认和出口默认剩下的区别在“补读之后会不会翻转”。设想案 3 后来补读到更清楚的照片，$B$ 从 U 细化成 F（不是买家造成的）：

- 保留未决的程序：案 3 从 U 变为 $T\text{ and not }F = T$。从“不知道”变成“知道”，这是**细化**，不是推翻。
- 读取点默认 $B=T$ 的程序：案 3 原本已经是一个已解析的结论 F（不判责），补读后变成 T（判责）。**一个已发出的结论被推翻了。**

脚本第 4 段对八个案例逐一枚举了所有补全：保留未决做法下已经定值的案例（1、2、6、7、8）在任何补全下结果集都只有一个元素；读取点默认的做法在案 3、5 上给出已解析的 F，补全后的结果集却是 {F, T}。出口默认同样会让案 3、4、5 的出口在补读后改变，但它把“哪些结论来自默认”限定在出口这一层：出口之下的每个中间值都保持“已定即不变”，默认值的选择也直接按出口的代价来做。读取点默认则让这个读数之上的所有结论都失去这层保证，而且它是在不知道这个读数会出现在哪些规则、以什么极性出现的情况下做的选择。

### 2.6　一个提醒

从两三个案例里挑默认值本身就是拟合：案 3、5 的格子里 $q=1/2$，换一批案例可能就是 $q=3/4$（第 6 节练习 L2 就会遇到）。默认值选在哪一边，需要足够多的案例和独立的验证，这是[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)的题目。本章只说明一件事：**默认值是一个应当显式做出、按代价做出的决定**，而不是每个读取点各自隐含的习惯。

---

## 3　形式化：从小世界长出两种序与四态值

### 3.1　强 Kleene 三值逻辑

**定义 1（强 Kleene 三值逻辑，strong Kleene three-valued logic）。** 真值集 $\{\mathsf T,\mathsf F,\mathsf U\}$，联结词由 2.1 节的三张表给出。

- **人话读法**：$\mathsf U$ 表示“这个命题有一个确定的真值，T 或 F 之一，只是我们现在不知道是哪一个”。它是一个认识上的缺口，不是“命题没有意义”。
- **数值读法**：把 $\mathsf F,\mathsf U,\mathsf T$ 记作 $0,\tfrac12,1$，则 $\text{and}=\min$，$\text{or}=\max$，$\text{not}\,x = 1-x$。

2.1 节的口诀“U 换成 T、F 各算一次，相同取之，不同为 U”就是这三张表的生成规则：对单个联结词，强 Kleene 恰好在“所有补全都给出同一个结果”时取那个结果。

与它相对的是**弱 Kleene**（也叫 Bochvar 式）规则：只要有一个输入是 $\mathsf U$，结果就是 $\mathsf U$，没有吸收。弱规则适合“$\mathsf U$ 表示无意义”的场合。后面会看到，引擎的 `and`/`or` 用强规则，比较、算术与函数用的是弱规则式的严格传播。

### 3.2　两种序

小世界里有两种“比较大小”的方式，它们回答的问题不同。

**真值序（truth order）**：$\mathsf F<\mathsf U<\mathsf T$。`and` 取小，`or` 取大。它回答“哪个更真”。

```
真值序（全序）
    T
    |
    U
    |
    F
```

**信息序（information order）**：$\mathsf U\sqsubseteq\mathsf T$，$\mathsf U\sqsubseteq\mathsf F$，每个值 $\sqsubseteq$ 自身，$\mathsf T$ 与 $\mathsf F$ 不可比。读作“$x\sqsubseteq y$：$x$ 不比 $y$ 知道得多”。它回答“哪个知道得更多”。

```
信息序（T、F 不可比）
    T       F
     \     /
      \   /
        U
```

把“补读”看成沿信息序向上走：一个事实从 $\mathsf U$ 变成 $\mathsf T$ 或 $\mathsf F$，叫作**细化**（refinement）。对一组事实的赋值 $\sigma,\sigma'$，若对每个事实 $r$ 都有 $\sigma(r)\sqsubseteq\sigma'(r)$，记 $\sigma\sqsubseteq\sigma'$。一个把 $\mathsf U$ 全部换成 $\mathsf T/\mathsf F$ 的赋值叫作一个**补全**（completion）。2.5 节说的“细化不是推翻”，在信息序上的意思是：$\mathsf U\to\mathsf T$ 是向上走，$\mathsf F\to\mathsf T$ 是在两个不可比的极大元之间横跳。

### 3.3　定理 1：单调性与定值稳定

引擎实际处理的值不只三种（3.5 节会讲四态），这里先给一个对引擎也成立的序。**扁平序**：所有“非 known”的值都 $\sqsubseteq$ 任何值；一个已知的标量只 $\sqsubseteq$ 它自己。三值时它就是上面的信息序。引擎还有记录和列表，而一个记录本身已知时，它的某个字段仍可以不是 known：一次多题读取只有一题未达阈值，答复就是这样的记录（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) `semantics.md:85, 87`）。所以序要逐成员延伸：两个已知的记录字段相同（两个已知的列表长度相同），并且每个成员都 $\sqsubseteq$ 对应的成员，前者就 $\sqsubseteq$ 后者。自身和各层成员全部已知的值，叫作**完全已知**（complete）的值。下面要用到两个事实。(i) 几种非 known 值互相 $\sqsubseteq$，所以严格地说这是一个预序（preorder）；把它们并成同一个底，就是通常的扁平序。(ii) 完全已知的值是极大的：$x$ 完全已知且 $x\sqsubseteq y$ 时，必有 $y=x$。对嵌套层数归纳即得：已知的标量只 $\sqsubseteq$ 它自己；记录和列表要求形状相同，各成员由归纳得到相等。

**定理 1（单调性）。** 设表达式 $e$ 只由以下构造组成：读数与常量，其中每个读取是一个固定的事实，答复由赋值给出；记录字段访问；`and`、`or`、`not`；严格算子（比较、算术、函数调用，任一操作数非 known 即结果非 known）与 `size`；`$if`、`$first`、`$switch`（条件非 known 时“两支同值则取该值，否则取条件的状态”）；集合构造 `$any`/`$all`/`$count`/`$sum`/`$collect`。则对任意两个赋值 $\sigma\sqsubseteq\sigma'$，有 $\llbracket e\rrbracket\sigma\sqsubseteq\llbracket e\rrbracket\sigma'$。

**推论（定值稳定）。** 若 $\llbracket e\rrbracket\sigma$ 是完全已知的值 $v$（例如 $\mathsf T$ 或 $\mathsf F$；出口为 resolved，要求的正是这一点），那么对任何 $\sigma'\sqsupseteq\sigma$ 都有 $\llbracket e\rrbracket\sigma'=v$：此后把 $\sigma$ 里非 known 的部分细化成任何值，结果都不变。

**机制。** 在扁平序里，单调要求的是：已知的输出在输入细化后仍然已知，并且只会被细化。已知的输出只有两种来路：靠吸收元（`false and ·`、`true or ·`，或条件非 known 时两支同值），或者决定它的输入都已知。前一种来路里，起作用的那个已知输入是标量或完全已知的值，细化后不变；后一种来路里，输入只会被细化，输出跟着被细化。

**证明。** 由扁平序的定义，$x\sqsubseteq y$ 只有三种情形：$x$ 非 known；$x,y$ 是相等的已知标量；$x,y$ 是形状相同、逐成员 $\sqsubseteq$ 的已知记录或列表。所以 $\llbracket e\rrbracket\sigma$ 非 known 时结论自动成立，只需证：**若 $\sigma\sqsubseteq\sigma'$ 且 $\llbracket e\rrbracket\sigma$ 已知，则 $\llbracket e\rrbracket\sigma'$ 也已知，且 $\llbracket e\rrbracket\sigma\sqsubseteq\llbracket e\rrbracket\sigma'$。** 对 $e$ 的结构归纳。集合构造里绑定成员的局部名字也算作赋值的一部分，所以归纳假设对每个直接子表达式、在任意一对 $\sigma\sqsubseteq\sigma'$ 下都可用。论证中反复用到事实 (ii)：已知的标量（例如布尔条件）和完全已知的值，细化后不变。

- 读数与常量：常量不受赋值影响。读取的请求参数有非 known 的，读取不派发，值是非 known 参数的合并状态（`semantics.md:84`；实现有时只合并其中一部分，合并哪些随求值路径而变，见[报告 02](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md) 的 1.2 节）。无论合并哪些，输出都非 known，不在讨论之列。参数都已知时，由归纳假设它们在 $\sigma'$ 下仍都已知，读取的值分别是 $\sigma$ 与 $\sigma'$ 给这个事实的答复，由 $\sigma\sqsubseteq\sigma'$ 得结论。
- 记录字段访问 `x.f`：记录不是 known 时得到记录的状态，记录已知时得到该字段自己的值（`semantics.md:87`）。输出已知说明 `x` 已知；由归纳假设，`x` 在 $\sigma'$ 下是字段相同的已知记录，字段 `f` 只被细化，输出也只被细化。
- `and`、`or`、`not`：`and` 的输出已知只有两种情形。其一，某个操作数在 $\sigma$ 下是已知的 false；由归纳假设和事实 (ii)，它在 $\sigma'$ 下仍是 false，而引擎的 `and` 不论其余操作数的状态和位置，见到已知的 false 即为 false（`semantics.md:26`），输出仍为 false。其二，全部操作数在 $\sigma$ 下都是已知的 true，它们在 $\sigma'$ 下不变，输出仍为 true。`or` 对偶。`not` 的输出已知当且仅当输入已知，输入不变，输出不变。
- 严格算子与 `size`：比较与算术的操作数是标量，输出已知说明操作数全部已知，它们在 $\sigma'$ 下不变，结果不变。函数调用更严格，参数及其内部成员全部已知才执行函数体（`semantics.md:91`），即参数都完全已知，由事实 (ii) 在 $\sigma'$ 下不变。`size` 只看列表本身（`semantics.md:33`）：列表已知时，它在 $\sigma'$ 下是长度相同的已知列表，成员数不变。
- `$if c then y else n`（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) `Interpreter.java:390-408`）：两支是同一个表达式时，结果就是这一支的值，与条件无关，由归纳假设成立。$c$ 在 $\sigma$ 下已知时，它在 $\sigma'$ 下不变，选中的是同一支，由归纳假设成立。$c$ 在 $\sigma$ 下非 known 而输出已知时，引擎认定两支“同值”要求两支都完全已知且相等（`sameKnown`，`Interpreter.java:767-772`），输出就是这个完全已知的值 $v$；由归纳假设和事实 (ii)，两支在 $\sigma'$ 下仍都是 $v$。这时不论 $c$ 在 $\sigma'$ 下仍非 known（两支同值，取 $v$），还是变成已知（选中的一支是 $v$），输出都是 $v$。`$first` 编译成按行嵌套的 `$if`（[Compiler.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/compile/Compiler.java) `Compiler.java:412-413`），由此得到。
- `$switch`（`Interpreter.java:410-442`）：所有分支是同一个表达式、或选择值在 $\sigma$ 下已知时，论证同 `$if`。选择值在 $\sigma$ 下非 known 而输出已知时，所有可能选中的分支都求出同一个完全已知的值 $v$，在 $\sigma'$ 下仍是 $v$。选择值在 $\sigma'$ 下若变成已知，选中的分支仍在其中：编译器要求非穷尽的 `$switch` 写 `otherwise`（`Compiler.java:577-579`），已知的选择值总能选中某个分支或 `otherwise`。输出仍为 $v$。
- 集合构造（`Interpreter.java:444-538`）：列表在 $\sigma$ 下非 known 时输出非 known（`semantics.md:70`）。列表已知时，它在 $\sigma'$ 下是长度相同的已知列表，各成员只被细化；由归纳假设，每个成员的 `where` 与成员表达式也只被细化，已知的判断在 $\sigma'$ 下不变。`$any` 输出 true，说明某个成员的判断已知为 true，它在 $\sigma'$ 下仍为 true；输出 false，说明全部判断都已知为 false（或列表为空），在 $\sigma'$ 下不变。`$all` 对偶。`$count` 输出已知，说明全部 `where` 已知（不写 `where` 时只数成员），计数不变。`$sum` 输出已知，说明每个成员要么 `where` 已知为 true 且 `of` 已知，要么 `where` 已知为 false，要么 `where` 非 known 而 `of` 是已知的 0（`semantics.md:79`）；三种成员在 $\sigma'$ 下的贡献都不变，和不变。`$collect` 输出已知，说明全部 `where` 已知，$\sigma'$ 下选中的是同一批成员，各成员的 `yield` 只被细化，输出列表长度相同、逐成员 $\sqsubseteq$。

每种构造都满足要证的性质，归纳完成。推论：$v$ 完全已知，由定理 $v\sqsubseteq\llbracket e\rrbracket\sigma'$，再由事实 (ii) 得 $\llbracket e\rrbracket\sigma'=v$。∎

穷举核对见 `verification/sim/a1/laws.out`（报告 02 第 1 节）：`and`/`or`/`not`/`==`/`$if` 在扁平序下全部单调。这也是“补读不翻转”这句工程承诺的数学内容。

**去掉前提就失效的反例：加入一个能“探测未知”的算子。** 引擎的 `$default` 正是这样的算子（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) `semantics.md:66`）：值为 unknown 时取 `if_unknown` 给的回退，为 absent 时取 `if_absent`。取

$$x = \mathsf U:\quad \texttt{\$default}(x,\ \texttt{if\_unknown: true}) = \mathsf T;\qquad
x\ \text{细化成}\ \mathsf F:\quad \texttt{\$default}(\mathsf F,\ \texttt{if\_unknown: true}) = \mathsf F .$$

输入沿信息序向上走了一步，输出却从一个 known 值跳到另一个 known 值（脚本第 6 段末行）。这不是实现瑕疵：要让 $\texttt{\$default}(\cdot,\texttt{if\_unknown}:c)$ 单调，需要回退值 $c\sqsubseteq\mathsf T$ 且 $c\sqsubseteq\mathsf F$，而 $c$ 是一个已知值，不可能同时满足。**`$default` 是作者语言里唯一的非单调算子**，它的存在恰恰是为了在需要的地方把“不知道”收口成一个确定的结论。定理 1 告诉我们这个收口的代价：它之上的所有结论都不再享有“定值稳定”。

**它在引擎里管哪件事。** 冻结重放、惰性派发、“缺回执只报 incomplete 而不猜值”这三项设计，全都建立在定理 1 上。凡是程序里出现 `$default` 的地方，就是这三项承诺开始打折扣的地方。

### 3.4　定理 2：可靠但不完备；一次性读取时精确

**定理 2。** 设 $\varphi$ 是由变量、`and`、`or`、`not` 组成的公式，$\sigma$ 是一个三值赋值，$K(\varphi,\sigma)$ 是强 Kleene 求值结果。

- (a) **可靠（sound）**：若 $K(\varphi,\sigma)=\mathsf T$（或 $\mathsf F$），则 $\sigma$ 的每一个补全 $\hat\sigma$ 上的经典值 $\varphi(\hat\sigma)$ 都是 $\mathsf T$（或 $\mathsf F$）。
- (b) **不完备（incomplete）**：反向不成立。存在 $\varphi,\sigma$，所有补全都给出同一个经典值，而 $K(\varphi,\sigma)=\mathsf U$。
- (c) **一次性读取时精确**：若 $\varphi$ 中每个变量至多出现一次（read-once），则 $K(\varphi,\sigma)=\mathsf T$ 当且仅当所有补全给 $\mathsf T$；$=\mathsf F$ 当且仅当所有补全给 $\mathsf F$；$=\mathsf U$ 当且仅当补全中既有给 $\mathsf T$ 的也有给 $\mathsf F$ 的。

**机制。** (a) 补全是一种细化，定理 1 保证已定的值不会被补全推翻；三张表限制在 $\{\mathsf T,\mathsf F\}$ 上就是经典真值表。(c) 的难点是“$K=\mathsf U$ 时两种结果都能补出来”：read-once 让各子公式的变量集合互不相交，于是各子公式的补全可以独立地挑。

**证明。** (a) 补全 $\hat\sigma$ 满足 $\sigma\sqsubseteq\hat\sigma$。由定理 1 的推论，$K(\varphi,\sigma)=\mathsf T$ 蕴含 $K(\varphi,\hat\sigma)=\mathsf T$；而在全部已知的赋值上，强 Kleene 的三张表就是经典真值表，所以 $\varphi(\hat\sigma)=K(\varphi,\hat\sigma)=\mathsf T$。$\mathsf F$ 同理。

(b) 是存在性命题，下面的例子就是它的证明。

(c) 先证一个引理：若 $\varphi$ 是 read-once 公式且 $K(\varphi,\sigma)=\mathsf U$，则 $\sigma$ 既有使 $\varphi$ 为 $\mathsf T$ 的补全，也有使它为 $\mathsf F$ 的补全。对结构归纳。变量 $x$：$K=\mathsf U$ 即 $\sigma(x)=\mathsf U$，补成 $\mathsf T$、$\mathsf F$ 即可。$\neg\psi$：$K(\psi,\sigma)=\mathsf U$，由归纳假设 $\psi$ 两种结果都能补出，取反后 $\neg\psi$ 也是。$\psi\wedge\chi$：$K=\mathsf U$ 只有三种情形 $(\mathsf U,\mathsf U)$、$(\mathsf U,\mathsf T)$、$(\mathsf T,\mathsf U)$。为 $\mathsf U$ 的一侧，由归纳假设两种结果都能补出；为 $\mathsf T$ 的一侧，由 (a) 所有补全都是 $\mathsf T$。read-once 保证两侧的变量集合不相交，两侧各自挑的补全可以拼成 $\sigma$ 的同一个补全：让为 $\mathsf U$ 的一侧补成 $\mathsf F$，整体为 $\mathsf F$；让两侧都补成 $\mathsf T$，整体为 $\mathsf T$。$\psi\vee\chi$ 对偶。引理得证。

再证三个“当且仅当”。若 $K=\mathsf T$，由 (a) 所有补全都给 $\mathsf T$。反过来，若所有补全都给 $\mathsf T$：$K=\mathsf F$ 不可能（否则由 (a) 所有补全都给 $\mathsf F$），$K=\mathsf U$ 也不可能（否则由引理有补全给 $\mathsf F$），所以 $K=\mathsf T$。$\mathsf F$ 对称。最后，$K=\mathsf U$ 时由引理两种补全都有；反过来，若补全中两种都有，由 (a)，$K$ 既不是 $\mathsf T$ 也不是 $\mathsf F$，只能是 $\mathsf U$。∎

**(b) 的反例，同时也是 (c) 去掉 read-once 前提后的反例。** 取

$$\varphi=(c\wedge X)\vee(\neg c\wedge X),\qquad c=\mathsf U,\ X=\mathsf T .$$

强 Kleene：$c\wedge X=\mathsf U\wedge\mathsf T=\mathsf U$，$\neg c\wedge X=\mathsf U\wedge \mathsf T=\mathsf U$，$\mathsf U\vee\mathsf U=\mathsf U$。两个补全：$c=\mathsf T$ 得 $(\mathsf T)\vee(\mathsf F)=\mathsf T$；$c=\mathsf F$ 得 $(\mathsf F)\vee(\mathsf T)=\mathsf T$。所有补全都是 $\mathsf T$，强 Kleene 却给 $\mathsf U$（脚本第 5 段）。毛病出在 $c$ 出现了两次：强 Kleene 在两处各自独立地把 $c$ 当成“可能真也可能假”，不知道这两处必须取同一个值。更短的例子是 $b\vee\neg b$，$b=\mathsf U$ 时得 $\mathsf U$。

为了确认 (c) 不是只在挑选过的例子上成立，脚本第 5 段做了一次穷举：变量取 $p,q,r$，公式为至多 3 个叶子（叶子可带 `not`）的二叉 `and`/`or` 树。read-once 公式共 438 个、赋值共 10,818 组，强 Kleene 给 $\mathsf U$ 而所有补全一致的情形出现 **0 次**；非 read-once 公式共 1,368 个、赋值 11,016 组，这种情形出现 **972 次**。可靠性 (a) 在全部赋值上都成立（脚本中的断言没有触发）。

**(a) 去掉前提的反例。** (a) 的前提是公式只用变量、`and`、`or`、`not`。放进 `$default`，可靠性就不再成立：$\texttt{\$default}(x,\ \texttt{if\_unknown: true})$ 在 $x=\mathsf U$ 时给 $\mathsf T$，补全 $x=\mathsf F$ 却给 $\mathsf F$。这就是定理 1 后面那个反例。

**它在引擎里管哪件事。** 同一个未知读数被规则引用两次时，逻辑上等价的写法可能丢掉一个本来可定的值。引擎在 `$if` 上做了一个局部修补：条件不是 known 时，“两个分支是同一个表达式，或都求出了相同的值，结果就是这个值”（`semantics.md:37-40`）。于是 `$if c then X else X` 在 $c=\mathsf U$ 时直接得 $X$ 的值，而等价的 `(c and X) or (not c and X)` 得 unknown。完整的修补需要枚举全部补全，$k$ 个未知读数要 $2^k$ 次求值（$k=10$ 时 1,024 次，$k=20$ 时 1,048,576 次），所以引擎不做。对作者的直接建议是：**同一个可能未知的读数，尽量只在一个位置分叉**，用 `$if`/`$first` 按它分支，而不是在多个 `and`/`or` 项里各引用一次。

### 3.5　从三值到四态：三种“不知道”

三值逻辑只有一个 $\mathsf U$。第 1 节的表格却列出了“看了确实没有”之外的三种来历，引擎把它们分开记录。[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) `semantics.md:5-16` 定义了值的四种状态：

| 状态 | 含义 | 常见来源（`semantics.md:11-14`） | 对应的补救动作 |
|---|---|---|---|
| known | 有确定的值；可空类型的 `null` 也是 known | 输入、常量、计算结果、达到阈值的模型答复 | — |
| absent | 这项数据不存在 | 调用方没有提供的输入（原因 `missing:inputs/<输入名>`）；HTTP 响应缺 decode 声明的字段 | 换载体，或补材料 |
| unknown | 数据存在但无法确定取值 | 模型答复未达阈值（原因 `choice_threshold:<题名>`）；`$unknown` | 换问法、调阈值，或换算子 |
| error | 取值出错 | 除零（`arithmetic_domain:div`）；输入类型不符（`decode:inputs/<输入名>`）；Provider 的终态失败 | 重试，或修配置 |

非 known 的值没有内容，只带一个原因列表（`semantics.md:16`）。另有一种不是值状态的情形：读取还没有答复时，依赖它的值处于“等待中”；执行结束仍在等待的出口状态为 `incomplete`（`semantics.md:18`）。超时、尝试预算用尽一类情形不留回执，读取保持等待，因而落在 `incomplete` 而不是 error（[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md) `provider-contract.md:128`：`deadline`、`attempt_budget` 等原因码的处置是 `unanswered`）。

**分开三种“不知道”的理由**是它们对应三种完全不同的补救。回到第 1 节的关键词守卫：一个纯图案例的买家文本若被调用方**省略**，`string.contains_any@1(inputs.buyerText, …)` 拿到的是 absent，原因 `missing:inputs/buyerText`，它说的是“换一个载体去看”（`semantics.md:12, 98`）；若被调用方传成**空字符串**，同一个函数会老老实实返回已知的 false，这时“没有材料”就被伪装成“看了，确实没有”。复盘没有说明当时的输入是哪一种编码，仓库未提供这一细节；但无论哪一种，“没有材料”都需要一条与“读不准”和“调用失败”不同的处理路径。

这一区分有前车之鉴。Codd 1979 年把 NULL 与三值逻辑引入关系模型 [5]，后来的 SQL 只用一个 NULL 同时表示“值缺失”和“不适用”，`WHERE` 又把 unknown 当作 false 处理；Codd 早在 1986 年就提议把“适用但缺失”与“不适用”分成两种标记 [6]，Libkin 进一步表明 SQL 的三值求值与“对所有可能补全都成立的确定答案”可以既不可靠也不完备 [7]。引擎把可空类型的 `null` 定为 known、与 absent 分开（`semantics.md:11, 66`），避开了 SQL 最大的坑；`$default` 则相当于一个显式、看得见的“在边界处把 unknown 合并成某个已知值”的位置，这与 Libkin 和 Peterfreund 讨论的“只在边界合并”思路一致 [8]，但边界之后的结论不再是确定答案。

**合并规则。** 几个非 known 值共同决定一个结果时，引擎“取其中最重的状态，error 重于 unknown，unknown 重于 absent，原因按出现顺序合并”，文档称为**按最重状态合并**（`semantics.md:16`）。记作严重度 $\text{absent}<\text{unknown}<\text{error}$。

**命题 3（严重度不是信息序）。** 在扁平序下（三种非 known 同为底），按最重状态合并的 `and`/`or` 是单调的（定理 1 已覆盖）。但若把严重度 $\text{absent}<\text{unknown}<\text{error}$ 也当作“知道得更多”的序，`and` 就不再单调。

- **机制**：细化一个 unknown 操作数，可能把“最重的那个状态”移走，露出下面较轻的 absent。严重度是“报告时谁优先”的标签，不是“谁知道得多”。
- **证明**：前半句：扁平序下三种非 known 同为底，按最重状态合并只决定输出是哪一种非 known，不影响输出是否 known，也不影响 known 时的值，所以它就是定理 1 已经覆盖的 `and`/`or`。后半句否定一个全称命题，举一个反例即可：`u and a` 按最重状态合并得 unknown；把 `u` 细化成 true，`true and a` 得 absent（脚本第 6 段）。若把严重度当成信息序（absent $\sqsubseteq$ unknown），输入从 $(u,a)$ 走到 $(\mathsf T,a)$ 是信息变多，输出却从 unknown 退回 absent，即信息变少。∎
- **去掉前提的反例**：前半句只针对 `and`/`or`，它们的已知输出不看非 known 是哪一种。允许程序观察这一点，扁平序下的单调也保不住：`$default` 的 `if_absent` 与 `if_unknown` 可以取不同的已知回退，下一条的真实引擎例子里，把读数从 unknown 细化成 true，出口从 MANUAL 变成 BUYER，前后都是已知值。
- **它在引擎里管哪件事**：只要程序不观察“是哪一种非 known”，这个不单调就无害；但 `$default` 允许 `if_absent` 与 `if_unknown` 取不同的回退（`authoring.md:192`），严重度就变得可观测了。用真实引擎可以复现一个例子（`verification/sim/lit1/q2/result.txt`）：`inputs.a` 缺失、读数 `r` 为 unknown 时，`a and r` 为 unknown，出口走 `if_unknown` 得 MANUAL；把 `r` 细化为 true 后，`a and r` 为 absent，出口走 `if_absent` 得 BUYER。

**error 也不是 Belnap 四值里的“矛盾”。** Belnap–Dunn 四值逻辑（first-degree entailment，FDE）[1][10] 有一个值 B 表示“既有证据说真，又有证据说假”。把引擎的 error 映为 B、absent/unknown 映为“无信息”N，与 Belnap 的 `and` 恰有 4 处冲突：`(absent, error)`、`(unknown, error)` 及其对称，引擎给 error，Belnap 给 F（因为 $N\wedge B=F$）。另外，Belnap 的 B 位于信息序的顶端，而引擎的 error 可以被 `false and e` 吸收掉，可见它并不携带“比 false 更多”的信息。更准确的看法是：在联结词层面，error 与 absent、unknown 同属底层；三者的区分是一个**独立的诊断维度**。本书不展开 Belnap 代数。

### 3.6　引擎的运算表

下表把引擎文档的运算规则逐条列出，`u`、`a`、`e` 分别为 unknown、absent、error。

| 运算 | 引擎结果 | 依据 | 视三种非 known 为同一个 $\mathsf U$ 时 |
|---|---|---|---|
| `e and false` | false | `semantics.md:26` | $\mathsf U\wedge\mathsf F=\mathsf F$ |
| `false and u` | false | `semantics.md:26` | $\mathsf F\wedge\mathsf U=\mathsf F$ |
| `true and u` | unknown | `semantics.md:26` | $\mathsf T\wedge\mathsf U=\mathsf U$ |
| `u and a` | unknown（按最重） | `semantics.md:26` | $\mathsf U\wedge\mathsf U=\mathsf U$ |
| `e or true` | true | `semantics.md:27` | $\mathsf U\vee\mathsf T=\mathsf T$ |
| `a or u` | unknown | `semantics.md:27` | $\mathsf U$ |
| `a or e` | error | `semantics.md:27` | $\mathsf U$ |
| `not a`、`a > 1`、`a == 3`、`3 + a` | absent | `semantics.md:28` | 严格传播 |
| 函数调用：任一参数非 known | 按最重状态合并，函数体不执行 | `semantics.md:91` | 严格传播 |
| `$if`：条件非 known | 两支同值取该值，否则取条件的状态 | `semantics.md:37-40` | 单条件的局部补全 |
| `$default` | 只替换 absent/unknown，error 不回退 | `semantics.md:66` | 非单调 |

`and`/`or` 那几行“不论其余操作数的状态和位置”，就是强 Kleene 的吸收；比较、算术和函数是严格传播（弱规则式）。把三种非 known 都投影成 $\mathsf U$ 后，引擎的 `and`/`or` 与强 Kleene 在全部 $5\times5\times2=50$ 个组合上逐格一致（真实解释器导出的运算表与报告 02 第 1 节的形式模型逐格一致，见 `verification/sim/a1/laws.out`；本章脚本第 6 段按 `semantics.md` 的文字规则重做一遍，不一致格数为 0）。实现上，`and`/`or` 在 [Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) `Interpreter.java:369-377` 逐个浅求值操作数，“遇到已知吸收元立即返回”。

### 3.7　在状态标签上不成立的代数律

在“known 与否”这一层，强 Kleene 满足交换、结合、分配、吸收、德摩根律。可引擎的出口还要区分 unresolved 与 error，在这一层上，有几条定律会失败。

**命题 4（状态层的三处失效）。** 把 unknown/absent/error 视为同一个底时，下面三对表达式在所有赋值上结果相同；保留状态标签时，各有反例：

| 定律 | 反例赋值 | 左边 | 右边 |
|---|---|---|---|
| 分配律 $x\wedge(y\vee z)=(x\wedge y)\vee(x\wedge z)$ | $x=$ unknown，$y=$ true，$z=$ error | $u\wedge(T\vee e)=u\wedge T=$ **unknown** | $(u\wedge T)\vee(u\wedge e)=u\vee e=$ **error** |
| 吸收律 $x\wedge(x\vee y)=x$ | $x=$ unknown，$y=$ error | $u\wedge(u\vee e)=u\wedge e=$ **error** | **unknown** |
| `$if c then y else false` 与 `c and y` | $c=$ unknown，$y=$ error | 两支 error 与 false 不同值，取条件状态：**unknown** | $u\wedge e=$ **error** |

（脚本第 6 段；在真实解释器上穷举也得到同样的反例，并确认交换、结合、幂等、双重否定与两条德摩根律在状态层仍成立，见 `verification/sim/a1/laws.out`。）

- **机制**：投影只记“是否 known、known 时是什么值”，在这一层两种写法由强 Kleene 的代数律保证相同；状态标签却取决于 error 在哪一步被丢掉、在哪一步进入合并。分配律左边的 error 先碰上 true 而被吸收，右边的 error 与 unknown 合并，按最重状态胜出；吸收律左边的 error 进入了合并，右边根本没有 $y$；`$if` 在条件非 known 时只取条件的状态，丢掉了分支里的 error，`and` 却把 error 合并进来。
- **证明**：投影与 `and`、`or` 可交换（3.6 节，50 格逐格一致），投影后 `and`、`or` 就是链 $\mathsf F<\mathsf U<\mathsf T$ 上的取小、取大。任何格都满足吸收律，链是分配格，所以前两对在投影后恒等。第三对分三种情形核对：$c=\mathsf T$ 时两边都等于 $y$；$c=\mathsf F$ 时两边都是 $\mathsf F$；$c=\mathsf U$ 时，若 $y=\mathsf F$，`$if` 两支同为 false，得 $\mathsf F$，而 $\mathsf U\wedge\mathsf F=\mathsf F$；若 $y$ 是 $\mathsf T$ 或 $\mathsf U$，两支不同值，取条件的 $\mathsf U$，而 $\mathsf U\wedge y=\mathsf U$。保留状态标签后，表中三组赋值各给出两个不同的出口状态，这就是后半句。∎
- **去掉前提的反例**：前半句的前提是“三种非 known 视为同一个底”，表中三行就是去掉它之后的反例。反例也不只出在 unknown 上。脚本第 6 段穷举 5 种状态的全部赋值：状态标签不同的，分配律 6 组（共 125 组）、吸收律 3 组、第三对 3 组（各 25 组），每组都同时含有两种不同的非 known；只看出口层（resolved 及其值、unresolved、error），不同的是 4、2、2 组，每组都同时含有 error 与一个未决状态（unknown 或 absent），例如分配律在 $x=$ absent、$y=$ true、$z=$ error 时左边 unresolved、右边 error。不含 error 的赋值，改写后出口状态不变。
- **它在引擎里管哪件事**：CLI 计分把 `error`、`incomplete`、`missing` 记为**技术失败**（`objective.py:184`；`selection_common.py:63-66`），`unresolved` 不算；`choose` 在候选的技术失败**计数**多于父版时标 `NEEDS_MEASUREMENT`（`choose.py:202-203`），在未决计数多于父版时标 `NEW_UNRESOLVED`（`choose.py:206-207`）。于是一次“语义等价的重构”（比如 Agent 为了减小描述复杂度 $K$ 把 `$if` 改成 `and`，或者展开一个分配律）可以把某些案例的出口在 unresolved 与 error 之间切换，**从而改变候选的参选资格**，而它的已解析结论一个也没变。

### 3.8　惰性与并行：为什么不读也安全

引擎什么时候真的发出外部调用？[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 的“当前观测如何派发”一节（`authoring.md:143-147`）给出了规则：

- **`and`/`or` 两侧可能同轮派发。** “对于 `a and b`，即使 `a` 随后回答 false，`b` 也可能已提交”（`authoring.md:145`）。实现上，解释器先把所有操作数浅求值，只要有一侧已知是吸收元就立即定值，否则把所有待答的请求一并返回（`Interpreter.java:369-377`）。在值上，这就是**并行与/并行或**（parallel-or）[2]：哪一侧先给出吸收元，哪一侧就定局，与位置无关；代价是另一侧的调用可能白发了。
- **`$if`/`$first` 按守卫分轮派发。** 条件待答时先补条件，条件得到已知值后再补选中分支；未选中的分支零派发（`authoring.md:145`）。条件为终态的非 known（例如 unknown）时，也不为“证明两支同值”去派发分支读取，只用已经存在的回执尝试证明（`Interpreter.java:404-407`）。
- **`$switch` 不惰性。** 选择值不是 known（含待答）时，解释器把所有分支的待答请求与选择值一并返回（`Interpreter.java:432-440`），同轮派发全部分支。实测（`verification/sim/a1/switch.out`）：选择值为 unknown 的三分支 `$switch` 一次派发了 3 个读取；同样逻辑写成 `$if`/`$first` 派发 0 次。文档只承诺 `$if` 和 `$first` 分轮派发。

分轮派发还可以换一个角度看：每一轮“收集待答请求 → 派发 → 传播结果”（`authoring.md:147`），都是在回执库上把信息往上推一步，直到不再有新的必需读取。这正是三值逻辑程序语义里从“全部未知”出发的不动点迭代 [4]；单调性保证这个迭代每一步只会让结论更确定，并保证最小不动点存在 [3]，于是“从空回执库出发一轮轮补读”有一个与派发先后无关的终点。一旦有非单调算子介入，迭代的结果就依赖从哪里出发、途中先拿到了哪些回执。

**推论 1.1（惰性求值的安全性）。** 设出口表达式 $e$ 属于定理 1 的构造范围（不含 `$default`）。若在当前已有的回执下 $e$ 已求得完全已知的值 $v$，则所有尚未派发的读取无论将来答复为何值（known 或任何非 known），$e$ 的值仍为 $v$。

- **机制**：未派发的读取处于“等待中”，在扁平序里是底；任何答复都是它的细化。小世界的案 7、8 就是实例：$B=T$ 或 $D=F$ 已经定了局，另一个事实的读取不发，省下的调用不会换来任何风险。
- **证明**：记当前赋值为 $\sigma$，将来全部答复到齐后的赋值为 $\sigma'$。已有回执的读取在两者中取值相同；等待中的读取在 $\sigma$ 里是底，$\sigma'$ 给它的任何答复都在它之上；所以 $\sigma\sqsubseteq\sigma'$。定理 1 要求每个读取是固定的事实，这里自动满足：参数还在等待的读取本身也在等待，不会被派发；已有的答复在一次运行里不再改变；所以将来派发的每个读取，请求都由已经定下的参数决定。由定理 1 的推论，$\llbracket e\rrbracket\sigma'=\llbracket e\rrbracket\sigma=v$。∎
- **去掉前提（不含 `$default`）的反例**：`$if` 在条件为 unknown、分支还在等待时，返回的是**条件的 unknown**，而不是“等待中”（`Interpreter.java:404-407`）。在定理 1 的范围内这无害，因为 unknown 本来就在底层；可 `$default` 会把这个“暂时的 unknown”当成终态消费掉，给出一个已解析的回退值。等分支的回执后来出现（来自同次运行的另一个出口，或者冻结回执库里别的候选测过的读数），同一个出口就会得到另一个已解析的值。4.3 节给出在真实引擎上复现的四行表。

### 3.9　出口状态

每个出口先求 `applies_when`（缺省为 true），再求 `value`，然后归入五种状态之一（`semantics.md:114-128`）：

| 出口状态 | 条件 | CLI 计分时 |
|---|---|---|
| resolved | `applies_when` 为 true，值及其内部成员全部是 known | 按值判正/判负 |
| unresolved | `applies_when` 为 absent 或 unknown；或值里有 absent、unknown 而没有 error | 未决：正例计 FN，负例按 $w_{FP}$ 收费 |
| error | `applies_when` 或值里有 error | 技术失败 |
| not_applicable | `applies_when` 为已知 false | 不求值，也不为这个出口派发读取 |
| incomplete | 所需的读取还没有答复，或执行预算、期限用尽 | 技术失败 |

注意 `incomplete` 不是 unknown。冻结重放禁止派发，缺回执的读取只会让出口落在 `incomplete`，不会被猜成任何值；CLI 把它与 error 一起记为技术失败（`objective.py:184`），与未决分开计数。这对应定理 1 的要求：真正的“尚未得知”必须是一个**不可被分支、不可被 `$default` 捕获**的底，否则重放结果就会依赖“缺了什么”。并行编程里的 LVars 有同样的约定：冻结之后再读，要么得到与不冻结相同的答案，要么报错，绝不给出第三种答案 [9]。各出口互不影响，一个出口为 error 或 incomplete 不改变其他出口（`semantics.md:128`）。

---

## 4　陷阱诊所

### 4.1　陷阱一：“读不出来就当没有，这是保守做法”

**直觉说法。** 模型拿不准，就当它没看到；宁可漏判，不可误判。

**为什么听起来对。** 对一个**正极性**的证据读数（“看到破洞 → 卖方有责”），把 unknown 当成“没看到”确实只会减少判正，精确率不会因此下降。引擎的迭代手册也这样用：成证档 `proof` 取 `tau_yes=0.65, tau_no=0.80`，“用 `$default` 的 `if_unknown: false` 得到 `proof`”（[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) `ITERATION.md:28`）。在这个位置，“当否”就是保守。

**数字反例。** 保守与否取决于极性。小世界的 $(D=T, B=U)$ 格里，$B$ 在 `not` 下面，“当否”等于默认“不是买家造成的”，两案都判责，格内代价 2；反方向默认只需代价 1（2.4 节）。“未知一律当否”在八个案例上 $L=3$，比只把 $B$ 的未知当成 T 的 $L=2$ 贵一个 FP 减一个 FN 的差。第 1 节的关键词守卫是同一个陷阱的另一种面目：没有文本的案例被当成“文本里没有这些词”，专项读取从未触发。

**正确做法。**

1. 读取点保留 unknown（以及 absent），让它沿着规则传播，出口自然落到 unresolved。
2. 在**出口**用一条显式的 `$default` 收口，回退值按“该出口未决人口的正例占比 $q$ 与 $w_{FP}/(w_{FP}+w_{FN})=2/3$ 的比较”来定：$q>2/3$ 取判正，$q<2/3$ 取判负。$q$ 需要在足够多、未被用来挑选的案例上估计（[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)）。
3. 业务允许转人工时，保留未决交人工，并给人工一个价格（练习 L2）。
4. 如果确需在读取点下默认，写下它在每一处引用中的极性。`ITERATION.md:35` 的 `suspect and not proof` 守卫是一个可以接受的例子：`proof` 的 unknown 回退成 false 之后，`not proof` 为 true，守卫打开，案例进入专项读取。这里默认值决定的是“要不要再花一次调用去看”，而不是直接决定判责结论。

```json
"decisions": {
  "liable": {
    "$expr": {"$default": "=features.D and not features.B", "if_unknown": false},
    "type": "Bool"
  }
}
```

上面这段把默认值放在出口所依赖的那一条判定上，`features.D`、`features.B` 保持各自的四态。

### 4.2　陷阱二：“逻辑上等价的改写不会改变行为”

**直觉说法。** 两个表达式真值表相同，换哪个写都一样。Agent 为了压缩描述复杂度、合并重复分支做的等价改写，可以不必重新验证。

**为什么听起来对。** 在二值逻辑里，等价就是等价；绝大多数案例的读数都是 known，改写前后这些案例的结论确实一个不变。

**数字反例。** 两类。

- **丢掉可定的值**（定理 2(b)）：`$if c then X else X` 在 $c=$ unknown、$X=$ true 时得 true；改写成 `(c and X) or (not c and X)` 后得 unknown。一个已解析的判正变成未决，正例因此从 TP 变成 FN，候选的未决数也随之上升，可能触发 `NEW_UNRESOLVED`。
- **改变状态标签**（命题 4）：分配律在 $(x,y,z)=(\text{unknown},\text{true},\text{error})$ 时把 unresolved 变成 error；吸收律在 $(x,y)=(\text{unknown},\text{error})$ 时同样如此；把 `$if c then y else false` 改写成 `c and y`，在 $(c,y)=(\text{unknown},\text{error})$ 时出口从 unresolved 变成 error。每多一个这样的案例，技术失败计数就多 1；只要候选的计数因此超过父版，`choose` 就以 `NEEDS_MEASUREMENT` 把它排除（`choose.py:202-203`）。反方向的改写则可能把 error 藏进 unresolved，让一次真实的服务故障看起来像业务上的“读不准”。

**正确做法。** 改写之后，在同一批冻结回执上把新旧两版各重放一次，**逐案对比每个出口的 status**，而不只是对比已解析的值或汇总后的精确率、召回。`choose` 对“非计分出口”会逐案检查父版有可用值而候选没有的情形（`choose.py:185-196`，排除理由 `NEW_TECHNICAL_OUTPUT`），但对计分出口只比较计数；计数相同不代表案例集合相同，一个案例变成 incomplete、另一个案例的 error 恰好修好，计数会抵消。写规则时优先让同一个可能未知的读数只在一个 `$if`/`$first` 处分叉。

### 4.3　陷阱三：“把 error 也回退成默认值，系统更稳”

**直觉说法。** 线上偶尔有调用失败，与其让出口报 error，不如统一回退成一个保守结论，业务方看到的永远是完整的答复。

**为什么听起来对。** 可用性看起来提高了；技术失败计数归零，候选也不会再因 `NEEDS_MEASUREMENT` 被排除。

**数字反例。** 设小世界里 $B$ 的读取服务在八个案例上全部失败，$B=$ error。按引擎规则（脚本第 10 段）：案 8 因 $D=F$ 被吸收，仍为 false；其余七例都是 error（例如案 6：`true and not e` = `true and e` = error；案 7：`u and e` 按最重状态得 error）。三种处理的成绩：

| 处理 | TP | FP | FN | 技术失败 | 引擎口径 $L$ |
|---|---|---|---|---|---|
| 引擎实际行为：error 不回退 | 0 | 0 | 4 | 7 | 10 |
| 假如 error 也回退成 false | 0 | 0 | 4 | 0 | 4 |
| 假如 error 也回退成 true | 4 | 3 | 0 | 0 | 6 |

第一行 $L=10$：四个正例计 FN 共 4，三个技术失败的负例各按 $w_{FP}=2$ 收费共 6。技术失败 7 例使候选立刻被标出。第二行看上去是一个“正常而保守”的程序，$L=4$ 与第 2.3 节保留未决做法的代价相同；一次服务故障就这样变成了一批“正常的业务结论”，没有任何计数提醒你服务坏了。第三行同理，只是方向相反。

**正确做法。** 引擎的 `$default` 在设计上就不回退 error（`semantics.md:66`；`authoring.md:192`：“error 不回退”）。保持这一点：技术失败走重试与修配置，业务未知走 `$default` 或人工。按最重状态合并只是“报告时谁优先”，error 胜出不表示“信息更多”，也不应被当作一个可以兜底的值。

**延伸：`$default` 的位置。** 定理 1 说 `$default` 之上的所有结论都失去“补读不翻转”的保证。放在内层，受影响的就是它上面的整棵表达式；即使放在出口，只要它的操作数里有“守卫可能非 known、分支含读取”的 `$if`/`$first`，也会出事。下面这个程序可以在真实服务上复现（`verification/sim/a1/demo.out` 的前四行）：

```
O1 = $default($if features.u then effects.r1.v else effects.r2.v, if_unknown: false)
O2 = effects.r1.v and effects.r2.v
```

其中 `features.u` 是 `$unknown`，两个 HTTP 读取 `r1`、`r2` 都会答 true。

| 运行方式 | O1 |
|---|---|
| 允许派发，只请求 O1 | resolved **false** |
| 允许派发，同时请求 O1 和 O2 | resolved **true** |
| 冻结，使用上一行留下的回执，只请求 O1 | resolved **true** |
| 冻结，无回执，只请求 O1 | resolved **false** |

第一行：条件 unknown，分支还在等待，`$if` 不为证明两支同值去派发读取，返回条件的 unknown；`$default` 把它回退成 false。第二行：O2 需要 r1、r2，它们被派发并答复 true，`$if` 的两支同值，O1 得 true。第三、四行说明冻结重放的结果取决于回执库里有什么。CLI 的回执库按案例累积**所有**候选测过的读数（`cli/iteration/runtime.py:189-192`），所以一个候选在冻结评估里看到的信息，可能多于它单独上线时自己会取得的信息。同一个出口，两个已解析的值，互相翻转。

---

## 5　回到引擎

### 5.1　概念 ↔ 机制 ↔ 杠杆

| 本章概念 | 引擎机制（文件:行号） | 可拉的杠杆 |
|---|---|---|
| 四态值与原因码 | known/absent/unknown/error 及来源（`engine/docs/semantics.md:5-16`）；等待中不是值状态（`:18`） | 让调用方对“没有材料”省略输入（得 absent），不要传空串冒充 known；读出 `reasons` 区分补救路径 |
| 强 Kleene `and`/`or` | 已知吸收元不论位置定值，否则按最重状态合并（`semantics.md:26-27`；`Interpreter.java:369-377`） | 把最可能给出吸收元的廉价事实放进合取/析取，结论常可不等另一侧 |
| 严格算子 | `not`、比较、算术、函数任一操作数非 known 即按最重状态合并（`semantics.md:28, 91`） | 不要指望函数“容忍”缺失；需要容忍时显式分支 |
| `$if` 同值合流 | 条件非 known 时两支同值取该值（`semantics.md:37-40`；`Interpreter.java:390-408`） | 同一未知读数只在一处分叉；用 `$if` 而非 `(c and X) or (not c and X)` |
| `$default` | 只替换 absent/unknown，error 不回退；唯一非单调算子（`semantics.md:66`；`authoring.md:173, 192`） | 放在出口；回退值按未决人口的 $q$ 与 $2/3$ 比较选择 |
| 读取参数非 known 不派发 | 请求引用的值不是 known 时读取不派发，按参数状态合并（`semantics.md:84`；合并哪些参数随求值路径而变，见报告 02 的 1.2 节） | 上游缺材料时下游读取自动省掉，不必另写守卫 |
| 出口状态 | resolved / unresolved / error / not_applicable / incomplete（`semantics.md:114-128`） | 用 `applies_when` 把不适用的案例直接排除，零派发 |
| 派发分轮 | `and`/`or` 可能同轮派发；`$if`/`$first` 按守卫分轮（`authoring.md:143-147`） | 昂贵读取放进 `$if`/`$first` 的分支，守卫用廉价读数或输入结构 |
| `$switch` 不惰性 | 选择值未定时同轮派发全部分支（`Interpreter.java:432-440`） | 载体路由写成 `$if`/`$first` 而不是 `$switch` |
| 全分母代价 | 未决、技术失败的负例按 $w_{FP}$、正例按 $w_{FN}$ 收费（`cli/iteration/objective.py:107-125`）；`classify` 区分 unresolved 与 technical（`:176-202`） | 弃权在代价上永远不比猜便宜；不要用未决刷精确率 |
| 参选资格 | `NEEDS_MEASUREMENT`（技术失败数多于父版）、`NEW_TECHNICAL_OUTPUT`、`NEW_UNRESOLVED`（未决数多于父版）（`cli/iteration/choose.py:199-216`） | 改写后先查两项计数是否上升，再逐案比状态 |
| 成证档的读取点默认 | `proof` 用 `if_unknown: false`（`ITERATION.md:28`）；守卫 `suspect and not proof`（`ITERATION.md:35`） | 读取点默认只用于正极性证据或决定派发的守卫 |
| 遮蔽成类型化 unknown | `ablate` 把 effect 一律遮成 `$unknown:'ablation'`，Bool feature 默认遮成 false，`--bool-mode unknown` 时也遮成 unknown（`cli/iteration/ablate.py:166-167`） | 遮成 unknown 的单元经 Kleene 传播变成未决，按 $w_{FP}$ 计价；读 `ablate` 的 $\Delta L$ 时记得这一项 |

### 5.2　主路径与专项工具

**主路径**上，本章的结论由三处代码执行：`objective.py` 的全分母代价把未决和技术失败留在分母里；`choose.py` 的资格检查用 `NEW_UNRESOLVED` 和 `NEEDS_MEASUREMENT` 排除未决或技术失败变多的候选；`judge` 的盲测在同一口径上计 $L$。冻结重放禁止派发，缺回执只给 `incomplete`。

**已存在但不在主路径上的专项工具**里，与本章相关的有：`ablate`（零调用遮蔽单元，`--bool-mode` 选择 Bool 特征遮成 false 还是 unknown）；`demand`（在冻结材料上回放候选，列出仍在等待的读取，即“候选需要哪些新测量”，`cli/iteration/README.md:26`）；`fragility`（不重读，只移动解码门槛，找出答案挂在门槛附近的脆弱案例，`cli/iteration/README.md:47`）。`demand` 列出的是第一波阻塞读取，不是总调用数的上界：`$if` 的分支要等条件答复后才会在下一波出现。

### 5.3　机制与理论不一致、尚未解决之处

1. **`$default` 非单调，冻结重放可能不等于上线。** 同一程序在“共享回执库的冻结重放”与“单独上线运行”上可以给出不同的已解析结论（4.3 节的四行表；仓库测试 [RuntimeSemanticsTest.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/test/java/dsl/runtime/RuntimeSemanticsTest.java) `RuntimeSemanticsTest.java:324` 把“另一个出口取得的分支回执可以让未定守卫得到结论”作为设计行为固定下来，那条测试本身只涉及 unresolved 变 known，仍是单调的）。只要 `$default` 的操作数里有守卫可能非 known、分支含读取的 `$if`/`$first`，`choose`/`ablate`/`judge` 在共享冻结库上的比较就可能高估候选上线后的可解析率。另一处在读取的阻断规则：必需参数里有“只来自输入”的非已知值时，读取立即定值，而“只来自输入”按依赖集判断，依赖集随哪些读取已有答复而变。即便路径上没有 `$if`，`$default` 也可能因此翻转；不含 `$default` 时，未决与技术失败的划分也会变（报告 02 的 1.2 节破口二；第 3 章命题 C）。`demand` 发现不了这些情形，因为在线运行里该出口有值或是 unresolved，不是 incomplete，不产生阻塞读取。实验中是否实际发生过，仓库未提供数据。
2. **`yes_no_at_least@1` 的“是”优先。** 解码先判 $P(\text{yes})\ge\tau_{\text{yes}}$，不成立才判 $P(\text{no})\ge\tau_{\text{no}}$，否则 unknown（[ChoiceDecoder.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/service/src/main/java/dsl/provider/ChoiceDecoder.java) `ChoiceDecoder.java:329-335`），不校验 $\tau_{\text{yes}}+\tau_{\text{no}}>1$。疑似档取 $\tau_{\text{yes}}=0.08$、$\tau_{\text{no}}=0$（`ITERATION.md:29`）：因为 $P(\text{no})\ge0$ 恒成立，这个读数从构造上就**永远不会给 unknown**，是一个二值读数；而 $P(\text{yes})=0.12$、$P(\text{no})=0.85$ 这样明显偏否的答复会解码为 true，此时的 true 只表示“未被排除”。阈值的选法留给[第 4 章](vol2-ch04-signal-detection-and-calibration.md)。
3. **`$switch` 不惰性。** 选择值未定时同轮派发全部分支（3.8 节），与 `$if`/`$first` 不对称；文档没有写明。同一逻辑写成 `$switch` 还是嵌套 `$if`，会得到不同的调用数和不同的出口状态。
4. **严重度可被观测。** `if_absent` 与 `if_unknown` 取不同回退时，补全一个 unknown 可能使出口在两个已解析值之间切换（3.5 节命题 3）。文档没有声明这一点。

---

## 6　练习与完整解答

### 练习 L1（概念直觉）

对下列 8 个表达式，按引擎规则写出当前结果，并判断：把其中的非 known 值补读成任意 known 值之后，结果**是否一定不变**。记号：`u`、`a`、`e` 为 unknown、absent、error；`X` 是一个已知为 true 的表达式。

1. `e and false`
2. `true and u`
3. `a or e`
4. `not a`
5. `$if u then X else X`
6. `$default(u and a, if_unknown: true)`
7. `$if u then true else false`
8. `$default(e or u, if_unknown: false)`

**解答。** 逐条推（脚本第 7 段枚举了每个非 known 补成 true/false 后的全部可能结果）。

| # | 当前结果 | 依据 | 补读后一定不变？ |
|---|---|---|---|
| 1 | false | `and` 有已知 false 即 false，不论另一侧是 error（`semantics.md:26`） | **是**。false 是吸收元，属于定理 1 的范围 |
| 2 | unknown | `true and u`（`semantics.md:26`） | 否，`u` 补成 true/false 时结果随之变；这是细化，不是推翻 |
| 3 | error | 没有吸收元，按最重状态合并，error 最重（`semantics.md:27`） | 否；不是 known，谈不上“推翻” |
| 4 | absent | 严格传播（`semantics.md:28`） | 否；同上 |
| 5 | `X` 的值 true | 两支是同一个表达式，直接取该值（`semantics.md:39`） | **是**。不论 `u` 补成什么，选中的都是 `X` |
| 6 | **true** | `u and a` 按最重状态合并为 unknown，被 `if_unknown` 回退成 true | **否**。`u` 补成 true：`true and a` = absent，不在 `if_unknown` 管辖内，出口变成 absent（unresolved）；`u` 补成 false：`false and a` = false。一个已解析的 true 在补读后变成未决或 false |
| 7 | unknown | 两支不同值，取条件的状态（`semantics.md:40`） | 否；它等价于 `u` 本身 |
| 8 | error | `e or u` 按最重状态为 error；`$default` 不回退 error（`semantics.md:66`） | 否；若服务恢复、`e` 重读成 true，结果变 true |

要点：在已经是 known 的三项（1、5、6）里，只有第 6 项会被补读推翻，原因是它含 `$default`；第 1、5 项属于定理 1 的单调范围。第 6 项同时演示了命题 3：补全 unknown 之后露出了较轻的 absent。

### 练习 L2（计算推导）

在第 2 节的小世界上追加两个案例：案 9、案 10，都是 $(D=T,\ B=U)$，参考结论都是有责。

(1) 重算三种做法（保留未决、未知一律当否、只把 $B$ 未知当“是买家造成”）的 TP、FP、FN、未决数与引擎口径 $L$（$w_{FP}{:}w_{FN}=2{:}1$）。

(2) $(D=T,B=U)$ 格现在的正例占比 $q$ 是多少？$w_{FP}{:}w_{FN}$ 取多少时，“$B$ 未知当否”（即该格判责）才是该格的最优默认？写出一般推导。

(3) 若业务允许“转人工”，每例人工复核的价格为 $c_M$（与 $w_{FP},w_{FN}$ 同单位），未决交人工何时成为该格的最优处置？

**解答。**

(1) 案 9、10 在三种做法下分别为：保留未决得 $T\text{ and not }U=\mathsf U$；未知当否得 $T\text{ and not }F=\mathsf T$；$B$ 未知当 T 得 $T\text{ and not }T=\mathsf F$。在第 2.3 节的基础上累加（脚本第 8 段用仓库的 `objective.classify` 逐案记账）：

| 做法 | TP | FP | FN | 未决 | 精确率 | 召回 | $L$ |
|---|---|---|---|---|---|---|---|
| 保留未决 | 2 | 0 | 4 | 5 | 2/2 | 2/6 | $4+1+1=$ **6** |
| 未知一律当否 | 5 | 1 | 1 | 0 | 5/6 | 5/6 | $2\times1+1=$ **3** |
| 只把 $B$ 未知当 T | 2 | 0 | 4 | 1 | 2/2 | 2/6 | $2+1+1=$ **4** |

保留未决：案 9、10 是未决正例，各计 FN、各付 1，$L$ 从 4 升到 6。未知当否：案 9、10 成为 TP，$L$ 仍为 3。只把 $B$ 未知当 T：案 9、10 被判不判责，成为 FN，$L$ 从 2 升到 4。**排名变了**：在八个案例上最便宜的做法，现在比“未知当否”贵。

(2) 格内现在有案 3（+）、5（−）、9（+）、10（+），$q=3/4$。格内总代价：判责 $w_{FP}\times1=2$，不判责 $w_{FN}\times3=3$，保留未决 $2+3=5$。

一般推导：对格内每个案例，判责的期望代价为 $w_{FP}(1-q)$（负例被误判），不判责为 $w_{FN}q$（正例被漏判）。判责严格更优当且仅当

$$
w_{FP}(1-q) < w_{FN}\,q
\iff \frac{w_{FP}}{w_{FP}+w_{FN}} < q .
$$

$q=3/4$ 时条件为 $w_{FP}/(w_{FP}+w_{FN})<3/4$，即 $w_{FP}<3w_{FN}$，也就是 $w_{FP}{:}w_{FN}<3{:}1$。脚本第 8 段逐一核对：$1{:}1$（保本点 1/2）与 $2{:}1$（保本点 2/3）下判责更优；$3{:}1$ 时每例代价都是 $3/4$，打平；$4{:}1$（保本点 4/5）时不判责更优。所以在实验采用的 $2{:}1$ 下，这个格子的最优默认已经是“$B$ 未知当否”。与 2.4 节对比：同一个格子，$q$ 从 1/2 变成 3/4，最优默认就换了边。这正是 2.6 节提醒的拟合风险：默认值取决于格内的正例占比，而这个占比要靠足够多的独立案例来估计。

(3) 人工复核对每例收 $c_M$，并假设人工判对。转人工严格优于两种确定性处置，当且仅当

$$
c_M < \min\{\,w_{FP}(1-q),\ w_{FN}\,q\,\} .
$$

代入 $q=3/4$ 与 $2{:}1$：$\min\{2\times\tfrac14,\ 1\times\tfrac34\}=\min\{\tfrac12,\tfrac34\}=\tfrac12$。每例人工成本低于半个 FN 的代价时，转人工最优。注意引擎的计分口径里没有“人工”这一项：未决的代价是 $w_{FP}(1-q)+w_{FN}q$，等于把两种确定处置的代价相加（这里每例 $5/4$），永远不会是最小值。如果业务真的有人工兜底，需要在业务层另行核算，而不能指望引擎的 $L$ 反映它。

### 练习 L3（真实架构决策）

一个候选为了提高召回，在某条读取外面包了 `$default(..., if_unknown: true)`。父版是 P0（可见集 `visible` 450 例上 TP 38、FP 7、FN 58，`03-iteration-experiments-postmortem.md:70`）。在可见集的冻结重放上，候选的召回上升，且没有新增未决。是否采用？请设计最小核查：写清每一步看什么数、什么结果对应什么决定，以及为什么“只看可见集分数”不够。

**解答。**

**决策：不直接采用；先做三步核查，通过后按标准的盲测门禁送审。**

**为什么“只看可见集分数”不够。** 有三条理由。其一，`$default` 是非单调算子（定理 1 的反例），它之上的结论没有“补读不翻转”的保证。其二，可见集的冻结重放用的是共享回执库，其中可能有别的候选测过、这个候选单独上线时不会自己去取的读数（4.3 节）；在这种情况下可见集分数系统性地高估了上线后的可解析率与正确率。其三，这个回退值是看着可见集的标签挑出来的，可见集上的收益有选择乐观（[第 7 章](vol3-ch07-generalization-mdl-and-risk-windows.md)）。“没有新增未决”也不是好消息：`$default` 恰好把 unknown 全部抹掉，`NEW_UNRESOLVED` 这道闸对它天然失效。

**第一步：结构检查（零调用）。**

- 看什么：这条 `$default` 的操作数里，是否含有“条件可能非 known、分支里含 `$read`”的 `$if`/`$first`。再列出被包住的这个读数在程序里的**所有引用处**及其极性（是否出现在 `not` 下面）。
- 判读：若不含这种 `$if`/`$first`，4.3 节的翻转机制不存在，可以跳过第二步。若含，必须做第二步。若这个读数在某处出现在 `not` 下面，`if_unknown: true` 在那里会**减少**判正，需要在第三步分别核算。

**第二步：单独上线式运行，对比冻结结果（花调用）。**

- 做什么：只取可见集上 `$default` 实际触发、且改变了出口的案例（不必跑全集），把候选**单独**按上线方式运行：允许派发，回执库只含它自己在这次运行中取得的读数，不共享别的候选的回执。所需调用数约为“触发案例数 × 每例需派发的读取数”，从真实调用预算 $B$ 中支出。
- 看什么：逐案对比出口的 status 与 value，统计“冻结为 resolved、单独运行为 unresolved 或另一个值”的案例数 $m$。
- 判读：$m=0$，冻结结果可信，进入第三步。$m>0$，用单独运行的输出重算这批案例的 TP、FP 与 $L$；若重算后收益消失，放弃这个候选；若仍有收益，在第三步里用重算后的数字。

**第三步：改成出口默认，按格内正例率定值。**

- 做什么：把读取点的 `$default` 去掉，改为在计分出口外包一层 `{"$default": …, "if_unknown": …}`，回退值留到下面按数据定。在可见集上找出“出口原本未决、加了默认后改变输出”的案例，记其中正例数 $a$、负例数 $b$。
- 看什么：$\Delta L = w_{FP}b - w_{FN}a = 2b - a$；边际精确率 $\hat q=a/(a+b)$，与 $2/3$ 比较；同时看合入父版后的精确率与召回能否满足双 $0.8$ 门槛。
- 一组示意数字（脚本第 9 段，非实验数据）：设回退成 true 后改变输出的有 9 例，其中 $a=7$、$b=2$。则 $\Delta L=2\times2-7=-3$，$\hat q=7/9\approx0.778>2/3$，取 `if_unknown: true`。合入 P0 后可见集精确率 $45/54=5/6\approx0.833$，召回 $45/96\approx0.469$。但 $7/9$ 的单侧 95% Clopper–Pearson 下界只有 0.450，低于 $2/3$；若真实正例率恰好等于保本点 $2/3$，9 例里出现至少 7 个正例的概率仍有 0.377。也就是说，可见集上的这个优势在统计上还站不住。
- 判读：$\hat q>2/3$ 且 $\Delta L<0$ 时，采用出口默认 true；$\hat q<2/3$ 时，出口默认改为 false 或保留未决交人工；$\hat q$ 接近 $2/3$ 时，两者代价相近，选择对 $K$ 更小、对双门槛更有利的一侧。无论哪种，接下来都要按迭代手册的门禁送盲测：`judge blind STATE 候选 --parent 冠军 --fixed --max-gap g --verdict-only` 同时满足结论不是 `CONTRACTS`、落差不超限、代价未增三条（[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) `ITERATION.md:299`）；候选按原样执行的盲测总代价 $L$ 高于冠军时不采用（`ITERATION.md:307`）。

**为什么不选其他方案。** “直接采用”会把可能虚高的 visible 收益带进冠军，而且一旦冻结库与上线不一致，没有任何计数会报警。“删掉 `$default`、保留未决”会让未决数回到父版之上，被 `NEW_UNRESOLVED` 排除，在代价上也一定更贵（未决的代价等于两种确定处置之和）。“保留读取点默认、只做盲测”省掉了前两步的成本，但盲测只回答“这一版在 check 上是否不更差”，回答不了“这个结论会不会因为后来补读到的回执而翻转”；第一步的结构检查是零调用的，没有理由省。

---

## 本章小结 · 下一章

- 读不出来有三种来历：没有材料（absent）、定不下来（unknown）、调用失败（error）；另有“还没有答复”的等待，出口为 incomplete。它们对应换载体或补材料、换问法或阈值、重试或修配置、补测量四种不同的补救。
- 强 Kleene 三值逻辑的规则是“U 换成 T、F 各算一次，相同取之”。`and` 遇 F、`or` 遇 T 一票定局。在信息序上它是单调的：已经定了的结论，补读不会推翻（定理 1）；这是惰性派发与冻结重放的安全基础。
- Kleene 求值可靠但不完备；每个未知只出现一次时恰好精确（定理 2）。同一个未知读数被引用两次，等价写法可能丢掉可定的值。
- 引擎的四态在 `and`/`or` 上就是强 Kleene；严重度 absent < unknown < error 只是报告优先级，不是信息序；分配律、吸收律与 `$if`/`and` 互换在状态标签上会失效，从而改变技术失败计数和参选资格。
- 在全分母代价下弃权永远不比猜便宜，三值逻辑的价值是“让需要决定的格子被看见”。默认值应当在出口显式地按 $q$ 与 $w_{FP}/(w_{FP}+w_{FN})=2/3$ 的比较来选；`$default` 是唯一的非单调算子，它的位置决定了“补读不翻转”在哪里失效。

本章把“一个读数是否读得出来”当成给定的。下一章问更前面的问题：一道题应该问多大？当规则需要比较订单端与实物端的同一属性时，为什么要拆成两端各自提取、再由确定性规则比较，而不是让模型直接回答“是否不符”？见 [第 2 章](vol1-ch02-expressiveness-and-factorization.md)。

---

## 参考文献（仅列已核实条目）

1. Dunn, J. M. (1976). Intuitive semantics for first-degree entailments and "coupled trees". *Philosophical Studies*. DOI: 10.1007/bf00373152.
2. Plotkin, G. D. (1977). LCF considered as a programming language. *Theoretical Computer Science*. DOI: 10.1016/0304-3975(77)90044-5.
3. Tarski, A. (1955). A lattice-theoretical fixpoint theorem and its applications. *Pacific Journal of Mathematics* 5. DOI: 10.2140/pjm.1955.5.285.
4. Fitting, M. (1985). A Kripke-Kleene semantics for logic programs. *Journal of Logic Programming*. DOI: 10.1016/s0743-1066(85)80005-4.
5. Codd, E. F. (1979). Extending the database relational model to capture more meaning. *ACM TODS*. DOI: 10.1145/320107.320109.
6. Codd, E. F. (1986). Missing information (applicable and inapplicable) in relational databases. *SIGMOD Record*. DOI: 10.1145/16301.16303.
7. Libkin, L. (2016). SQL's Three-Valued Logic and Certain Answers. *ACM TODS*. DOI: 10.1145/2877206.
8. Libkin, L., Peterfreund, L. (2023). SQL Nulls and Two-Valued Logic. *PODS*. DOI: 10.1145/3584372.3588661.
9. Kuper, L., Turon, A., Krishnaswami, N. R., Newton, R. R. (2014). Freeze after writing: quasi-deterministic parallel programming with LVars. *POPL*. DOI: 10.1145/2535838.2535842.
10. Jakl, T. (2026). Four Imprints of Belnap's Useful Four-Valued Logic in Computer Science. *Studia Logica*. DOI: 10.1007/s11225-026-10230-3.

说明：Kleene 三值逻辑的原始出处、Belnap 1977 的书章与 Scott 1970 的信息序原文，在本书文献核实中未取得可核对的元数据或原文，故不列入；正文中的相应定理按通行表述给出。
