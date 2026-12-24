# 仿真脚本和原始输出

[总览](../README.md)

**都是合成数据，不调用模型，不含真实工单。** 唯一的例外是复盘里的几个聚合计数，写在脚本里。每条命令前加 `python3`，在它所在的目录里运行，屏幕输出就是右边那个文件。用 `;` 隔开的几条依次运行，输出接在一起。

## 环境

- Python 3.13，numpy 2.5。第三方库只有 numpy。
- `ENGINE_JAR`：引擎的 `engine-tools` 可执行包，第二轮的一部分脚本要用。脚本在回环地址起一个引擎，结束时关掉。
- `CAPE_REPO`：检出到 `65f147c95d4a13a0bfc7c1c03c4f216fc5d1d43d` 的本仓库目录，第一轮的三个脚本要用。
- 单条命令多数在一分钟内。

## 重跑过一遍

推送前按下面的命令全部重跑，和当时存下的输出逐份比对：

| 结果 | 份数 |
|---|---:|
| 逐字相同 | 126 |
| 只差打印的耗时 | 18 |
| 当时只存了节选，已换成完整输出，节选部分相同 | 3 |
| 当时没有存，这次补上 | 13 |
| 旧输出来自脚本改动之前，已换成新的 | 5 |

最后一类是 `round-3/cal_*.txt`、`round-3/rp1.txt` 和 `round-2/run_checks2.txt`。前三份换了随机种子，另两份各改了一处统计或报错文字。正文里的数字已按新输出更新，结论没有变。盲复现前两项的 3,350 次逐次结果也重跑过，也和当时逐字相同。

## round-1（第一轮：诊断）

对应[第一轮](../01-diagnosis.md)。`audit_v7b.py`、`derive.py`、`final_checks.py` 要先设 `CAPE_REPO`。

| 命令 | 输出 |
|---|---|
| `audit_v7b.py` | `audit_v7b.txt` |
| `derive.py` | `derive.txt` |
| `final_checks.py` | `final_checks.txt` |
| `aof_power.py` | `aof_power.txt` |
| `null_calibration.py 1 100` | `null_calibration_1.txt` |
| `pooling.py 1 6` | `pooling_1.txt` |
| `pooling.py 2 6` | `pooling_2.txt` |

## round-2（第二轮：重新设计）

对应[第二轮](../02-redesign.md)。`agent_loop*.py`、`fuse2.py`、`slices.py`、`accept.py` 不需要引擎，其余要设 `ENGINE_JAR`。

- `demo2.py`、`v6d.py`、`rpc.py`、`agent_loop.py` 是被别的脚本引用的模块，`example.json` 是正文里那份示例程序，由 `example.py` 读入。
- `if_error.patch` 是试验用的引擎补丁，没有进入源码。`fuzz_err.py` 和 `err_now.py patched` 要用打过补丁的引擎，`ENGINE_JAR` 指向它。

