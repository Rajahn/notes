# 归档脚本

[归档说明](../README.md)

三组脚本，是前几轮回答背后的计算，以前只在对话里用过。五轮研究目录自带的脚本在 [`clause-evidence-research/simulations/`](../clause-evidence-research/simulations/README.md)，十五章正文用的示例脚本在 [`verification/`](../../verification/README.md)，都不在这里。

**这些脚本只用合成数据，以及复盘文件里已经写明的汇总数字。** 不读真实个案，不调用大模型。代码和输出保持当时的样子，变量名和输出是英文；只改了一处：引擎代码的位置改成从环境变量 `ENGINE_REPO` 读取。

## 怎样运行

需要 Python 3.11 以上，不需要第三方库。命令都在脚本所在的目录里执行。

`review-190fbbb/` 和 `label-validity/` 里的一部分脚本要用到引擎仓库在提交 `190fbbb` 的代码。那个仓库是私有的，有权限的人先取出这个版本：

```bash
git clone https://github.com/Rajahn/engine-cli-minimal engine && git -C engine checkout 190fbbb
```

再把它的绝对路径告诉脚本，例如：

```bash
ENGINE_REPO=/绝对路径/engine python3 old_six.py
```

2026 年 12 月 24 日归档前重跑过：标着“已重跑”的，输出和当时逐字相同；标着“抽查”的，只重跑了一部分，那一部分相同。

## `review-190fbbb/`：评审提交 190fbbb

用在[第 5 次](../answers/05-review-190fbbb.md)、[第 6 次](../answers/06-target-precision-recall.md)和[第 7 次](../answers/07-why-recall-stalls.md)回答。

| 脚本和参数 | 查什么 | 要引擎代码 | 输出 | 复查 |
|---|---|---|---|---|
| `old_six.py` | 上一版的六处缺陷，在这个提交里修好没有。第 5 项有一行报错，是当时调用方式写错，改用 `rest.py small` 重查通过 | 是 | `old_six.txt` | 已重跑 |
| `guard2.py` | 没有读过新观察项的历史个案，会不会被当成“不触发” | 是 | `guard2.txt` | 已重跑 |
| `last.py` | 给首日个案也加上“不许新增误判”，结果怎样；新增命中里误判的比例 | 是 | `last.txt` | 已重跑 |
| `rest.py small` | 追问的先后次序；只靠店铺历史能不能定结论 | 是 | `rest_small.txt` | 已重跑 |
| `rest.py 11`、`12`、`13` | 新求解器和逐一枚举的结果是否一致，各 300 组随机实例 | 是 | `rest_11.txt` 等 | 抽查 |
| `published_counts.py` | 按旧计分重算净收益，以及精度的置信下限 | 否 | `published_counts.txt` | 已重跑 |
| `targets.py` | 把目标当作参数：精度、召回各取几档时，要找到多少件，允许错几件 | 否 | `targets.txt` | 已重跑 |
| `why.py` | 同一版程序在每批个案上，人判有责多少、找到多少、漏掉多少 | 否 | `why.txt` | 已重跑 |
| `sweep.py sweep` | 目标变化时，选出的规则怎样跟着变 | 是 | `sweep_a.txt` | 已重跑，用时略有不同 |
| `sweep.py history` | 历史个案“一件都不能多错”的要求会挡掉什么 | 是 | `sweep_b.txt` | 已重跑 |
| `buffer.py few 0 15` 等四条 | 开发时算出的精度比真实精度高多少。第一个参数是 `few` 或 `many`，后两个是起止编号，取 `0 15` 和 `15 30` | 是 | `buf_*.txt` | 抽查 |

## `label-validity/`：答案有错时，训练出来的规则会怎样

用在[第 8 次](../answers/08-label-validity.md)和[第 9 次](../answers/09-what-kind-of-problem.md)回答。

| 脚本和参数 | 查什么 | 要引擎代码 | 输出 | 复查 |
|---|---|---|---|---|
| `train_on_labels.py 384 0 100 sharp` 等四条 | 六种处理标注分歧的办法，各自训练出什么样的规则。参数依次是个案数、起止编号、边界个案好不好分（`sharp` 好分，`blurred` 不好分） | 是 | `out_*.txt` | 抽查 |
| `summary.py out_384_sharp.txt out_384_blurred.txt out_1000_sharp.txt out_1000_blurred.txt` | 汇总上面的结果 | 否 | `summary.txt` | 已重跑 |
| `audit_numbers.py` | 两套旧答案有多一致；抽 60 件能不能分清两种原因；混入已定案的个案，能不能发现标准变松的人 | 否 | `audit_numbers.txt` | 已重跑 |
| `questions.py` | 早一代系统里，事实记录相同、答案相反的个案有多少组，最大的几组占多少件 | 是，而且要能读到提交历史 | `questions.txt` | 抽查 |

`out_1000_sharp.txt` 跑了 45 轮，`out_1000_blurred.txt` 跑到第 27 轮时停下，汇总时只用写完整的 26 轮。

## `literature-checks/`：复核文献里的数字和说法

用在第三轮的文献笔记，对应的原始笔记在 [`reading-notes/`](../README.md)。都不需要引擎代码，都已重跑。

| 脚本 | 算什么 |
|---|---|
| `combine_facts.py` | 合并几个事实的把握时，相乘、平均、取最弱、调和平均四种办法，各有多大机会把“有一个事实不成立”的个案判成有责 |
| `sequential_reading.py` | 每个事实看到够把握为止，平均要看几遍；同一来源固定看错一部分时，多看几遍的价值很快到顶 |
| `prove_both_sides.py` | 既要证明有责、又要证明无责时，允许出错的额度要不要拆开 |
| `how_many_answers.py` | 要多少个答案，才能说误判率低于某个数；只有整单结论时，能推出多少事实 |
| `direct_negatives.py` | 直接问出“这个事实不成立”的答案，顶多少件只有整单结论的个案；参照答案有错时，精度会量成多少 |
| `auto_optimization.py` | 几篇自动优化论文里，开发时的提高有多少留得住；从几个版本里挑最好的，碰巧能高多少 |
