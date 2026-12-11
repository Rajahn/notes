# 第 3 章　故意写弱的语言：效应层级、测量身份与零调用反事实

> **本章回答的工程问题**：要让“改一处规则后，不花一次外部调用就知道全部案例会怎样”成立，语言必须放弃什么？放弃之后哪些保证是真的，哪些只是近似？
>
> **前置**：[第 1 章](vol1-ch01-three-and-four-valued-logic.md)的定理 1（单调性 ⇒ 定值稳定），以及“`$default` 是语言里唯一的非单调算子”。**读完能做的不同选择**：新增一条读取时，你能判断该把它写进已有面板、写成独立读取，还是写在 `$if` 守卫后面，并说清三种写法各自对调用数、回执复用和归因的后果；你也会知道冻结重放给出的数字在什么条件下可以直接当作上线结果，什么条件下必须抽样实跑核对。

---

## 1　工程困境：52 份程序、两百多秒和 0.71 秒

V8 那一轮自治演化跑到中段，`dossier` 的记忆库里已经归档了 52 份完整程序。每开始新一轮，`dossier` 都要把这 52 份程序在开发集的全部案例上重放一遍，才能重新算出谁在前沿、哪些分支是半成品、哪些模块可以合并。第一版实现每次冷重放要 210–274 秒；第二版加了 `MEMORY_DIR/eval_cache/` 增量缓存，同样的工作热运行只要 0.71 秒（[复盘文档](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/03-iteration-experiments-postmortem.md) 4.2 节缺陷 C）。按两端相除，提速约 296–386 倍（$210/0.71\approx296$，$274/0.71\approx386$）。

这组数字里最该注意的不是倍数。冷重放那 210–274 秒里，外部模型调用次数是 0；热运行的 0.71 秒里也是 0。文献与架构文档把这件事写得很直白：跨分支重组、阈值网格扫描、多列终端 Bool 特征投影，全部 0 外部模型调用（[原文](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/docs/design-and-iteration/02-literature-and-nesy-gepa.md) 2.2 节第 2 条）。慢的那 200 多秒花在执行服务的求值上，不花钱；省下的是时间。真正值钱的那一层，在缓存出现之前就已经成立：52 份程序、每份数百个案例，重放一遍不用问一次模型。

第二件事发生得更早。早期候选用从开发集（复盘的叫法，即本书的可见集）错案里摘出来的买家口语词拼成 `string.contains_any` 守卫，在检查集（复盘称盲集）上遇到新措辞就大面积失灵，还漏掉了 13%–16% 完全没有买家文本的纯图案例。改用“`P0` 未确诊或低门槛视觉线索”作守卫以后，专项读取只在守卫为真的案例上发生：专项调用 41 次，对比不加守卫的 1,020 次，省了 96%（复盘文档第二节第 4 条；$1-41/1020=0.9598$）。守卫本身的读数早已存在于回执库里，所以这 96% 是净省。

再看一个对照画面。假设不用这门 DSL，而让 Agent 直接用通用脚本语言编排模型调用：它可以写循环，“一直问到模型给出确定回答为止”；它可以先问一句，把回答拼进下一句提示词，现编下一问；它可以按上一步的结果决定调用哪个工具。这样的 Agent 看上去更强，什么都能写。但它立刻丢掉三样东西：

1. **运行前说不出会打多少次调用。** 循环次数取决于模型的回答，下一问的内容取决于上一问的回答，预算 $B=4000$ 次能撑几轮，只能边跑边看。
2. **改一行之后，旧答案能不能用，没人知道。** 改了第一问的措辞，第二问的提示词里嵌的是第一问的新答案；新答案没拿到之前，连该去缓存里查哪个键都不知道。想零调用地预演“改了之后全部案例会怎样”，无从下手。
3. **一个结论错了，说不清是哪条读数的责任。** 提示词是字符串拼出来的，调用链是运行时长出来的，要定位“去掉这一条读数结论会不会变”，得把整条链重跑一遍，而重跑本身又会产生新的随机答案。

这门 DSL 反过来：没有循环、没有递归，问题文本写死在 Binding 里，读取只能用 `$read` 声明，`$if`/`$first` 按守卫分轮派发。它看上去处处受限，写起来也啰嗦。可正是这些限制，换来了上面那三件事：52 份程序零调用重放、41 对 1,020 的惰性守卫、`ablate` 在同一批回执上逐个关闭分支看代价变化。

本章要把这笔交易拆开算清楚：**静态成本上界、改后零调用重放、遮蔽归因，这三件事各自到底依赖语言的哪一条限制？**拆清楚之后你会发现，三条保证里有的是真定理，有的只在附加条件下成立，有的只是近似；而工程上的很多选择，恰恰取决于你是否清楚这些条件。

---

## 2　手算小世界：十个案例、一个回执库、四个案例

本节用三个极小的例子，把调用数、可重放性和归因的不可加性逐案手算出来。每个数都可以用纸笔逐行复现；核对脚本是 [`ch03.py`](../verification/sim/ch03/ch03.py)，输出在同目录的 `ch03.out`，本章其余各节与练习里的数字也在其中。

### 2.1　小世界 A：三种程序的调用账

有 10 个案例。守卫 $g$ 是一个读数，在案例 1、4、8 上为真：

$$g=[1,0,0,1,0,0,0,1,0,0].$$

另有两道专项读取 $r_1$、$r_2$。我们比较三种写法。

**甲：全部预先定好。** 每个案例都读 $r_1$ 和 $r_2$，然后用纯规则组合。哪个案例读什么，只看程序文本就知道，与任何读数的值无关。

**乙：按守卫决定读不读。** 每个案例先读 $g$；$g$ 为真才读 $r_2$。写成 DSL 是：

```json
{
  "decisions": {
    "flag": {"$expr": {"$if": "=effects.g", "then": "=effects.r2", "else": false}, "type": "Bool"}
  }
}
```

**丙：下一问的内容由上一问的答案生成。** 先读“吊牌上印的颜色是哪一种”，再问“实物是否就是〈上一步读到的颜色〉”。第二问的请求里嵌着第一问的答案。

逐案的调用数如下（“乙′”指 $g$ 的回执已经在库里、只需新读 $r_2$ 的情形）：

| 案例 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 合计 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| $g$ | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 3 个真 |
| 甲：读 $r_1,r_2$ | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | **20** |
| 乙：读 $g$，真则读 $r_2$ | 2 | 1 | 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 | **13** |
| 乙′：$g$ 已有回执，只新读 $r_2$ | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | **3** |

逐项算一遍：

- 甲：$10\times 2=20$ 次。运行之前就确定，一次不多一次不少。
- 乙：每案必读 $g$，共 10 次；$g$ 为真的 3 个案例再读 $r_2$，共 3 次；合计 $10+3=13$ 次。运行之前虽然不知道是 13，但能给出**下界 10、上界 20**：每案至少读 $g$ 一次，至多读 $g$ 和 $r_2$ 两次。更重要的是，运行前能列出“可能发出的请求只有这两种”：对案例 $x$，要么是 $g(x)$，要么是 $r_2(x)$。
- 乙′：$g$ 来自已有回执，新增专项只需 3 次。如果不加守卫、对全部案例读 $r_2$，要 10 次，所以省了 $1-3/10=70\%$。阶段 1 的 41 对 1,020 是同一个机制放大到真实人口。

丙的账要换一种算法。第二问的请求不是一个，而是“第一问可能答出几种颜色，就可能有几种第二问”。如果第一问的返回类型是一个含 $m$ 个成员的枚举，那么每个案例的第二问有 $m$ 种可能请求，10 个案例合计 $10m$ 种可能的请求，实际只会用到其中 10 个：$m=5$ 时是 50 选 10，$m=12$ 时是 120 选 10。如果第一问是逐字转录、返回自由文本，可能的请求就根本列不完。

丙的调用**次数**在这个例子里仍然是每案 2 次，可它丢了一样更要紧的东西：**请求本身是谁**。设想改了第一问的措辞。第一问的旧回执全部作废，这在三种程序里都一样；丙特殊在第二问。第二问的回执按“当时嵌进去的颜色”记账，要知道该查哪一条，必须先拿到第一问的新答案，而拿新答案就要一次新调用。所以在“零调用”这个前提下，丙的第二问旧回执一条也用不上；乙就没有这个问题，$r_2$ 的请求只依赖案例本身，与 $g$ 的取值无关，$g$ 怎么改，$r_2(x)$ 的回执都还认得出来。

```mermaid
flowchart LR
  subgraph 甲
    A1[读 r1] --> A3[纯规则]
    A2[读 r2] --> A3
  end
  subgraph 乙
    B1[读 g] -->|g 为真| B2[读 r2]
    B1 -->|g 为假| B3[false]
  end
  subgraph 丙
    C1[读 吊牌颜色] -->|答案嵌进请求| C2[问 实物是否为该颜色]
  end
```

### 2.2　小世界 B：回执库与三种修改

现在把乙当成已经上线跑过一轮的程序。为了能逐案核对，给出 $g$ 的原始读数（这一节把守卫读取叫作测量 $k_1$，专项读取叫作测量 $k_2$）。$k_1$ 是一道是非题，用 `yes_no_at_least@1` 解码：$P(\text{yes})\ge\tau_{\text{yes}}$ 判真；否则 $P(\text{no})\ge\tau_{\text{no}}$ 判假；否则未定（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 117 行）。原程序取 $\tau_{\text{yes}}=0.80$、$\tau_{\text{no}}=0.50$。

| 案例 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| $k_1$ 的 $P(\text{yes})$ | 0.93 | 0.41 | 0.12 | 0.88 | 0.30 | 0.05 | 0.22 | 0.81 | 0.15 | 0.08 |
| $k_1$ 的 $P(\text{no})$ | 0.04 | 0.55 | 0.85 | 0.09 | 0.66 | 0.93 | 0.75 | 0.15 | 0.80 | 0.90 |
| 解码 $g$（0.80 / 0.50） | 真 | 假 | 假 | 真 | 假 | 假 | 假 | 真 | 假 | 假 |
| $k_2$ 回执 | 真 | — | — | 真 | — | — | — | 真 | — | — |

回执库里有：测量 $k_1$ 在 10 个案例上的回执（含原始概率 raw）；测量 $k_2$ 只在案例 1、4、8 上有回执，因为只有这 3 个案例当初走到了 $k_2$。

下面三种修改，请先自己逐案判断“能否零调用重放”，再看答案。

**(i) 只改 $k_1$ 的解码阈值：$\tau_{\text{yes}}$ 从 0.80 改到 0.75。** 解码规则不进入测量身份，只进入读取键（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 118 行）。所以 10 条 $k_1$ 回执的测量身份都没变，只是“按新阈值解码”的那个读取键在库里没有严格匹配。冻结求值开启 `allow_derived_decode` 后，服务从同一测量的 raw 用新阈值重新解码，结果标为 `DERIVED_DECODE`，不当作新回执写入库（[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md) 第 122 行）。逐案看：新阈值 0.75 下，案例 1、4、8 的 $P(\text{yes})$ 是 0.93、0.88、0.81，仍然判真；其余 7 例的 $P(\text{yes})$ 最大是案例 2 的 0.41，仍然不到 0.75，且 $P(\text{no})\ge 0.50$，仍然判假。守卫为真的集合不变，需要的 $k_2$ 回执还是 1、4、8 三条。**10 例全部可重放，0 次调用。**