| 命令 | 输出 |
|---|---|
| `run_checks2.py` | `run_checks2.txt` |
| `example.py` | `example.txt` |
| `fuzz.py 11 40 60` | `fuzz_11.txt` |
| `fuzz.py 12 40 60` | `fuzz_12.txt` |
| `fuzz.py 21 40 60` | `fuzz_21.txt` |
| `fuzz_err.py 13 40 60` | `fuzz_13.txt` |
| `fuzz_err.py 14 40 60` | `fuzz_14.txt` |
| `ondemand.py 1 100` | `ond_1.txt` |
| `ondemand.py 2 100` | `ond_2.txt` |
| `ondemand.py 3 100` | `ond_3.txt` |
| `ondemand.py 7 100` | `ond_7.txt` |
| `chain.py 1 1000` | `chain_1.txt` |
| `chain.py 2 1000` | `chain_2.txt` |
| `err_now.py` | `err_today.txt` |
| `err_now.py patched` | `err_patched.txt` |
| `fuse2.py 1` | `fuse2_1.txt` |
| `fuse2.py 2` | `fuse2_2.txt` |
| `fuse2.py 3` | `fuse2_3.txt` |
| `agent_loop2.py 5 200 160 .25` | `loop2_160__25.txt` |
| `agent_loop2.py 5 200 20 .25` | `loop2_20__25.txt` |
| `agent_loop2.py 5 200 40 1.0` | `loop2_40_1_0.txt` |
| `agent_loop2.py 5 200 40 .25` | `loop2_40__25.txt` |
| `agent_loop3.py 21 120 80 .25 .2 .06 .5 5 5` | `loop3_1.txt` |
| `agent_loop3.py 21 120 80 .25 .2 .06 .5 1 5` | `loop3_2.txt` |
| `agent_loop3.py 21 120 80 .25 .2 .06 .5 1 10` | `loop3_3.txt` |
| `agent_loop3.py 21 120 80 .25 .2 .05 .15 1 5` | `loop3_4.txt` |
| `agent_loop3.py 21 120 80 .25 .5 .06 .5 1 5` | `loop3_5.txt` |
| `agent_loop3.py 21 120 80 .25 .05 .06 .5 1 5` | `loop3_6.txt` |
| `agent_loop3.py 21 120 80 .25 0 .06 .5 1 5` | `loop3_7.txt` |
| `agent_loop3.py 21 120 80 .25 0 .05 .10 1 5` | `loop3_8.txt` |
| `agent_loop4.py 31 100 80 .25 .2 .06 .5 1 5` | `l4a.txt` |
| `agent_loop4.py 32 100 80 .25 .2 .06 .5 1 5` | `l4b.txt` |
| `agent_loop4.py 33 100 80 .25 0 .05 .15 1 5` | `l4c.txt` |
| `slices.py` | `slices.txt` |
| `accept.py` | `accept.txt` |

## round-3（第三轮：突破口）

对应[第三轮](../03-breakthrough.md)和[仿真明细](../04-simulations.md)。`world.py` 是共用的合成世界。