**(ii) 把守卫放宽，使案例 2 也要读 $k_2$。** 放宽的方式可以是把 $\tau_{\text{yes}}$ 降到 0.40（案例 2 的 0.41 刚好过线），也可以是把规则改成“$g$ 或某个对案例 2 为真的条件”。无论哪种，案例 2 现在走进 `then` 分支，需要 $k_2(2)$，而回执库里没有。冻结求值不派发，于是案例 2 的出口是 `incomplete`；其余 9 例照常得出结果。**9 例可重放，案例 2 缺一条回执。**注意 (i) 和 (ii) 都可以只是“改阈值”，差别不在改了什么，而在改完之后**路径**有没有走到库里没有的地方。

**(iii) 改 $k_1$ 的问题文字。** 问题文本进入测量身份（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 41 行：“HTTP 地址、方法、请求内容、Jev 模型和问题变化都会改变测量身份”）。新 $k_1$ 是一个新测量，10 条旧回执一条也不匹配。守卫待答时，`$if` 只要求补守卫；已有的 $k_2$ 回执在案例 1、4、8 上都是“真”，而 `else` 分支是 false，两支不同值，不能绕过守卫定案。**10 例全部 `incomplete`。**

汇总成一张逐案表（“✓”为零调用可重放，“缺”为出口 `incomplete`）：

| 修改 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 可重放数 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (i) 阈值 0.80→0.75 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10 |
| (ii) 守卫放宽 | ✓ | 缺 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 |
| (iii) 改 $k_1$ 题面 | 缺 | 缺 | 缺 | 缺 | 缺 | 缺 | 缺 | 缺 | 缺 | 缺 | 0 |

这张表就是本章命题 B 的全部内容的缩影：**能否零调用重放，是逐案、逐读取键判定的；修改是否保持测量身份决定旧回执还认不认得出，修改是否改变路径决定需不需要新回执。**

### 2.3　小世界 C：留一差值为什么不能相加

最后一个小世界讲归因。有三个已测事实 $a,b,c$ 和两条规则：

$$R_1 = a \wedge b,\qquad R_2 = a\wedge c,\qquad \text{输出} = R_1\vee R_2.$$

四个案例，代价按引擎口径 $L=2\,\mathrm{FP}+\mathrm{FN}$（这里所有事实都已知，没有未决或技术失败）：

| 案例 | $a$ | $b$ | $c$ | 参考 |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 正 |
| 2 | 1 | 1 | 1 | 正 |
| 3 | 1 | 1 | 0 | 正 |
| 4 | 1 | 0 | 1 | 负 |

“遮蔽”一条规则，就是把它关掉、其余不动，再在同一批事实上重算。逐案列出四种遮蔽下的输出与代价：

| 案例 | 谁覆盖它 | 全开 | 只遮 $R_1$ | 只遮 $R_2$ | 都遮 |
|---|---|---|---|---|---|
| 1（正） | $R_1,R_2$ | 正，0 | 正，0 | 正，0 | 负，**1** |
| 2（正） | $R_1,R_2$ | 正，0 | 正，0 | 正，0 | 负，**1** |
| 3（正） | 只有 $R_1$ | 正，0 | 负，**1** | 正，0 | 负，1 |
| 4（负） | 只有 $R_2$ | 正，**2** | 正，2 | 负，0 | 负，0 |
| $L$ | | **2** | **3** | **0** | **3** |
| 相对全开的差 | | — | $+1$ | $-2$ | $+1$ |

逐行解释：

- 全开：四例全判正，案例 4 是误报，$L=2\times1=2$。
- 只遮 $R_1$：案例 3 只有 $R_1$ 支撑，翻成负，成了漏判，$L=2+1=3$，差 $+1$。案例 1、2 还有 $R_2$ 撑着，不受影响。
- 只遮 $R_2$：案例 4 只有 $R_2$ 支撑，翻成负，误报消失，$L=0$，差 $-2$。案例 1、2 还有 $R_1$ 撑着。
- 都遮：四例全判负，三个漏判，$L=3$，差 $+1$。

单独遮蔽的差值之和是 $(+1)+(-2)=-1$；同时遮蔽的差值是 $+1$。两者差了 2，这 2 恰好来自案例 1 和案例 2：它们**同时被两条规则覆盖**，所以在任何一次“只遮一条”里都不会翻转，差值记为 0；只有两条一起遮，它们才各贡献一个漏判（$+1$、$+1$）。

如果有人拿单独遮蔽的结果做决策，读法是：“$R_2$ 净有害（$-2$），删掉；$R_1$ 有贡献（$+1$），保留。”这个结论在这里碰巧没错，因为删 $R_2$ 后 $L$ 确实从 2 降到 0。但若他接着推理“$R_1$、$R_2$ 合计贡献 $-1$，两条都删能让 $L$ 再降 1”，就错了：两条都删，$L$ 反而升了 1。共享覆盖的案例，在留一账上是隐身的。

---

## 3　形式化：从小世界长出来的四条结论

### 3.1　效应、处理器与站点

先给本章要用的几个对象起名字。

**效应（effect）**：纯表达式只算值，不碰外部世界；一个读取则向外部提出一次请求，答案回来之前程序的值处于“等待中”。作者文档自己用的就是这套术语：“用代数效应的术语说，一个 Binding 声明一项效应操作，宿主注册的 ProviderAdapter 是处理器”（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 5 行）。代数效应与处理器（algebraic effects and handlers）的理论来自 Plotkin 与 Pretnar：效应是一组操作签名，处理器给出这些操作的解释，同一份程序可以装上不同的处理器运行。对这门 DSL 来说，同一份程序至少有四种处理器：在线派发、冻结回放（只查回执库）、派生重解码（从 raw 用新解码规则重算）、假设代入（`HYPOTHESIS`）。本章的全部结论，都可以读作“换处理器时什么保持不变”。

**读取站点（read site）**：程序文本里每一处 `$read` 是一个站点。记一份程序 $h$ 的全部站点为 $S(h)$。人话读法：“程序里写了几处问外部世界的地方”。它是有限集合，取值是程序文本的一部分，运行前就能数出来。

**单案调用数** $N_x(h)$：程序 $h$ 在案例 $x$ 上实际派发的测量数，按测量身份去重（同一测量多处读取只算一次，见 3.5 节），单位是“次”，不计同一次测量内部的重试。重试按物理尝试另行扣预算，不在本章讨论。

### 3.2　三档层级：下一次请求能依赖什么

把小世界 A 的三种程序抽象一下，区分它们的只有一个问题：**下一次请求能依赖前面读数的什么？**

| 档 | 下一次请求能依赖什么 | 运行前能回答的问题 | 小世界 A | 文献中的原型 |
|---|---|---|---|---|
| Applicative（应用函子档） | 什么都不依赖；请求集合在运行前完全确定 | 每案调用数精确已知；全部请求可一次并发 | 甲 | McBride 与 Paterson 的应用函子；Capriotti 与 Kaposi 指出这使静态分析成为可能；Build Systems à la Carte 的 `Task Applicative`（依赖“只看公式而不计算”即可确定） |
| Selective（选择函子档） | **发不发**可以依赖前面的值；但可能发出的请求是程序文本里静态写好的有限集合 | 每案调用数有上界和下界；可能请求可以列全 | 乙 | Mokhov 等的选择应用函子：“要求所有效应静态声明，但提供动态选择执行哪些效应的方式”；静态分析给出过近似 `Over` 与欠近似 `Under` |
| Monad（单子档） | 请求的**内容**可以由前面的值算出 | 一般无非平凡静态界，只能运行时追踪 | 丙 | Build Systems à la Carte 的 `Task Monad`（动态依赖）；Haxl 在单子代码里按轮收集请求、批量发出并缓存 |

三档是包含关系：Applicative $\subset$ Selective $\subset$ Monad。每往上一档，表达力增加一点，运行前能回答的问题就少一类。

几个名词的人话读法：

- **Over（过近似）**：把每个条件的两支都当作会执行，收集所有可能的请求。它给出“最多会发哪些请求”。
- **Under（欠近似）**：只收集无论条件取什么都必然执行的请求。它给出“至少会发哪些请求”。
- 对 Selective 程序，任何一次运行实际执行的效应集合都夹在两者之间：$\text{Under}(h)\subseteq \text{Eff}(h,x)\subseteq \text{Over}(h)$。

小世界 A 的乙：$\text{Over}=\{g,r_2\}$，$\text{Under}=\{g\}$，所以每案调用数在 $[1,2]$ 之间，10 案在 $[10,20]$ 之间，实际 13。

Monad 档没有这样的夹逼。原因在于它的组合方式：拿到上一步的值 $v$ 之后，下一步是“一个以 $v$ 为参数的任意函数”，函数体里要发什么请求，不运行就不知道。若宿主语言是图灵完备的（如通用脚本语言），“这个脚本在某个输入上会不会调用某个外部操作”是一个关于程序行为的非平凡性质：给定任意一台图灵机，构造脚本“先模拟它，停机后调用一次外部操作”，判定前者就判定了停机问题。这是可计算性理论里 Rice 定理的一个特例。所以对任意 Agent 脚本，静态工具只能给出粗糙的过近似（把所有语法上可能的调用都算上），或者不可靠的启发式。

### 3.3　定理 A：静态可列性

**定理 A（静态可列性）。** 设程序 $h$ 满足：

1. 没有循环与递归，`$read` 不写在集合构造里；
2. 每个读取站点 $s$ 的请求只依赖案例输入与参数，不引用其他读取的值（记 $s(x)$ 为站点 $s$ 在案例 $x$ 上的请求）；
3. 读取请求引用的输入都是已知值。

令 $S_\forall(h)\subseteq S(h)$ 为**必经站点**：从某个无适用条件的公共输出出发，只经过严格算子（`not`、比较、算术、函数参数、记录字段）就能到达的站点，路上不经过 `$if`/`$first`/`$switch` 的分支，也不经过 `and`/`or` 的操作数。则对任意案例 $x$、任意回执库：

$$\{\text{实际派发的请求}\}\subseteq\{s(x): s\in S(h)\},$$

并且在回执库为空、允许派发的运行里

$$\bigl|\{s(x): s\in S_\forall(h)\}\bigr|\ \le\ N_x(h)\ \le\ \bigl|\{s(x): s\in S(h)\}\bigr|\ \le\ |S(h)|.$$

**机制。** 一个请求只能在求值走到某个 `$read` 时产生；前提 2 让这个请求只由“站点 + 案例”决定，于是所有可能的请求在运行前就能列成一张有限的清单。下界来自严格算子没有吸收元：必经站点的读取不答，出口就定不了，所以它第一轮就会被要求。

**证明。** 先证上界。求值分轮进行：每一轮用已有的回执求出口，收集出口等待的读取，再查回执、派发并传播结果（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 147 行）。请求只在求值到达某个 `$read` 站点、且请求参数都是已知值时产生（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 84 行）。由前提 1，程序没有循环与递归，`$read` 不在集合构造里，所以每个站点在一个案例上至多产生一个请求，求值必然终止；由前提 2，站点 $s$ 在案例 $x$ 上产生的请求不随其他读取的值变化，不论在第几轮、回执库里有什么，都是同一个 $s(x)$。所以实际派发的每个请求都在 $\{s(x):s\in S(h)\}$ 里，第一式得证。$N_x(h)$ 按测量身份去重，同一测量在一次运行里只派发一次（同一行写明按逻辑键归并同案需求，两处相同的读取只问一次），所以 $N_x(h)\le|\{s(x):s\in S(h)\}|$；一个映射的像不多于它的定义域，所以 $|\{s(x):s\in S(h)\}|\le|S(h)|$。