| 命令 | 输出 |
|---|---|
| `arithmetic.py` | `arithmetic.txt` |
| `climb.py 1 60000` | `climb1.txt` |
| `climb.py 2 60000` | `climb2.txt` |
| `climb2.py 3 50000` | `climb2_a.txt` |
| `climb2.py 4 50000` | `climb2_b.txt` |
| `balance.py` | `balance.txt` |
| `blame.py 11 60 0 0 1.8 2.8` | `blame_0_0.txt` |
| `blame.py 11 60 0 0.1 1.8 2.8` | `blame_0_0.1.txt` |
| `blame.py 11 60 1 0 1.8 2.8` | `blame_1_0.txt` |
| `blame.py 11 60 1 0.1 1.8 2.8` | `blame_1_0.1.txt` |
| `blame.py 11 60 0 0 1.9 2.9` | `cal_1.9_2.9.txt` |
| `blame.py 11 60 0 0 2.3 3.3` | `cal_2.3_3.3.txt` |
| `blame.py 11 60 0 0 2.6 3.8` | `cal_2.6_3.8.txt` |
| `remap.py 21 45` | `remap_1.txt` |
| `remap.py 22 45` | `remap_2.txt` |
| `remap.py 23 45` | `remap_3.txt` |
| `upgrade.py 5 900` | `upgrade.txt` |
| `step_proof.py 1 60 25` | `step_1.txt` |
| `step_proof.py 2 60 25` | `step_2.txt` |
| `acs.py 7 250 600` | `acs_600.txt` |
| `acs.py 7 250 1000` | `acs_1000.txt` |
| `acs.py 7 250 2000` | `acs_2000.txt` |
| `acs.py 7 250 4000` | `acs_4000.txt` |
| `acs2.py 5 120 600` | `acs2_600.txt` |
| `acs2.py 5 120 1000` | `acs2_1000.txt` |
| `acs2.py 5 120 2000` | `acs2_2000.txt` |
| `label_error.py` | `label_error.txt` |
| `yardstick.py 1 40 8` | `yard_1.txt` |
| `yardstick.py 2 40 8` | `yard_2.txt` |
| `metric_power.py 1 40 308` | `mp_308.txt` |
| `metric_power.py 2 40 1000` | `mp_1000.txt` |
| `metric_power2.py 1150 60 150`<br>`metric_power2.py 1308 60 308` | `mp2_a.txt` |
| `metric_power2.py 11000 60 1000`<br>`metric_power2.py 13000 60 3000` | `mp2_b.txt` |
| `noisy_yard.py 1 50 14` | `ny1.txt` |
| `noisy_yard.py 2 50 14` | `ny2.txt` |
| `selfcheck.py 1 40 8 .3 .2` | `sc1.txt` |
| `selfcheck.py 2 40 8 .15 .5` | `sc2.txt` |
| `selfcheck.py 3 40 8 .3 .2` | `sc3.txt` |
| `selfcheck.py 4 40 8 .10 .7` | `sc4.txt` |
| `iterate2.py 1 90` | `it2_1.txt` |
| `iterate3.py 1 65` | `it3_1.txt` |
| `iterate2.py 2 90` | `it2_2.txt` |
| `iterate3.py 2 65` | `it3_2.txt` |
| `iterate4.py 1 70 .3 .2 .08` | `it4_a.txt` |
| `iterate4.py 2 70 .15 .5 .08` | `it4_b.txt` |
| `iterate5.py 1 48 .3 .2 .08` | `it5_a.txt` |
| `iterate5.py 2 48 .15 .5 .12` | `it5_b.txt` |
| `iterate5.py 3 48 .10 .20 .08` | `it5_c.txt` |
| `iterate5.py 4 48 .10 .70 .20` | `it5_d.txt` |
| `iterate6.py 11 50 .3 .2 .08` | `it6_a.txt` |
| `iterate6.py 12 50 .10 .70 .20` | `it6_b.txt` |
| `iterate7.py 21 50 .3 .2 .08 0` | `it7_a.txt` |
| `iterate7.py 22 50 .3 .2 .08 .6` | `it7_b.txt` |
| `band.py 3 700 0` | `band_0.txt` |
| `band.py 4 700 1` | `band_1.txt` |
| `replay.py 1 12 3 4 .1 1.9` | `rp1.txt` |
| `replay.py 2 12 4 3 .1 1.9` | `rp2.txt` |
| `replay.py 11 14 3 4 .3 1.9` | `rp3.txt` |
| `replay.py 12 14 3 4 .3 2.3` | `rp4.txt` |
| `replay.py 21 14 3 4 .1 1.9` | `rp5.txt` |
| `replay.py 22 14 4 3 .1 2.4` | `rp6.txt` |
| `replay.py 31 30 3 2 .1 2.4` | `rp7.txt` |
| `replay.py 32 30 3 1 .1 2.8` | `rp8.txt` |
| `replay_mis.py 41 14 3 4 .1 1.9` | `rp9.txt` |
| `replay_mis.py 42 14 3 4 .3 2.3` | `rp10.txt` |
| `replay2.py 51 14 3 4 .2 2.1 0 15 0` | `rq1.txt` |
| `replay2.py 52 14 3 4 .2 2.1 .015 15 0` | `rq2.txt` |
| `replay2.py 53 14 3 4 .2 2.1 .03 15 0` | `rq3.txt` |
| `replay2.py 54 14 3 3 .4 2.1 .015 15 0` | `rq4.txt` |

## round-4（第四轮：标签治理）

对应[第四轮](../06-label-governance.md)第 5.3、6.2、6.5 节。这几份是这一轮新跑的，不在上面「重跑过一遍」的统计里。

| 命令 | 输出 | 回答什么 |
|---|---|---|
| `clean.py` | `clean.txt` | 程序不变，只改标签，成绩会虚高多少 |
| `reuse.py` | `reuse.txt` | 在同一批 308 张上挑版本，成绩会虚高多少 |
| `budget.py` | `budget.txt` | 多少张人工盲评能把准召估到多准 |
| `remedy.py` | `remedy.txt` | 只用 AI 标签，和 AI 分格加人工盲评，各读出什么 |
| `certify.py 1` | `certify_1.txt` | 多少张人工盲评能证明达标 |
| `certify.py 2` | `certify_2.txt` | 同上，换随机种子 |