再证下界。取 $s\in S_\forall(h)$，它从某个无 `applies_when` 的公共输出出发，只经过严格算子就能到达。回执库为空，$s$ 的读取没有回执；由前提 3，它的请求参数都是已知值，读取不会被参数挡住，第一轮就处于等待中。沿路径往上，每个严格算子都要先求出全部操作数：解释器把所有操作数里等待的请求一并返回，不因别的操作数是 absent 或 error 而提前结束（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) 第 368–378 行）；标准函数都不按需取参（[StandardFunctions.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/registry/StandardFunctions.java) 第 58 行），参数一律整体求值。路上没有 `$if`/`$first`/`$switch` 的分支，也没有 `and`/`or` 的操作数，所以没有哪个已知值能让这条路提前定案；这个读取在第一轮就出现在出口等待的请求里，被派发出去。每个必经站点都如此，按测量身份去重后，派发至少有 $|\{s(x):s\in S_\forall(h)\}|$ 次。∎

**集合里的读取。** `$read` 写在遍历运行前给定列表的集合构造里时，把每个成员上的那次读取看成一个站点实例，按案例展开后，上面的论证逐字成立，只是 $|S(h)|$ 要换成案例 $x$ 上的实例数（各站点按所在列表的长度计），这个数运行前就能算出。列表来自另一次读取时，实例数要等那次读取有了答复才知道，见 3.4 节。

**去前提反例：循环重问。** 去掉前提 1，允许写“一直问到回答不是 unknown 为止”。设每次回答为 unknown 的概率是 $q$，各次独立，则调用数 $N$ 服从几何分布：$P(N>n)=q^n$，$E[N]=1/(1-q)$。取 $q=0.3$：$E[N]=1.43$，$P(N>5)=0.00243$；取 $q=0.5$：$E[N]=2$，$P(N>10)=0.00098$。对任何有限的 $n$，$P(N>n)>0$，所以**不存在有限的静态上界**。期望值很小并不能替代上界：预算 $B$ 是硬上限，一个没有上界的程序可能在任意一个案例上把它吃光。

**去前提反例：请求内容由读数生成。** 去掉前提 2，就是小世界 A 的丙。站点仍只有两个，调用次数上界在这个例子里恰好还在，但请求集合不再是 $\{s(x)\}$：第二个站点在案例 $x$ 上可能发出的请求有 $m$ 种（第一问是 $m$ 值枚举）或无穷多种（第一问是自由文本）。运行前能数清“问几次”，却说不出“问的是谁”，而后者正是零调用重放所需要的。

**去前提反例：参数缺失。** 去掉前提 3，下界就不成立：必经站点的请求若引用了调用方没有提供的输入，读取不派发，值直接是 absent（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 84 行），这个站点贡献 0 次调用。

**它在引擎里管哪件事。** 预算估计与候选资格。`reachable-description/1` 从全部公共输出出发遍历，“包含静态可达的全部分支……没有被本批案例执行的分支仍计入”（[execution-rpc README](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/contracts/execution-rpc/2/README.md) 第 17 行）——这就是 Over。引擎目前没有现成的 Under 报告；按定理 A，它可以静态算出，是预算估计的可靠下界。

### 3.4　引擎落在哪一档：受限的 Monad

现在拿定理 A 的三条前提去对照这门 DSL。

**前提 1 基本成立。** 语言里没有循环与递归；集合构造对列表逐个成员求值（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 70 行），函数是全函数，参数不在定义域时得到 error 而不是不终止（第 91 行）。因此每个案例的求值必然终止，站点集合 $S(h)$ 有限、可以静态列全。唯一的松动是：`$read` 可以写在 `effects` 分区的集合表达式里（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 55 行）。列表在运行前给定时，这只是把站点按成员展开（见定理 A 后的说明）；麻烦在于集合遍历的列表本身可以来自另一次读取，比如先逐字转录出一个条目列表，再对每个条目问一题。这时站点仍是一个，但它的实例数等于列表长度，运行前不知道，只受引擎资源限制约束。

**前提 2 不成立。** 作者文档写明：`binding.request` 里的 `$expr` “模板可以引用输入、其他观测或当前集合成员”（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 55 行）。测量身份含实际参数（3.5 节），所以第二个读取的测量键依赖第一个读取解码后的值。小世界 A 的丙，在引擎里可以合法地写成：

```json
{
  "types": {"TagColor": {"Enum": ["BLACK", "CHARCOAL", "IVORY"]}},
  "inputs": {"images": {"List": {"Host": "media.image@1"}}},
  "effects": {
    "tagColor": {
      "$read": "jev@1",
      "binding": {
        "request": {
          "model": "example-model@1",
          "questions": {
            "tagColor": {
              "type": "choice",
              "instructions": "吊牌上印的颜色是哪一种",
              "criteria": {"BLACK": "印字为黑色", "CHARCOAL": "印字为炭灰", "IVORY": "印字为奶白"}
            }
          },
          "state": {"images": {"$expr": "=inputs.images"}}
        },
        "decode": {"mode": "choice_top@1", "thresholds": {"tau_choice": 0.6}}
      },
      "returns": "TagColor"
    },
    "sameColor": {
      "$read": "jev@1",
      "binding": {
        "request": {
          "model": "example-model@1",
          "questions": {
            "sameColor": {
              "type": "choice",
              "instructions": "实物颜色是否就是 state 中 tagColor 给出的颜色",
              "criteria": {"yes": "实物明确是该颜色", "no": "实物明确不是该颜色", "unknown": "无法判断"}
            }
          },
          "state": {"images": {"$expr": "=inputs.images"}, "tagColor": {"$expr": "=effects.tagColor"}}
        },
        "decode": {"mode": "yes_no_at_least@1", "thresholds": {"tau_yes": 0.8, "tau_no": 0.8}}
      },
      "returns": "Bool"
    }
  }
}
```

（`jev@1` 是作者文档里有限选项模型读取的 Provider 类型名，本书把它背后的算子称为 `choice-reader@1`；`example-model@1` 是虚构的模型标识。）

**但它是“受限的” Monad。** 问题文本必须写成完整静态内容，随案件变化的材料只能放进 `state`（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 115–116 行；[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md) 第 66 行）；Provider 类型、模型、题目、选项都写死在站点上。前面的读数只能作为**类型化参数**流进后面的请求，不能凭空生成新站点、新题目或新工具。于是：

- **站点级**的上界仍然成立（集合里没有读取时，每案测量数 $\le|S(h)|$；读取写在遍历给定列表的集合里时，换成运行前就能算出的实例数）；
- **测量键级**的需求必须分轮运行才知道：先补上游，拿到值，再算出下游的实际参数和测量身份。这就是 `demand` 的做法：“守卫还在等上游回执时只计上游；补齐后再次运行，条件为真的案例才出现下游专项缺口”（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 408 行）。
- 轮数不超过读取之间依赖链（守卫依赖与参数依赖）的最长长度加一。乙和丙都是两轮。

工程上，这条“受限”还给出了一个现成的降档办法。[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 第 19 行规定，跨载体核对颜色、尺码或规格时，“两端独立提取同一离散属性，各自保留命名的 `Enum` 或 `Text` 值”，再由 DSL 确定性比较。把丙改写成“订单端读颜色、吊牌端读颜色、纯规则比较”，两次读取都只依赖案例材料，程序就从 Monad 档退回了 Applicative 档：两次读取同轮并发，任一端改题面都只让该端的回执作废，另一端照常复用。[第 2 章](vol1-ch02-expressiveness-and-factorization.md)从表达力的角度讲为什么关系题要拆成两端提取；这里补上另一半理由：拆开以后，程序可分析。

**派发上的不对称。** 引擎在“发不发”上也不是处处惰性，这一点必须记牢（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 145 行；`$switch` 一行来自对解释器源码的直接阅读）：

| 构造 | 条件或操作数待答时 | 对调用数的含义 |
|---|---|---|
| `$if`、`$first` | 只补条件；条件得到已知值后再补选中分支；条件为终态非已知值时，不为分支派发 | 未选中分支零派发，真正的 Selective |
| `a and b`、`a or b` | 两侧若都待答，同一轮一起派发；任一侧已是吸收元（`and` 的已知 false、`or` 的已知 true）则直接定案，另一侧不再要求 | 用多余的调用换更少的轮数 |
| `$switch` | 选择值不是已知值（含待答）时，把所有分支的待答读取连同选择值一起返回，同一轮派发 | 不惰性，投机派发全部分支 |

`$switch` 的行为在源码里一目了然：选择值未知时，`Interpreter.java` 先对所有分支求值，若不全同值，就把选择值与全部分支的待答请求一并返回（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) 第 432–440 行），而作者文档只承诺“`$if` 和 `$first` 按守卫分轮派发”。顺带一条写法建议：**载体路由一律写成 `$if`/`$first`，不要写成以读取得到的枚举为选择值的 `$switch`。**后者在选择值还没读回来时，会把每条路由后面的专项读取全部派发一遍。

`and` 的吸收元短路也值得算一笔。`Interpreter.java` 按操作数顺序浅求值，“遇到已知吸收元立即返回，不再求其余操作数”（第 372–374 行）。所以当左侧来自已有回执且已知为 false 时，`a and b` 的右侧不会被要求；真正多花调用的，是两侧**同时待答**的时候。这一点在练习 L3 里会直接决定答案。

### 3.5　测量身份与读取键

零调用重放靠的是“旧回执还认得出来”。认不认得出，由身份规格决定（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 19–31 行）。用记号写出来：

- **测量身份** $\mu=\mathrm{H}\{\text{binding 的测量合同},\ \text{question},\ \text{实际参数 required},\ \text{context},\ \text{sample}\}$。人话读法：“问了谁、问了什么、拿什么材料问、第几次独立抽样”。测量合同包括 Provider 类型、实现修订号与请求模板；作者 `$read` 展开后 question 恒为空串，题目在请求模板里。
- **读取键** $\kappa=\mathrm{H}\{\mu,\ \text{decoder},\ \text{returns}\}$。人话读法：“对这次测量的原始答复，按什么规则解成什么类型的值”。
- **回执库** $\mathcal R$：一组回执，每条回执带 $\kappa$、$\mu$、解码后的值和原始答复 raw。严格匹配要求键、测量身份、类型与正式测量上下文都相等。

其中 $\mathrm H$ 是对规范编码取 SHA-256（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 7 行）。由这两层身份立刻得到几条推论，每条都可以直接用来判断一次修改的后果：

| 修改 | $\mu$ | $\kappa$ | 旧回执 |
|---|---|---|---|
| 改规则（`features`/`decisions`/`outputs`），不动任何 `$read` | 不变 | 不变 | 全部严格可用 |
| 定义改名；把读取包进 `$if`；在 `$first` 里它前面插行 | 不变 | 不变 | 全部严格可用（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 31 行） |
| 只改解码阈值或胶囊配置 | 不变 | 变 | 需 `allow_derived_decode` 从 raw 重解码，标 `DERIVED_DECODE` |
| 改题面、选项、选项顺序、模型、`state` 结构 | 变 | 变 | 全部作废，需新测 |
| 上游读取的解码值变了，下游请求引用了它 | 下游变 | 下游变 | 下游在该案上作废 |
| 换 `sample` | 变 | 变 | 作废（这是一次新的独立抽样） |

两处细节需要单独说明。

**同请求、不同解码。** 两处读取请求完全相同、只是解码规则或返回类型不同时，$\mu$ 相同、$\kappa$ 不同：一次执行内只物理调用一次，各自用自己的解码器解同一份 raw，`author-check` 给出 `shared_measurement` 提示；连解码也完全相同，则 $\kappa$ 也相同，给出 `duplicate_read` 警告，只问一次（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 147 行）。这就是“成证档”与“疑似档”两个阈值共用一次测量的机制。

**合批（batching）会把邻居拉进身份。** 开启 `runtime.batch_questions` 且 N 大于 1 时，同一执行、同一轮的兼容读取会合并成一次物理请求。合批后的实际测量身份是 $\mathrm H\{\mu_{\text{base}},\ \text{measurement\_context}\}$，上下文包含策略、N、有序问题和渲染请求摘要（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 49 行）。于是“同批题目、内容、顺序、材料或 N 改变会使受影响的实际 measurement_id 和 key 改变”，只改解码阈值则不会（[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md) 第 160–162 行；[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 51 行）。同一道题，单独问和夹在一组题里问，是两次不同的测量。这样约定的理由是：模型在一组题的上下文里给出的概率，可能和单问时不同，引擎不假设两者可以互换。

上表倒数第二行容易被忽略。测量身份里的 required 是**解码后的类型化值**，所以在丙那样的受限 Monad 结构里，哪怕只改了上游的解码阈值，只要某个案例上上游的解码值因此变了，下游读取在这个案例上的测量身份也随之改变，旧回执作废。“改阈值总能零调用重放”只对没有下游参数依赖的读取成立。

### 3.6　命题 B：零调用重放的判据

把冻结求值记为 $\mathrm{Eval}(h,x,\mathcal R)$：在 `allow_dispatch=false` 下，用回执库 $\mathcal R$ 对程序 $h$ 在案例 $x$ 上求值。它就是在线运行把“派发处理器”换成“查库处理器”：查到就用，查不到就让这条读取一直等待。

**命题 B（零调用重放的判据）。**

(a) **判据。** 把 $\mathcal R$ 能给出答复的读取叫作可匹配的：读取键在 $\mathcal R$ 中严格匹配，或者开启 `allow_derived_decode` 时能从同一 $\mu$ 的 raw 重解码得到。$\mathrm{Eval}(h,x,\mathcal R)$ 的计分出口是 `incomplete`，当且仅当用全部可匹配的答复求值之后，它仍在等待某个读取；这个读取一定不可匹配。出口等待的读取按分轮的次序出现：守卫待答时只等守卫，选中分支确定后才等该分支的读取。因此，沿途被要求的读取都可匹配时，出口一定不是 `incomplete`；反过来不成立，因为 `and`/`or` 在同一轮同时要求两侧，一侧的吸收元可以让另一侧的缺口无关紧要。

(b) **保持测量身份的修改不使旧回执失效。** 改规则（`features`/`decisions`/`outputs`）、遮蔽一条分支或特征、重组已有分支，都不改变任何站点的 $\mu$；只改一处读取的解码阈值，不改变这处读取的 $\mu$，也不改变请求参数不引用它的读取的 $\mu$。对这些读取，修改前后都被要求的读取键，原来能匹配的修改后仍能匹配（改了阈值的那处经由重解码）。

(c) **但修改可以改变路径。** 保持测量身份的修改可能让某些案例走进修改前没走过的分支，从而要求回执库里从未测过的键。这类案例在冻结求值中可能输出 `incomplete`（是否输出由 (a) 判定），其余案例不会因此变成 `incomplete`。

(d) **`demand` 报告的是第一波缺口。** 给定程序、输入、回执集与目标集，`demand` 列出的缺失读取，恰好是允许派发的运行在**第一波**会提交的请求；它不是该案总调用数的上界。

**机制。** 冻结运行与在线运行共用同一个求值器，差别只在处理器：在线运行把等待的读取派发出去，冻结运行去库里查，查不到就让它一直等。测量身份只认请求，不认规则、解码与定义的位置，所以改规则、改阈值不碰回执；路径却由守卫的值决定，守卫一变，要的读取就变。

**证明。** (a) 冻结求值禁止派发，每一轮出口等待的读取，可匹配的得到答复，不可匹配的一直等待；不再有新答复时运行结束，仍在等待的出口状态为 `incomplete`（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 86、124 行）。所以出口是 `incomplete` 当且仅当最后它仍在等待某个读取；这个读取若可匹配，早已得到答复，所以它不可匹配。充分性：若出口最后仍在等待某个读取，这个读取就是沿途被要求的读取之一，按假设可匹配，早该得到答复，矛盾。必要性不成立的反例见下。

(b) 由 3.5 节，$\mu$ 由测量合同、实际参数与 `sample` 决定，与读取所在的定义名和文档位置无关（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 31 行），也不含解码规则。程序按 `inputs/params → effects → features → decisions → outputs` 分层（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 5 行），`effects` 里的请求模板只能引用输入、其他观测与当前集合成员（同一文件第 55 行），引用不到 `features`、`decisions`、`outputs`。所以改规则、遮蔽分支或特征、重组分支都不改变任何读取的实际参数，$\mu$ 与读取键都不变，原来严格匹配的仍严格匹配。改一处读取的阈值只改它的解码：它的 $\mu$ 不变而读取键变了，严格匹配失效，但同一 $\mu$ 的 raw 还在，开启 `allow_derived_decode` 时由重解码得到；请求参数不引用这处读取的其他读取，实际参数不变，同上。请求参数引用它的读取，在解码值变了的案例上 $\mu$ 随之改变，这正是 3.5 节表格倒数第二行。

(c) 守卫的值是规则与读数的函数。改规则可以改变某个案例上守卫的值，该案例在后续各轮等待的读取随之不同；新等待的读取若不可匹配，是否 `incomplete` 由 (a) 判定。冻结求值逐案进行，一个案例的缺口不改变别的案例等待哪些读取。

(d) `demand` 在冻结材料上回放候选，收集各出口等待的读取（报告 02 的 1.4 节命题 1.5；[demand.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/demand.py) 第 49–65 行）。允许派发的运行从同一回执集出发，第一轮用同一个求值器求出口，派发的正是这些等待的读取；冻结求值是确定的（命题 C），两者相同。它不是总调用数的上界：第一轮的答复可能让守卫为真，第二轮才出现分支里的读取，下面的最小反例就是这样。∎

**例子与去前提反例。**

- (a) 的必要性不成立：出口 `a and b`，回执库里只有 `a` 的回执，答复为 false。第一轮出口同时等 `a` 和 `b`（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md) 第 147 行），`a` 得到答复后出口定为 false，`b` 的缺口无关紧要，出口不是 `incomplete`。
- 小世界 B 的 (i)：保持测量身份、路径不变，10 例全可重放；(ii)：保持测量身份、路径改变，案例 2 缺 $k_2(2)$，`incomplete`；(iii)：去掉“保持测量身份”这条前提，10 例全部 `incomplete`。
- (d) 的最小反例（报告 02 的 1.4 节命题 1.5）：程序 `$if R1 then R2 else false`，回执库为空。`demand` 只列出 $R_1$；真实运行先派发 $R_1$，答复为真后第二波再派发 $R_2$，共 2 次。若守卫嵌套 $d$ 层，`demand` 第一次只报 1 条，真实运行最多要 $d+1$ 波。[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 408 行的说法与此一致：“补齐后再次运行，条件为真的案例才出现下游专项缺口”。
- 严格模式与派生模式的分界：`FrozenEvaluator.evaluate` 默认 `allow_derived_decode=True`（[frozen.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/frozen.py) 第 219–220、240–241 行），所以小世界 B 的 (i) 在 CLI 冻结命令里零调用可重放。若有人关掉派生，(i) 的 10 个新读取键在库里都没有严格匹配，10 例全部 `incomplete`。

**它在引擎里管哪件事。** `choose` 的资格规则直接建立在这个判据上。`selection_common.py` 把出口状态为 `error`、`incomplete`、`missing` 的案例记为技术失败（第 62–66 行）；`choose` 在候选的技术失败数多于父版时把它排除，原因记为 `NEEDS_MEASUREMENT`（[choose.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py) 第 202–203 行）。一个改变了路径、需要补测的候选，在补测之前不会被选中，也不会因为缺读数而被误当成“判负”。

### 3.7　命题 C：冻结重放给出的到底是什么

**命题 C（冻结重放的含义与两条限制）。** 固定程序、类型化输入、`sample`、回执集与运行选项，$\mathrm{Eval}(h,x,\mathcal R)$ 是一个确定的函数（墙钟截止与停止是例外，超时的出口记为 `incomplete`）。它回答的问题是：**如果外部读数恰好就是这批回执，程序会输出什么。**它不回答“上线后外部算子重新回答时程序会输出什么”。两者之间隔着两条限制：

① **回执是一次抽样。** 外部算子有随机性，同一请求换一个 `sample` 可能得到不同的概率。所有候选在同一批回执上比较，相当于实验设计里的**公共随机数**（common random numbers）：候选之间的差值只来自它们读法不同的那些案例，方差小；但所有候选的绝对水平共同依赖这一批抽样，一起偏高或一起偏低。Copula（arXiv 2612.00629）据其摘要论证了“跨运行共享随机节点不改变任何单次运行看到的分布，只改变运行之间的相关性”，与这里的读法一致。这一点在[第 12 章](vol5-ch12-counterfactual-attribution-and-self-evolving-agents.md)讨论归因时还会用到。

② **共享回执库可以让冻结结论比上线更确定，含 `$default` 时甚至会翻转。** 不含 `$default` 的程序，回执越多只会让结果越确定，已经得出已知值的出口不会因此改判（[第 1 章](vol1-ch01-three-and-four-valued-logic.md)定理 1）。但“更确定”本身就是离线与上线的差别：`$if` 的条件为终态非已知值时，引擎不为分支派发，可若分支的回执已经在库里，它会用这些回执去证明“两支同值”（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) 第 401–407 行）。CLI 的回执库按案例累积**所有候选**测过的读数，再作为 `frozen_reads` 交回服务（[runtime.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/runtime.py) 第 189–193、276–280 行）。一个候选在冻结评估里，可能用上了兄弟候选替它测的回执；上线单独运行时，这些回执并不存在。没有得出已知值的出口还有一处差别：读取的必需参数里有非已知值、且其中有一个“只来自输入”时，读取立即以它定值；“只来自输入”按依赖集判断，依赖集随哪些读取已有答复而变（Interpreter.java 第 540–556 行；报告 02 的 1.2 节破口二）。所以同一个未决出口，冻结时的状态可以与上线不同，比如上线是 absent（未决），冻结是 error（技术失败）。

**机制。** 确定性来自单写者会话、确定的遍历顺序与纯解码（报告 02 的 1.5 节命题 1.6）。限制①是统计学的：一个确定函数作用在一次随机抽样上，输出仍是随机的。限制②是逻辑上的：冻结求值算的是“在库里这批信息下的值”，上线算的是“从空库出发、只按本程序自己的需求取得的信息下的值”；前者的信息不少于后者，单调性只保证“多出来的信息不推翻已知结论”，不保证两者相等；`$default` 连这一点也不保证，读取的阻断规则则让非已知值的状态也随信息多少而变。