## round-5（第五轮：全流程方法）

对应[第五轮](../07-method.md)。`world.py` 是共用的合成世界，`loop.py` 比较几种花人力的办法。同样不在「重跑过一遍」的统计里；放进来之后又各跑了一遍，输出逐字相同。

| 命令 | 输出 | 回答什么 |
|---|---|---|
| `loop.py 1 150` | `loop_1.txt` | 同样多的人工票，几种打法各把真实准召推到哪里；三把尺子差多少 |
| `loop.py 2 120` | `loop_2.txt` | 逐个改假设，结论在哪里变 |
| `loop.py 3 200` | `loop_3.txt` | 只复核不一致的票，召回为什么上不去 |
| `accept.py 300` | `accept.txt` | 验收、放权、检查人稳不稳，各要多少张票 |
| `gate.py 300 2500` | `gate.txt` | 旧标签会不会退掉好版本；一次改动该按哪条线收；目标换了怎么办 |
| `bridge.py 300` | `bridge.txt` | 两批票的有责率差距，能不能分清是票不同还是尺子不同 |

## critic（挑错）

对应[挑错与复现](../05-review.md)第二节。`remap_fn.py`、`acs_fn.py` 是被引用的模块，合成世界用的是 `round-3/world.py`。

| 命令 | 输出 |
|---|---|
| `claimA.py base 40` | `a_base.txt` |
| `claimA.py joint 25` | `a_joint.txt` |
| `claimA.py case 25` | `a_case.txt` |
| `claimA.py uneven 25` | `a_uneven.txt` |
| `claimA.py k5 20` | `a_k5.txt` |
| `claimB.py 1 60` | `b_1.txt` |
| `claimB2.py 1 60` | `b2_1.txt` |
| `claimC.py 21 400 600 money` | `c_money_600.txt` |
| `claimC.py 11 500 1000 money` | `c_money_1000.txt` |
| `claimC.py 22 300 2000 money` | `c_money_2000.txt` |
| `claimC.py 12 300 1000 count` | `c_count_1000.txt` |
| `bandx.py --runs 200 --tag "as published" --marks 5000,10000`<br>`bandx.py --runs 200 --bad 1 --tag "one mechanism 10x, random" --marks 5000,10000` | `d_base.txt` |
| `bandx.py --runs 150 --bias 1.25 --marks 5000,10000 --tag "belief error sd 1.25 (what blame.py itself shows after 40 near-line answers)"`<br>`bandx.py --runs 150 --common 1.0 --marks 5000,10000 --tag "one shared fact misjudged: common error sd 1.0"`<br>`bandx.py --runs 150 --noise .02 --marks 5000,10000 --tag "reviewer calls 2% of true-M hits non-M"` | `d_a.txt` |
| `bandx.py --runs 150 --noise .05 --marks 5000,10000 --tag "reviewer calls 5% of true-M hits non-M"`<br>`bandx.py --runs 150 --noise .10 --marks 5000,10000 --tag "reviewer calls 10% of true-M hits non-M"`<br>`bandx.py --runs 150 --bad 1 --biggest 1 --marks 5000,10000 --tag "most frequent mechanism is 10x riskier"` | `d_b.txt` |
| `iterF.py --runs 30 --tag "as in it5_a"` | `f1.txt` |
| `iterF.py --runs 30 --keep 1 --tag "same, look-perfect cases stay"` | `f2.txt` |
| `iterF.py --runs 40 --keep 1 --good .3 --trap .4 --which 0,1,2,3,4,7 --tag "stay, misleading .4"` | `f3.txt` |
| `iterF.py --runs 40 --keep 1 --good .15 --trap .5 --big .12 --which 0,1,2,3,4,7 --tag "stay, it5_b shares"` | `f4.txt` |
| `iterF.py --runs 40 --keep 1 --start_trap .06 --good .0 --topfix .3 --trap .0 --which 0,1,2,3,4,7 --tag "today's real blocker: 6% of false cases look perfect`<br>`useful proposals only clean the top"` | `f5.txt` |
| `iterF.py --runs 40 --keep 1 --start_trap .06 --good .15 --topfix .15 --trap .2 --which 0,1,2,3,4,7 --tag "same start, mixed proposals"` | `f6.txt` |
| `iterF.py --runs 30 --keep 1 --good .1 --trap .4 --big .2 --which 0,1,2,4,7 --tag "stay, few helpful"`<br>`iterF.py --runs 30 --keep 1 --good .1 --trap .7 --big .2 --which 0,1,2,4,7 --tag "stay, few helpful"` | `f7.txt` |
| `iterF.py --runs 30 --keep 1 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --which 0,1,2,4,7 --tag "stay, mature start (recall ~.35-.5)"`<br>`iterF.py --runs 30 --keep 1 --good .1 --trap .7 --big .08 --dlo 2.5 --dhi 3.0 --which 0,1,2,4,7 --tag "stay, mature start (recall ~.35-.5)"` | `f8.txt` |
| `iterF.py --seed 101 --runs 75 --keep 1 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --which 0,1,2,4,7 --tag "mature start, stay (new seeds)"` | `f9.txt` |
| `iterF.py --seed 102 --runs 75 --keep 0 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --which 0,1,2,4,7 --tag "mature start, traps heal as in iterate5"` | `f10.txt` |
| `iterF.py --seed 103 --runs 60 --keep 1 --good .03 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --which 0,1,2,4,7 --tag "mature start, stay, 3% helpful"` | `f11.txt` |
| `iterF.py --seed 104 --runs 60 --keep 1 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --noise .05 --which 0,1,2,4,7 --tag "mature start, stay, 5% arguable labels"` | `f12.txt` |
| `iterF2.py --seed 201 --runs 60 --which 0,1,2,3,4,5,6 --keep 1 --good .3 --trap .2 --big .08 --tag "W1 low start, traps persist"`<br>`iterF2.py --seed 202 --runs 60 --which 0,1,2,3,4,5,6 --keep 1 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --tag "W2 mature start, traps persist"` | `g1.txt` |
| `iterF2.py --seed 203 --runs 60 --which 0,1,2,3,4,5,6 --keep 1 --good .03 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --tag "W3 mature start, 3% helpful"`<br>`iterF2.py --seed 204 --runs 60 --which 0,1,2,3,4,5,6 --keep 1 --good .0 --topfix .2 --trap .2 --big .04 --start_trap .015 --dlo 2.7 --dhi 3.2 --tag "W4 only top-cleaning helps"` | `g2.txt` |
| `extras.py a`<br>`bandx.py --runs 60 --med=-1.0 --marks 10000 --tag "reservoir less pure, median risk 10^-1.0"`<br>`bandx.py --runs 60 --med=-0.3 --marks 10000 --tag "reservoir less pure, median risk 10^-0.3"` | `h1.txt` |
| `extras.py e 110` | `h2.txt` |
| `iterF3.py --seed 301 --runs 70 --which 0,1,2,3,4,5 --keep 1 --good .1 --trap .4 --big .08 --dlo 2.5 --dhi 3.0 --tag "W2 mature start, traps persist (new seeds)"`<br>`iterF3.py --seed 302 --runs 70 --which 0,1,2,3,4,5 --keep 1 --good .3 --trap .2 --big .08 --tag "W1 low start, traps persist (new seeds)"` | `k1.txt` |
| `iterF3.py --seed 303 --runs 70 --which 0,1,2,3,4,5 --keep 0 --good .3 --trap .2 --big .08 --tag "W0 the lead's own world: low start, traps heal"`<br>`iterF3.py --seed 304 --runs 70 --which 0,1,2,3,4,5 --keep 1 --good .0 --topfix .2 --trap .2 --big .04 --start_trap .015 --dlo 2.7 --dhi 3.2 --tag "W4 only top-cleaning helps (new seeds)"` | `k2.txt` |
| `trapcheck.py` | `trapcheck.txt` |