**证明。** 确定性：求值是一串步骤，只要每一步本身没有不确定的来源，每一步的结果就只由程序、输入、`sample`、回执集、选项与此前各步的结果决定。求值器里可能的来源有五处：并发写入、无序容器的遍历次序、浮点运算、外部调用与时钟、带副作用的函数。报告 02 的 1.5 节逐一对照了代码：会话只有一个写者；容器有序；数值是精确的十进制，除法按固定规则舍入（[semantics.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/semantics.md) 第 32 行）；冻结求值不派发；标准函数经过纯度审计。对步数归纳，整次求值是这些输入的函数；唯一用到时钟的是墙钟截止，超时出口记为 `incomplete`。限制①：确定函数作用在一次随机抽样上，输出的随机性完全来自这次抽样。限制②：设回执库包含上线运行会派发的全部读取，并设上线时外部答复恰为库中回执。上线运行结束时，它派发过的读取取库中的值，其余读取一直等待，在扁平序里是底；冻结求值时库中全部读取都有答复。所以前者的赋值 $\sqsubseteq$ 后者，由[第 1 章](vol1-ch01-three-and-four-valued-logic.md)定理 1 的推论，不含 `$default` 时上线运行里完全已知的结论在冻结求值中原样保留，冻结只可能更确定。含 `$default` 时定理 1 的前提不成立，下面的四行表就是翻转的实例。非已知值之间的状态，扁平序不加区分，定理 1 不管；它们随信息改变的实例是下面第二个反例。∎

**去前提反例（去掉“不含 `$default`”）。** 下面这个程序可以在真实服务上复现（`verification/sim/a1/demo.out` 的前四行）：`O1 = $default($if features.u then effects.r1.v else effects.r2.v, if_unknown: false)`，其中 `u` 是 `$unknown`，两条 HTTP 读取 r1、r2 都会答 true；另一个出口 `O2 = effects.r1.v and effects.r2.v`。

| 运行方式 | O1 | 物理调用 |
|---|---|---|
| 允许派发，只请求 O1 | resolved **false** | 0 |
| 允许派发，同时请求 O1 和 O2 | resolved **true** | 2 |
| 冻结，用上一行留下的回执，只请求 O1 | resolved **true** | 0 |
| 冻结，无回执，只请求 O1 | resolved **false** | 0 |

同一程序、同一案例，O1 的已定结论随“库里有没有别人测过的回执”在 false 与 true 之间翻转。机理是：条件为 unknown、分支待答时，`$if` 不返回“等待中”，而返回条件的 unknown 值（第 404–407 行），`$default` 把这个暂时的 unknown 当成终态消费掉，回退成 false；库里有了两支的回执，“两支同值”成立，`$if` 得 true。

**去前提反例（去掉“已得出已知值”）。** 不含 `$default`，也没有兄弟候选，未决出口的状态照样会变。读取 `r` 的必需参数是 `a = (k and z) or u` 与 `b = r2`，输入 `z` 为 false，`u` 没有提供；出口 `e = r`，另两个出口 `o2 = $if g then k else false` 与 `o3 = r2`。上线一次请求三个出口：第一轮派发 `r2`（答 error）和 `g`（答 true）；第二轮求 `e` 时 `k` 还没有答复，`and` 由输入 `z` 定为 false，`a` 只来自输入，`r` 立即定为 absent，`e` 未决；`o2` 这时才派发 `k`（答 false）。在这次上线自己的回执上冻结重放，`k` 一开始就有答复，`and` 由 `k` 定值，`a` 不再只来自输入，`r` 与 `r2` 合并成 error，`e` 成了技术失败（【跑】[replay_provenance.out](../verification/sim/ch12/replay_provenance.out) C 节）。

**它在引擎里管哪件事。** `choose`、`ablate`、`judge` 都在共享冻结库上比较候选。对不含 `$default` 的候选，冻结结果最多高估“可解析率”，另外未决与技术失败的划分可能不同，而 `NEEDS_MEASUREMENT` 与 `ablate` 的 `technical_delta` 数的正是技术失败；对含 `$default` 的候选，冻结结果可能与上线结论不同。正确做法见 4.3 节。

### 3.8　溯源多项式与定理 D：留一差值不可加

小世界 C 的现象需要一个能把“谁支撑了这个判正”写清楚的工具。

**溯源多项式（provenance polynomial）。** Green、Karvounarakis 与 Tannen 提出：给每个基本事实一个变量，用“$+$”表示替代使用（任一条推导成立即可）、用“$\cdot$”表示联合使用（推导里同时需要），查询结果就是一个多项式；再把多项式映到不同的交换半环求值，就分别得到“为什么成立”、推导条数、最小代价等不同的答案。我们把**规则也当作变量**。小世界 C 的输出写成布尔半环 $(\{0,1\},\vee,\wedge)$ 上的多项式：

$$P_h = a\,b\,r_1 + a\,c\,r_2 .$$

人话读法：输出为真，要么 $a$、$b$ 和规则 $R_1$ 同时在场，要么 $a$、$c$ 和规则 $R_2$ 同时在场。**遮蔽**一组规则 $U$，就是把 $U$ 中的规则变量置 0 再求值，记为 $\sigma_U$。`ablate` 关闭一条分支，正是这个运算：`$first` 删一行，`or` 的一项置为 false，Bool 特征置为 false（[ablate.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/ablate.py) 第 109–170 行）。

下面的记号沿用全书第 10、12 章的约定：$H_i$ 是规则（模块）$i$ 的命中集；为避免与小世界 C 的事实 $c$ 混淆，案例记为 $x$，案例 $x$ 被几条规则命中记为 $m_x$（即全书符号表的 $m_c$）。另记 $\mathcal M(x)=\{i: x\in H_i\}$，$m_x=|\mathcal M(x)|$，以及

$$\Delta_x=\begin{cases} +w_{FN}, & x \text{ 是正例}\\ -w_{FP}, & x \text{ 是负例}\end{cases}$$

人话读法：“把案例 $x$ 从判正改成判负时，代价变化多少”。2:1 口径下正例 $+1$、负例 $-2$。

**定理 D（留一不可加）。** 设所有事实都已知，输出是若干规则的析取 $\bigvee_i(\text{规则}_i\text{ 的条件}\wedge r_i)$，没有 `$first` 行序带来的隐式否定。则对任意规则子集 $U$，同时遮蔽 $U$ 的代价变化为

$$\Delta L(U)=\sum_{x:\ \varnothing\neq\mathcal M(x)\subseteq U}\Delta_x ,$$

特别地，单独遮蔽规则 $i$（留一，leave-one-out）只统计“只有 $i$ 覆盖”的案例：$\Delta L(\{i\})=\sum_{x:\,\mathcal M(x)=\{i\}}\Delta_x$。于是

$$\Delta L(U)-\sum_{i\in U}\Delta L(\{i\})=\sum_{x:\ \mathcal M(x)\subseteq U,\ m_x\ge 2}\Delta_x .$$

**可加的充分条件**：各规则的命中集两两不相交（$m_x\le1$ 对所有 $x$ 成立），此时右边恒为 0。

**机制。** 在析取里，案例 $x$ 被遮蔽后翻成判负，当且仅当覆盖它的规则**全部**被遮蔽。被两条以上规则覆盖的案例，在任何一次留一中都有别的规则撑着，不会出现在任何留一项里，只在同时遮蔽时出现，这就是差额。

**证明。** 事实都已知，输出是布尔值。案例 $x$ 在遮蔽前判正，当且仅当 $\mathcal M(x)\neq\varnothing$；把 $U$ 中的规则变量置 0 后，判正当且仅当 $\mathcal M(x)\setminus U\neq\varnothing$。所以遮蔽只会让判正变成判负，不会反过来，并且 $x$ 翻转当且仅当 $\varnothing\neq\mathcal M(x)\subseteq U$。翻转的正例从 TP 变成 FN，代价加 $w_{FN}$；翻转的负例从 FP 变成 TN，代价减 $w_{FP}$；这正是 $\Delta_x$。对翻转的案例求和，得第一式。取 $U=\{i\}$，条件 $\varnothing\neq\mathcal M(x)\subseteq\{i\}$ 就是 $\mathcal M(x)=\{i\}$，得留一式。把 $i\in U$ 的留一式相加，得到对“$\mathcal M(x)\subseteq U$ 且 $m_x=1$”的案例求和；从第一式里减去它，剩下“$\mathcal M(x)\subseteq U$ 且 $m_x\ge2$”的案例，即差额式。各命中集两两不相交时，没有 $m_x\ge2$ 的案例，差额为 0。∎

**去前提反例（去掉“命中集不相交”）。** 小世界 C：$\mathcal M(1)=\mathcal M(2)=\{R_1,R_2\}$，$\mathcal M(3)=\{R_1\}$，$\mathcal M(4)=\{R_2\}$。单独遮蔽之和 $=\Delta_3+\Delta_4=(+1)+(-2)=-1$；同时遮蔽 $=\Delta_1+\Delta_2+\Delta_3+\Delta_4=+1+1+1-2=+1$；差额 $=\Delta_1+\Delta_2=+2$，恰是两个双覆盖案例。

再看两个越出定理前提的方向，它们说明为什么 `ablate` 的报告要有 `gained_tp`、`added_fp` 这样的字段：

- **`$first` 行序。** 第 $j$ 行生效等价于“第 $j$ 行条件为真且前面各行都为假”，行序本身带着隐式否定。删掉前面一行，后面的行可能接手，新增判正。正多项式的框架里“置 0 只会减少判正”，带否定时不再成立；Grädel 与 Tannen 用“带对偶未定元的多项式”处理这种情形。
- **遮成 unknown。** `--bool-mode unknown` 和效应单元把值遮成类型化的 `$unknown`，相当于映到 Kleene 三值半环，而不是布尔半环。遮蔽后判正的案例可能变成未决；按引擎口径，未决的正例计入 FN，未决的负例不计 FP 但代价上按 $w_{FP}$ 收费（[objective.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py) 第 115–119 行）。这时的 $\Delta L$ 把“拿掉信号”和“未知的代价”混在了一起。

**它在引擎里管哪件事。** `ablate` 的每个单元“都从同一个基线独立消融”（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 203 行），算的正是留一。文档自己写了这条警告：“重叠分支可能互相替代，各单元的差值不可直接相加。实际删改后仍用 `choose` 核对完整候选”（同文件第 214 行）。定理 D 把这句话变成了可计算的差额公式。有原则的分账方式（覆盖博弈的 Shapley 值等）由[第 10 章](vol4-ch10-combinatorial-optimization-and-module-selection.md)给出；本章只要你记住：**单独遮蔽差值为 0 的规则，不等于没有贡献；它可能只是和别人共享了全部贡献。**

### 3.9　放弃了什么，换来了什么

把四条结论和语言限制一一对上：

| 保证 | 依赖的语言限制 | 成立程度 |
|---|---|---|
| 每案调用数的静态上界 | 无循环无递归；读取只能用 `$read` 写在文本里；不在读取产生的列表上遍历 | 站点级为真定理（定理 A）；有读取产生的列表时退化为“站点数 × 列表长度” |
| 运行前列出全部可能请求 | 请求参数不引用其他读数（Selective） | 引擎不满足，只是受限 Monad；测量键要分轮才知道 |
| 改后零调用重放 | 测量身份只含请求、不含解码与定义位置；冻结处理器只查库 | 真判据（命题 B），逐案成立；路径改变时局部失效 |
| 重放结果等于上线结果 | 外部算子确定；回执库只含这次上线自己取得的回执；上线只请求计分出口；两边都没撞上执行限额 | 条件都满足时逐案精确（第 12 章推论 1）；共享库、多出口与 `$default` 让它只是近似（命题 C） |
| 遮蔽归因可相加 | 命中集不相交、无行序否定、所有事实已知 | 一般不成立（定理 D） |