## blind（盲复现）

对应[挑错与复现](../05-review.md)第三节。写这些脚本的一方没有看过 `round-3/`。

前两项仿真先逐次跑出结果文件，再汇总成表。`$OUT` 换成任意空目录，这些结果文件没有放进仓库：
```bash
python3 s1.py clean real 0 400 $OUT/r1_clean.jsonl
python3 s1.py swapped real 0 400 $OUT/r1_sw_real.jsonl
python3 s1.py swapped nom 0 400 $OUT/r1_sw_nom.jsonl
for n in 600 1000 2000; do python3 s2.py $n 0 400 $OUT/r2_main_$n.jsonl '{"L":10}'; done
for n in 600 1000; do python3 s2.py $n 0 400 $OUT/r2_str_$n.jsonl '{"L":10,"do":[],"batches":8}'; done
python3 s2.py 2000 0 150 $OUT/r2_str_2000.jsonl '{"L":10,"do":[],"batches":8}'
```

| 命令 | 输出 |
|---|---|
| `s1_sum.py $OUT/r1_clean.jsonl $OUT/r1_sw_real.jsonl $OUT/r1_sw_nom.jsonl` | `s1_sum.txt` |
| `s2_sum.py $OUT/r2_main_600.jsonl $OUT/r2_main_1000.jsonl $OUT/r2_main_2000.jsonl` | `s2_sum_main.txt` |
| `s2_sum.py $OUT/r2_str_600.jsonl $OUT/r2_str_1000.jsonl $OUT/r2_str_2000.jsonl` | `s2_sum_batches.txt` |
| `s1b.py 0 100 '{"swapped":false}'` | `o1b_clean.txt` |
| `s1b.py 0 100 '{"swapped":true,"margins":[3,1,6]}'` | `o1b_sw.txt` |
| `s1b.py 0 100 '{"swapped":false,"answers":[],"pc":0.05}'` | `o1b_pc005.txt` |
| `s1b.py 0 100 '{"swapped":false,"answers":[],"pc":2.0}'` | `o1b_pc2.txt` |
| `s2_var.py` | `o2_var.txt` |
| `s3.py base 0 2000` | `o3_base.txt` |
| `s3.py bad10 0 2000` | `o3_bad10.txt` |
| `s3.py sd1 0 2000` | `o3_sd1.txt` |
| `s3.py sd15 0 2000` | `o3_sd15.txt` |
| `s3.py noisy 0 2000` | `o3_noisy.txt` |
| `s1_checks.py` | `s1_checks.txt` |
| `s2_checks.py` | `s2_checks.txt` |
| `s3_checks.py` | `s3_checks.txt` |