这门语言放弃的是三样东西：循环、自由生成的下一问、任意工具调用。它们并没有从系统里消失，而是被挪到了语言之外。Agent 在提案阶段完全自由：它可以读错案、翻原图、自己写分析脚本、构思任意多的候选；但它交出的产物必须是一份受限 DSL，由固定的 CLI 在冻结回执上裁判。仓库把这种分工叫作“提案自由，裁判固定”。语言写得“弱”，恰恰是为了让裁判能做三件事：在花钱之前算出上界，在不花钱的情况下预演改动，在出错时把责任落到具名的读取和规则上。

---

## 4　陷阱诊所

### 4.1　陷阱一：“给 Agent 的编排语言越自由越强”

**直觉说法。** Agent 越聪明，越不该被一门啰嗦的 DSL 绑住手脚。让它用通用脚本语言直接编排模型调用，能循环、能根据上一步的回答现编下一问、能临时调用任何工具，表达力严格大于 DSL，效果只会更好。

**为什么听起来对。** 表达力的比较本身没错：受限 DSL 能写的，通用脚本都能写，反过来不成立。近几年也确实有一批工作让 LLM 在运行时生成调用图再并行执行，在单次任务的延迟和成功率上很有效。对“一次性完成一个任务”的场景，自由确实是优势。

**数字反例。** 我们的场景不是一次性任务，而是**同一批案例上的反复比较**。V8 的 `dossier` 归档了 52 份程序，每轮都要把它们全部重放：在受限 DSL 下，这件事是 0 次外部调用，冷重放 210–274 秒，缓存后 0.71 秒；分支重组、阈值网格、特征投影同样是 0 次调用。换成自由脚本，旧答案能否复用不可判定，最保守的做法只能重新跑。哪怕每份程序在可见集的 450 个案例上每案只需重新问 1 次，也是 $52\times450=23{,}400$ 次调用，是整轮预算 $B=4000$ 的 5.85 倍。成本控制也一样：惰性守卫把专项读取从 1,020 次压到 41 次，前提是守卫写在 `$if` 里、运行前就能看出“未命中分支零派发”。一个“问到回答为止”的循环，按定理 A 的反例，连每案调用数的上界都给不出。

**正确做法。** 把自由留给**提案过程**，把**产物**收进受限语言。Agent 想表达“根据第一问的答案决定第二问”时，先看能不能改写成两端独立提取再纯规则比较（[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 第 19 行），让程序退回 Applicative 档；确实需要参数传递时，让上游返回有限枚举而不是自由文本，至少把可能的测量键限制在有限集合里；需要“读不准就换个读法”时，写成有限行的 `$first`，而不是循环。

### 4.2　陷阱二：“缓存键就是提示词哈希”

**直觉说法。** 模型调用的缓存很简单：把最终发出去的提示词做个哈希当键，命中就复用，没命中就调用。改了规则不影响提示词，旧答案照用；加一道新题，只有新题需要调用。

**为什么听起来对。** 大多数 LLM 应用的缓存层确实这样实现，而且在“同一提示词、同一模型、温度为零”的假设下，它看起来是对的。

**数字反例。** 引擎的测量身份比提示词多出好几样东西：Provider 实现修订号、模型、题目与**选项的顺序**、`state` 的结构、`sample`，以及合批时的**整批上下文**（3.5 节）。后两样最容易出事。

- 只按提示词做键，会把两次独立抽样（不同 `sample`）合并成一次，于是“换一个 `sample` 复读、算 κ”这件事根本做不出来，而 [ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 的试读与扩量规则恰恰依赖它。
- 把一道新题塞进已有面板，改变的是**整个面板**的测量身份。以练习 L3 的设定为例：面板覆盖 450 个案例，污渍分支命中 21 例。把反证题写成 `$if` 守卫后的独立读取，需要 21 次新调用，其余回执全部保留；把它加进面板，450 条面板回执全部作废，要重测 450 次，并且同一面板里其他题的答案也可能因为上下文变了而跟着变。

后一点直接关系到一句流行的说法。文献与架构文档写道，对高误报分支追加局部 `AND` 反证守卫时，“对其余正交分支的连带误伤率严格为 0%”（2.2 节第 1 条）。这句话的成立条件是：新守卫是一条**独立的新读取**，不加入任何已有面板或合批，并且输出是纯析取、各分支不共享守卫或读取（报告 02 的 3.2 节指出了后一条）。新题一旦进了面板，其他分支的读数都换成了新测量，“零连带”无从谈起。

**正确做法。** 身份由执行服务计算，CLI 不重算（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 53 行），作者只需要知道哪些修改会改变它。新证据默认写成 `$if` 守卫后的独立读取；保持 `runtime.batch_questions` 配置不变；补测前用 `demand --scope` 核对：范围外每个案例的全部公共输出必须与父版一致，候选的新缺测也不得超出范围（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 410 行）。“加守卫对其他分支零连带影响”的完整引理与前提，在[第 12 章](vol5-ch12-counterfactual-attribution-and-self-evolving-agents.md)给出。

### 4.3　陷阱三：“冻结重放的结果就是上线结果”

**直觉说法。** 冻结重放用的是真实回执、真实求值器，结果是确定的、可复现的，所以它就是候选上线后的表现。

**为什么听起来对。** 前半句都对：冻结求值是确定函数（命题 C），回执是真实测量，派生重解码也被单独标记、不冒充回执。一次只请求计分出口的在线运行，在它自己的回执上冻结重放，结果与那一次逐案一致（[第 12 章](vol5-ch12-counterfactual-attribution-and-self-evolving-agents.md)推论 1）。

**数字反例。** 命题 C 的四行表：同一程序、同一案例，单独在线运行得 `resolved false`；在带有另一个出口留下的回执的冻结库上重放，得 `resolved true`。物理调用分别是 0 和 0。冻结结果和上线结果在一个已经定案的值上相反。不含 `$default` 也有反例：命题 C 的第二个反例里，一次请求三个出口的在线运行，在自己的回执上重放，计分出口从未决变成技术失败。另一条限制是统计的：回执只是一次抽样，所有候选共用它，差值稳定，绝对水平却可能一起偏。

**正确做法。** 比较候选时，重放与作对照的上线都只请求计分出口。要在共享回执库上零调用地得到上线结果，用逐出口的神谕重放，或由回执库作答的派发（报告 02 的 1.2 节；[第 12 章](vol5-ch12-counterfactual-attribution-and-self-evolving-agents.md) 3.1 节）。对含 `$default`、或依赖共享回执库里别的候选替它测过的读数的候选，还要抽一批案例按上线方式单独运行：空回执库、新的 `sample`，逐案对比出口**状态**与值，而不只比较总分。[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 第 343 行给了一个现成的规程：固定最终冠军，从拟合人口抽 30–50 案，用空回执和新的 `sample` 独立复读整案，列出读数变化、整案翻判数、分母与调用数。V8 在采用 `verifiedSurfaceResidue` 时做过同类核对，36 例独立 `sample` 整案复读 0 翻转（复盘文档 4.2 节）。阈值附近的脆弱案例可以先用专项工具 `fragility` 零调用找出来（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 595–614 行）。顺带重复一句 3.4 节的写法建议：`$switch` 不惰性，载体路由要写成 `$if`/`$first`。

---

## 5　回到引擎

### 5.1　概念 ↔ 引擎机制 ↔ 可拉的杠杆

| 本章概念 | 引擎机制（文件:行号） | 可拉的杠杆 |
|---|---|---|
| 效应与处理器 | Binding 是效应操作，ProviderAdapter 是处理器（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md):5） | 同一份 DSL 换处理器：在线派发、冻结、派生重解码、假设代入 |
| 静态站点上界（Over） | `reachable-description/1` 遍历全部可达分支（[execution-rpc README](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/contracts/execution-rpc/2/README.md):17） | 新增读取前数站点；不在读取产生的列表上挂读取 |
| 分轮派发与不对称 | `$if`/`$first` 按守卫分轮，`and`/`or` 同轮（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md):143–147）；`$switch` 投机派发（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java):432–440） | 专项读取写在 `$if` 守卫后；载体路由不用 `$switch` |
| 受限 Monad：参数引用其他读数 | 请求模板可引用其他观测（[authoring.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/authoring.md):55）；题目必须静态（:115–116） | 优先两端独立提取再比较（[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md):19）；必须传参时用有限枚举 |
| 测量身份与读取键 | 各种身份的输入表（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md):19–31）；解码只进读取键（:41） | 判断一次修改会不会让旧回执作废 |
| 合批上下文 | 同批题目、内容、顺序、材料或 N 改变使 measurement_id 改变（[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md):158–162；[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md):47–51） | 新题不进旧面板；`runtime.batch_questions` 保持不变 |
| 派生重解码 | `DERIVED_DECODE` 只在显式 `allow_derived_decode` 时产生（[provider-contract.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/provider-contract.md):112、122）；回执库排除它（[runtime.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/runtime.py):103–108） | 阈值扫描、双档阈值零调用；不把重解码值当回执 |
| 冻结求值 | 全部请求 `allow_dispatch=false`、严格匹配，出现任何提交即拒绝结果（[frozen.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/frozen.py):240–241、258–262） | 所有比较在同一冻结库上做，0 调用 |
| 缺口（第一波） | `demand` 汇总出口的 `blocking_reads`（[demand.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/demand.py):49–65；[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md):408） | 补测前估缺口；按守卫深度预留多波 |
| 影响范围 | `demand --scope`：范围外输出必须与父版一致（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md):410） | 验证“加守卫不碰其他分支” |
| 缺回执不入选 | `NEEDS_MEASUREMENT`：技术失败数多于父版即排除（[choose.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/choose.py):199–216；技术失败口径见 [selection_common.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/selection_common.py):62–66） | 路径改变的候选先补测再参选 |
| 重放缓存 | `DossierEvaluator`：按程序 artifact 分文件；上下文含 endpoint、服务版本、服务限制与复杂度背景身份；逐案以材料哈希命中；失败不入缓存（[dossier.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/dossier.py):90–171） | 52 份程序 0.71 秒热运行；回执库扩充后对应案例自动失效重算 |
| 遮蔽 = 溯源多项式置 0 | 分支单元（`$first` 删行、`or` 项置 false）、特征与效应单元（[ablate.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/ablate.py):109–170）；“差值不可直接相加”（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md):214） | 留一定位；删改后交 `choose` 全量核对 |
| 未决的代价 | 无可用输出的正例记 FN、负例按 $w_{FP}$ 收费（[objective.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/objective.py):115–119） | 遮成 unknown 的 ΔL 要和“拿掉信号”分开读 |

主路径与专项工具要分开说。按 [ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 第 9 节的步骤命令表，`table`、`choose`、`ablate`、`dossier`、`demand`、`decisive`、`judge` 等在主路径上；表外的命令，例如 `fragility`、`reproduce`、`hypothesis`、`gate`，是专项工具，“不在主路径上……它们的结论不改变本文的选版、采用和结束规则”。与本章相关的专项能力是存在的，不能说成缺失：`fragility` 在冻结材料上把每个门槛上下移动一点，零调用找出脆弱案例；主路径上的 `decisive` 在单点替换找不到改判时，会继续做两个判断点的联合替换（[targeted-repair.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/targeted-repair.md) 第 345 行），这是对“读数取值”的成对反事实，与 `ablate` 对“规则”的留一遮蔽是两件事。

### 5.2　这套机制目前哪里与理论不一致、尚未解决

以下各条的证据与复现方式见 [Part A 深度审计](../part-a-research-and-evaluation/02-deep-audit-of-engine-and-nesy-gepa.md)第 1 部分（语义与表征层）：

1. **`demand` 的字段名容易误读。** `measurement_count_is_upper_bound` 只表示“有读取没有服务给出的测量身份，按每条 1 次的上界计”（[demand.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/demand.py) 第 62–65、122–124 行），不表示报告的数字是总调用数的上界。按命题 B(d)，`demand` 报告的是第一波缺口，嵌套守卫每多一层就多一波它看不见的派发（报告 02 的 1.4 节命题 1.5）。
2. **严格重放不核对回执的值与 raw 是否一致。** 关闭派生重解码时，把一份回执的解码值从 false 改成 true、raw 不动，严格重放照常给出 `resolved true`；开启派生时同样的材料会被拒绝（报告 02 的 1.5 节；`verification/sim/a1/tamper.out`）。若 Agent 能写套件文件，“裁判固定”在这里有完整性缺口。
3. **`$switch` 投机派发。** 选择值未定时同轮派发全部分支（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) 第 432–440 行），作者文档只承诺了 `$if`/`$first` 的分轮派发，没有写明 `$switch` 的行为。
4. **共享回执库让离线评估看到的信息多于上线。** 回执库按案例累积所有候选的实测读数再交回服务（[runtime.py](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/cli/iteration/runtime.py) 第 189–193、276–280 行），配合 `$if` 的“两支同值”判定与 `$default`，冻结结论可能比上线更确定，甚至翻转（命题 C 的四行表；报告 02 的 1.2 节）。读取的阻断还有一条规则看的是“哪些读取已有答复”：必需参数里有“只来自输入”的非已知值时读取立即定值，而这个判断随求值路径而变（Interpreter.java 第 540–556 行）。多出来的回执即便落在被 `and` 吸收的项里，也能改变读取的状态；一次请求多个出口时，同一程序在自己的回执上重放也不一定复现（命题 C 的第二个反例；报告 02 的 1.2 节破口二）。`choose`、`ablate`、`judge` 都在共享库上比较候选，`demand` 发现不了这些差异。
5. **`NEEDS_MEASUREMENT` 比较的是计数。** 候选在案例甲上新增一个 `incomplete`、同时在案例乙上修好一个 error，技术失败总数不变，就不会被标出（报告 02 的 4.1 节第 18 条）。
6. **没有 Under 报告，`ablate` 只做留一。** 引擎有静态过近似（`reachable-description/1`）和运行期第一波缺口（`demand`），没有“无论守卫如何都必然派发”的静态下界；`ablate` 不做成对或全子集遮蔽，共享覆盖的案例在它的报告里隐身（定理 D）。

---

## 6　练习与完整解答

### 练习 1（L1 概念直觉）

下面是同一份父版程序的五处改动。父版有一个第一跳面板 `effects.panel`（一次 `jev@1` 读取，多题，返回 Record，含 `stain`、`hole` 等字段），以及一个只在部分案例上读过的专项读取 `effects.special`。对每处改动回答三个问题：改后程序在三档层级里属于哪一档；修改后旧回执能否复用；需要补测哪些案例。

1. 纯规则改写：把 `"=effects.panel.stain or effects.panel.hole"` 改成 `"=effects.panel.stain or (effects.panel.hole and features.bigOrder)"`，其中 `features.bigOrder` 只由输入算出。
2. 改阈值：面板的 `decode` 里 `tau_yes` 从 0.8 改到 0.7。
3. 把读取包进 `$if`：原来写 `"=features.carrierPresent and effects.special"`，改成 `{"$if": "=features.carrierPresent", "then": "=effects.special", "else": false}`。
4. 往面板里加一题 `shadow`。
5. 新增一条读取 `effects.sameColor`，它的 `state` 里用 `{"$expr": "=effects.tagColor"}` 引用另一条返回枚举的读取 `effects.tagColor`。

**解答。**