## borderline-ranking（挑票的排序规则）

对应[仿真明细](../04-simulations.md)“挑票工具的排序规则”。`world.py` 造一份合成事实表，再调用本仓库的 `borderline` 命令；`OUT` 换成任意空目录。

| 命令 | 输出 |
|---|---|
| `rank4.py 1 8 2 1 .05 .02 .05 .1 700 .3 1 .7,.97,.97,.5,.4,.4` | `c1.txt` |
| `world.py 1 5 2 1 .05 .02 .05 .1 700 .3 1 .7,.97,.97,.5,.4,.4 OUT` | `e1.txt` |
| `rank4.py 2 8 3 1 .05 .02 .05 .1 700 .3 1 .7,.97,.97,.5,.4,.4` | `c2.txt` |
| `world.py 2 5 3 1 .05 .02 .05 .1 700 .3 1 .7,.97,.97,.5,.4,.4 OUT` | `e2.txt` |
| `rank4.py 3 8 3 1 .05 .02 .05 .1 700 .4 2 .8,.7,.85,.8,.5,.5` | `c3.txt` |
| `world.py 3 5 3 1 .05 .02 .05 .1 700 .4 2 .8,.7,.85,.8,.5,.5 OUT` | `e3.txt` |
| `rank4.py 4 8 1 1 .05 .02 .10 .2 700 0 1.5 .7,.97,.97,.5,.4,.4` | `c4.txt` |
| `world.py 4 5 1 1 .05 .02 .10 .2 700 0 1.5 .7,.97,.97,.5,.4,.4 OUT` | `e4.txt` |

## 没有放进来的

- 早期草稿和被替换掉的脚本。
- 盲复现的逐次结果文件。
- 论文全文。