1. **档位不变**（这处改动不涉及任何读取）。只改 `decisions`，所有站点的测量身份与读取键都不变，旧回执全部严格可用；`features.bigOrder` 只依赖输入，不需要任何新读数。**补测：无。**用 `choose` 冻结重放即可得到完整结果。
2. **档位不变。**解码只进读取键，测量身份不变；冻结命令默认开启派生重解码，从 raw 按 0.7 重解码，读数标 `DERIVED_DECODE`。**补测：通常无。**两处例外：若关闭派生，所有面板读取都缺严格匹配，全部 `incomplete`；若降阈值后某些案例的面板字段由假变真，而它是某个 `$if` 的守卫，这些案例会走进新分支，分支里的读取若没有回执，就要补测这些案例（命题 B(c)，即小世界 B 的情形 (ii)）。
3. **从“两侧同轮派发”变为 Selective。**读取键与定义位置无关，把读取包进 `$if` 不改变它（[identity.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/docs/identity.md) 第 31 行），旧回执严格可用。**补测：无**，并且以后的新案例在 `carrierPresent` 为假时不再派发 `special`。要注意值语义的一处差别：`carrierPresent` 若是未决值、而 `special` 没有回执，`and` 会派发 `special`，若它答 false 就得 false；`$if` 不派发，结果是未决。这可能增加未决数，触发 `choose` 的 `NEW_UNRESOLVED`。本题里 `carrierPresent` 只由输入算出、总是已知，所以不受影响。
4. **档位不变，但这是代价最大的改动。**题目进入测量身份，整个面板的测量身份改变，**所有案例**的面板回执作废；同一面板里其他题的答案也可能随上下文改变。**补测：面板覆盖的全部案例。**
5. **受限 Monad。**`sameColor` 的实际参数含 `tagColor` 的解码值，测量键要等 `tagColor` 有值才知道。`tagColor` 的旧回执不受影响；`sameColor` 是新站点，**补测：所有需要它的案例**，且必须分两轮：先确保 `tagColor` 有回执，再派发 `sameColor`。以后若只改 `tagColor` 的解码阈值，凡是解码值因此改变的案例，`sameColor` 的测量键也随之改变，需要在这些案例上重测。若业务允许，改写成“两端独立提取颜色、纯规则比较”更好（[ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 第 19 行）。

### 练习 2（L2 计算推导）

**(1) 调用数。** 面板覆盖可见集的 450 个案例，守卫在 9% 的案例上为真；专项读取每案 1 次。分别计算三种写法的调用数与相对“无守卫全读”的节省比例：(a) 无守卫，全部案例读专项；(b) 惰性守卫，守卫来自已有回执；(c) 守卫本身也要新读一次（每案 1 次）。再问：守卫的单价要低到专项单价的多少倍以下，(c) 才比 (a) 省？

**(2) 留一不可加。** 输出为三条规则的析取 $R_1\vee R_2\vee R_3$，所有事实已知，代价 $L=2\,\mathrm{FP}+\mathrm{FN}$。六个案例的命中表如下（1 表示该规则命中）：

| 案例 | $R_1$ | $R_2$ | $R_3$ | 参考 |
|---|---|---|---|---|
| 1 | 1 | 1 | 0 | 正 |
| 2 | 1 | 1 | 1 | 正 |
| 3 | 1 | 0 | 1 | 正 |
| 4 | 0 | 1 | 0 | 负 |
| 5 | 0 | 1 | 1 | 负 |
| 6 | 0 | 0 | 1 | 正 |

求每条规则的留一差值、三条同时遮蔽的差值，指出不可加来自哪些案例，并说明 `ablate` 会怎样标注这三条规则。

**解答 (1)。** 守卫期望为真 $450\times0.09=40.5$ 例。

- (a) 无守卫全读：450 次。
- (b) 惰性守卫，守卫免费：$40.5$ 次，节省 $1-40.5/450=91.0\%$。若恰有 41 例为真，是 41 次，节省 90.89%。
- (c) 守卫也要新读：$450+40.5=490.5$ 次，比全读**多** 9.0%（41 例时 491 次，多 9.11%）。

(c) 比 (a) 还贵，原因很简单：每案都要先付一次守卫，守卫省下的只是 91% 案例上的专项，而守卫本身花掉了 100% 案例上的一次。设守卫单价 $c_g$、专项单价 $c_s$，(c) 的花费是 $c_g n + c_s\cdot 0.09n$，比 (a) 的 $c_s n$ 少的条件是

$$\frac{c_g}{c_s}<1-0.09=0.91 .$$

在“每次调用计 1 次”的预算口径下（$B$ 按次数计），$c_g=c_s$，(c) 永远不省。只有守卫明显更便宜时才省：$c_g/c_s=1/4$ 时花费折合 153 个专项单价，省 66.0%；$c_g/c_s=1/2$ 时 265.5，省 41.0%。阶段 1 那 96% 的节省，前提是守卫来自已有回执，属于 (b)。结论：**惰性守卫的收益主要来自“守卫已经付过钱”，而不是 `$if` 本身。**

**解答 (2)。** 全开时六例都判正：TP 为案例 1、2、3、6，共 4 个；FP 为案例 4、5，共 2 个；$L=2\times2+0=4$。各案例的覆盖集与翻负代价变化 $\Delta_x$：

| 案例 | $\mathcal M(x)$ | $m_x$ | $\Delta_x$ |
|---|---|---|---|
| 1 | $\{R_1,R_2\}$ | 2 | $+1$ |
| 2 | $\{R_1,R_2,R_3\}$ | 3 | $+1$ |
| 3 | $\{R_1,R_3\}$ | 2 | $+1$ |
| 4 | $\{R_2\}$ | 1 | $-2$ |
| 5 | $\{R_2,R_3\}$ | 2 | $-2$ |
| 6 | $\{R_3\}$ | 1 | $+1$ |

由定理 D，留一只统计 $m_x=1$ 的案例：

- 遮 $R_1$：没有案例只被 $R_1$ 覆盖，$\Delta L=0$。
- 遮 $R_2$：案例 4 翻负，误报消失，$\Delta L=-2$。
- 遮 $R_3$：案例 6 翻负成漏判，$\Delta L=+1$。

单独遮蔽差值之和 $0+(-2)+(+1)=-1$。三条同时遮蔽，六例全部翻负：$\Delta L=+1+1+1-2-2+1=0$（遮蔽后 FN 为 4、FP 为 0，$L=4$，与全开相同）。差额 $0-(-1)=+1$，正好是 $m_x\ge2$ 的案例之和：$\Delta_1+\Delta_2+\Delta_3+\Delta_5=1+1+1-2=+1$。不可加来自案例 1、2、3（共享的真正例）和案例 5（共享的误报）。

再看两两遮蔽，同样只需数 $\mathcal M(x)\subseteq U$ 的案例：遮 $R_1,R_2$ 为 $-1$；遮 $R_1,R_3$ 为 $+2$；遮 $R_2,R_3$ 为 $-3$。最后一项最有启发：案例 5 这个误报由 $R_2$、$R_3$ 共同支撑，任何一次留一都去不掉它，只有两条一起遮才能让它消失。

`ablate` 的标注：$R_2$ 的 `lost_tp=0`、`removed_fp=1`，边际精确率 $0/(0+1)=0$，$\Delta L=-2<0$，标“净有害”；因为 `removed_fp` 不到 3，不会另标“低精确率高误报”。$R_3$ 的 `lost_tp=1`、`removed_fp=0`，边际精确率 1，$\Delta L=+1$，是最大的正值，标“高贡献”。$R_1$ 的边际精确率分母为 0，记为 `null`，$\Delta L=0$，没有任何标注，看上去可以随手删掉，可它和别人共享了 3 个真正例。读这份报告的正确方式是：$R_2$ 可以删；$R_1$ 的 0 不代表无用；案例 5 这个误报不会出现在任何单元的 `removed_fp` 里，要靠成对遮蔽或[第 10 章](vol4-ch10-combinatorial-optimization-and-module-selection.md)的分账方式才能看见。

### 练习 3（L3 真实架构决策）

你要给污渍分支加一道“是否为光照阴影”的反证题。设第一跳面板覆盖可见集的 450 个案例，污渍分支在其中命中 21 例。（21 个命中、15 TP / 6 FP、精确率 71.4% 这组数出自复盘文档第三节第 2 行，文档没有写明是在哪份人口上测得；这里把它放进可见集面板作为练习设定。）三种写法：

- (a) 把反证题加进第一跳面板；
- (b) 写成独立读取，与原分支 `and`；
- (c) 写成 `$if 原分支命中 then 反证读取`。

分别给出调用数、对已有回执的影响、对其他分支是否可能产生连带变化、能否被 `ablate` 单独遮蔽，然后做出选择，并说明在什么条件下会改选另一种。

**解答。**

先把三种写法的后果逐项列出（记原分支读数为 `stain`，它在面板回执里已有值；$u$ 为 `stain` 解码为 unknown 的案例数，仓库未提供该数）：

| | (a) 进面板 | (b) 独立读取 + `and` | (c) `$if` 守卫 |
|---|---|---|---|
| 在现有 450 例上补测 | 450 次（整个面板重测） | $21+u$ 次 | 21 次 |
| 以后每个新案例（`stain` 待答） | 1 次面板 | 2 次（两侧同轮派发） | 1 次面板，命中时再加 1 次 |
| 450 个新案例合计（命中率同为 21/450） | 450 | 900 | 471 |
| 已有回执 | 面板回执全部作废 | 全部保留 | 全部保留 |
| 其他分支连带变化 | 可能：面板其他题都换成新测量 | 冻结补测时无；在线时若开启合批，可能与同轮面板合批 | 无：反证读取在后一轮，不与面板同轮 |
| `ablate` 能否单独遮蔽 | 不能作为效应单元：它只是 `effects.panel` 的一个字段，遮 `effects.panel` 会连带所有分支 | 能：`effects.shadow` 是独立效应单元 | 能，同 (b) |

几处计算与理由：

- (b) 的补测数是 $21+u$ 而不是 21：`and` 遇到已知 false 立即定案（[Interpreter.java](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/engine/runtime/src/main/java/dsl/runtime/run/Interpreter.java) 第 372–374 行），所以 `stain` 为假的案例不要求反证读取；但 `stain` 为 unknown 时没有吸收元，反证读取照样被要求。(c) 在 `stain` 为 unknown 时不为分支派发，只要 21 次。
- 新案例上，`stain` 本身待答。(b) 两侧同时待答，同一轮都派发，每案 2 次，450 案 900 次；(c) 先补 `stain`，命中才补反证，$450+21=471$ 次。(b) 比 (c) 多 429 次，多 91.1%。

(c) 的推荐写法如下。`$default` 包住反证读取：反证读不准（unknown）时保留父版的判正，避免新增未决而触发 `NEW_UNRESOLVED`。

```json
{
  "effects": {
    "shadow": {
      "$read": "jev@1",
      "binding": {
        "request": {
          "model": "example-model@1",
          "questions": {
            "shadow": {
              "type": "choice",
              "instructions": "图中被标为污渍的区域是否只是光照形成的阴影",
              "criteria": {"yes": "明确只是阴影", "no": "明确不是阴影", "unknown": "无法判断"}
            }
          },
          "state": {"images": {"$expr": "=inputs.images"}}
        },
        "decode": {"mode": "yes_no_at_least@1", "thresholds": {"tau_yes": 0.8, "tau_no": 0.8}}
      },
      "returns": "Bool"
    }
  },
  "decisions": {
    "stainHit": {
      "$expr": {
        "$if": "=effects.panel.stain",
        "then": {"$default": "=not effects.shadow", "if_unknown": true},
        "else": false
      },
      "type": "Bool"
    }
  }
}
```

这里用 `$default` 是安全的：它的操作数只有一条读取，里面没有“条件未定、分支含读取”的 `$if`，命题 C 的翻转机制不会出现；反证读取没有回执时它是“等待中”，出口为 `incomplete`，而不是被当作 unknown 回退。另一个好处是：`ablate` 把 `effects.shadow` 遮成类型化 `$unknown` 时，`$default` 回退为 true，分支恰好还原成父版。所以这个效应单元的 $\Delta L$ 就是“加这道反证”的净贡献，没有把未决的代价混进来。

**决策：选 (c)。**

**依据。** 定理 A 与 3.4 节：`$if` 是唯一保证“未命中分支零派发”的构造，补测 21 次，新案例多付的调用只发生在命中案例上。3.5 节的身份表：独立读取不改变面板的测量身份，旧回执全部保留；它在守卫之后的一轮派发，不与面板同轮合批。命题 B：父版与候选的差别只在 21 个命中案例，补齐这 21 条回执后冻结重放完整，可以零调用比较。定理 D：反证读取是独立效应单元，能单独遮蔽、单独计价。

**要跑的最小实验与判读标准。**

1. `demand TASK candidate.json OUT --scope stain-hits.json`（范围为 21 个命中案例）。预期 21 条缺失读取，`valid: true`，`outside_changed_count` 为 0。若范围外有任何输出改变，说明写法碰到了别的分支，停下检查。
2. 按 [ITERATION.md](https://github.com/Rajahn/engine-cli-minimal/blob/b831a5fc14a13e68c0a8b82d17bb55c3c2373ee5/ITERATION.md) 步骤五，先在目标与保护各至多 12 例上试读，过线后补齐 21 例。
3. 冻结重放后数反证在 21 例里去掉了几个 FP（记 $f$）、误伤了几个 TP（记 $t$）。代价变化 $\Delta L=t-2f$，**$\Delta L<0$ 等价于被去掉的命中集合的边际精确率 $t/(t+f)<2/3$**。分支精确率变为 $(15-t)/(21-t-f)$，几个关键格点：$t=0$ 时需 $f\ge3$ 才到 80% 以上（$f=3$：83.3%，$\Delta L=-6$）；$t=1,f=3$：82.4%，$\Delta L=-5$；$t=2,f=3$：81.3%，$\Delta L=-4$；$t=2,f=1$：72.2%，$\Delta L=0$，按 `choose` 的风险窗口与复杂度规则不会胜过更简单的父版。
4. `choose` 与父版比较（候选不得新增未决，也不得新增技术失败）；`ablate` 读 `effects.shadow` 单元的 $\Delta L$ 与上一步核对一致。
5. 采用仍按 `judge blind … --fixed --max-gap g --verdict-only` 的三条件。

**为什么不选另两种。** (a) 让 450 条面板回执全部作废，重测 450 次换来的只是 21 个案例上的一道题；面板其他题的读数也会变，其他分支的指标随之变化，候选和父版的差别不再只来自反证题，`ablate` 也分不出这道题的贡献。(b) 在现有回执上只多花 $u$ 次，但在新案例上每案多付一次，450 案多 429 次；在线开启合批时，它还可能和面板同轮合批，改变面板的实际测量身份。

**什么条件下改选。**

- **改选 (b)**：如果 $u$ 不小，并且这些 `stain` 为 unknown 的案例多数是负例。`and` 的强 Kleene 语义让“unknown and false = false”：反证读取一旦确认是阴影，就把这些原本未决的案例定为判负。按引擎口径，未决负例要按 $w_{FP}=2$ 收费，每定案一个负例省 2。这时多花的 $u$ 次调用可能值得，但需要在试读里实测这批案例的反证结果，而不是凭印象。另一种情形是线上延迟敏感、多一轮等待的代价高于多付的调用。
- **改选 (a)**：如果第一跳面板本来就要整体重做（例如题面要改，见[第 4 章](vol2-ch04-signal-detection-and-calibration.md)讨论的面板饱和问题），反正 450 次重测躲不掉，而反证又必须和污渍题在同一视觉上下文里一起判断，那就趁重做时一并加进去，然后对新面板重新跑 `ablate` 与 `choose`。

---

## 本章小结 · 下一章

- 调用数的静态上界依赖“无循环、读取只写在文本里”：在受限 DSL 里它是站点级的真定理（定理 A），在通用脚本里一般不可判定。
- 引擎是**受限的 Monad**：站点静态可列，但请求参数可以引用其他读数，测量键要分轮才知道；`$if`/`$first` 分轮惰性，`and`/`or` 同轮并发，`$switch` 投机派发。
- 旧回执认不认得出，由测量身份决定：规则、定义名、包进 `$if` 都不影响；题面、选项、模型、`state` 结构、`sample`、合批上下文都影响；解码只进读取键，可派生重解码。
- 零调用重放是逐案判据（命题 B）：保持测量身份不够，还要路径不走到库里没有的地方；`demand` 报的是第一波缺口。
- 冻结重放回答的是“如果读数就是这批回执”（命题 C）；共享回执库、多出口运行和 `$default` 会让它与上线不同。只请求计分出口、只用自己的回执时逐案一致（第 12 章推论 1），其余情形要抽样实跑核对。
- 遮蔽就是溯源多项式置 0；留一差值只看独占覆盖的案例，共享覆盖的案例在留一账上隐身（定理 D）。

本章一直把读取的结果当作给定的值。可是一次读取返回的不是“真/假”，而是一个概率，`tau_yes` 设在哪里，决定了它变成哪个布尔值。[第 4 章](vol2-ch04-signal-detection-and-calibration.md)回答：模型说 0.9，阈值应该设在哪里。

---

## 参考文献（仅列已核实条目）

1. McBride, C., Paterson, R. Applicative programming with effects. *Journal of Functional Programming*, 2008. DOI: 10.1017/s0956796807006326.
2. Capriotti, P., Kaposi, A. Free Applicative Functors. MSFP 2014. arXiv: 1403.0749.
3. Marlow, S., Brandy, L., Coens, J., Purdy, J. There is no fork: an abstraction for efficient, concurrent, and concise data access. ICFP 2014. DOI: 10.1145/2628136.2628144.
4. Mokhov, A., Mitchell, N., Peyton Jones, S. Build systems à la carte. *PACMPL* 2 (ICFP), 2018. DOI: 10.1145/3236774.
5. Mokhov, A., Mitchell, N., Peyton Jones, S. Build systems à la carte: Theory and practice. *Journal of Functional Programming*, 2020. DOI: 10.1017/s0956796820000088.
6. Mokhov, A., Lukyanov, G., Marlow, S., Dimino, J. Selective applicative functors. *PACMPL* 3 (ICFP), 2019. DOI: 10.1145/3341694.
7. Plotkin, G., Pretnar, M. Handlers of Algebraic Effects. ESOP 2009. DOI: 10.1007/978-3-642-00590-9_7.
8. Green, T. J., Karvounarakis, G., Tannen, V. Provenance semirings. PODS 2007. DOI: 10.1145/1265530.1265535.
9. Grädel, E., Tannen, V. Semiring Provenance for First-Order Model Checking. arXiv: 1712.01980, 2017.
10. Sun, Zheng, Chen, Xiao. Copula: Sound Sharing of Stochastic Nodes Across Runs of Agentic Systems. arXiv: 2612.00629, 2026.
