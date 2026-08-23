# Meta-Harness 在 xRouteBench/video 上的路由性能分析

## 1. Overview

### 1.1 Scope and question

本报告分析单一 causal search unit `router-video-seed0`。`ROOT` 为 `../exps/router-harness-opt-meta-harness-pareto-fit-basic-gpt56luna-seed0-202608200334`；候选域包含 `baseline` 和 `candidate_0001` 至 `candidate_0010`，optimizer-control 状态不作为候选。

问题是搜索是否改善 optimizer 可见的 Dev 表现或其对齐成本，以及唯一 selected output 有何外部 Test 结果。报告量化性能、选择和成本，不分析 lineage、proposal reasoning 或机制因果。

### 1.2 TL;DR

这次搜索没有提高 Dev `avg_perf`：10 个有效 state 都是 7.32%。唯一 selected output `candidate_0004` 把对齐 Dev 成本从 baseline 的 0.145 降至 0.129 mUSD/查询，下降 10.55%；其外部 Test `avg_perf` 为 29.63%，但 baseline 没有 Test 记录，所以不能声称准确率提升。

最终 6 个 method-frontier 成员具有相同 Dev performance 和 cost。单个 seed、一个无效 state、Dev 并列和缺失 Test baseline 是主要证据边界。

## 2. Key concepts

最细的 state 是一个由 `candidate_id` 标记、由 `workspace_sha256` 确认内容的完整候选快照。原生顺序为 baseline 后接 iteration 1 到 10；显示坐标映射为 `baseline=0`、`candidate_000N=N`，只表示记录顺序，不表示因果、影响或时间距离。

CSV 的唯一可比优化指标是 41 个 Dev 任务上的 `avg_perf` 百分比，越高越好；唯一对齐成本是同一次 Dev lifecycle 的 `avg_cost_usd`，换算为 mUSD/查询，越低越好。每个 state 只有一次所选 Dev 指标 observation；Train 是有效性的前置评估，Test 是搜索不可见的外部结果，二者不混入 CSV。

`valid` 要求 Train 和 Dev 都成功，`invalid` 表示显式评估失败；selected output 是 summary 指定的唯一 `best_candidate_id`。method frontier 是运行明确记录的 Dev 两目标保留集合，不是分析者推导的 non-dominated envelope。

证据：`ROOT/evolution/evaluations.jsonl#line=1-11`；`ROOT/config.json#/objectives`；`ROOT/summary.json#/dev_frontier`；`ROOT/evolution/final-test/evaluations.jsonl#line=1-6`。

## 3. 实验设置

- 任务是 xRouteBench/video，候选是可在 160 个 Train 查询上拟合的完整路由插件；Dev 有 41 个任务，Test 有 27 个任务。
- proposer 是使用 `gpt-5.6-luna` 的 Codex coding agent；搜索最多 10 次 proposal，最终以 `max_iterations` 完成，未设置可靠的 optimizer 美元上限，且 coding-agent cost 为 `null`，不能把 optimizer spend 当作候选成本。
- 有效 state 必须依次完成 Train 和 Dev，并返回两个配置目标；`candidate_0001` 在 Train lifecycle 显式失败。
- 方法按 Dev `avg_perf` 最大化和 `avg_cost_usd` 最小化维护 frontier，再仅按第一项 Dev 目标和 candidate ID 确定一个 selected output；Test 不参与选择。

证据：`ROOT/config.json`；`ROOT/evolution/evaluations.jsonl#line=2`；`ROOT/summary.json#/optimizer`；`ROOT/summary.json#/best_candidate_id`。

## 4. 实验结果

### 4.1 主结果

| Search unit | Selected output | Dev 主指标 | 对齐 Dev 成本 | Search status |
|---|---|---:|---:|---|
| `router-video-seed0` | `candidate_0004`，Test 29.63% | 7.32% 到 7.32% | 0.145 到 0.129 mUSD/查询 | completed，`max_iterations` |

`candidate_0004` 是唯一 selected output，Dev `avg_perf` 为 3/41，即 7.32%，Dev 成本为 0.129 mUSD/查询；它的 Test `avg_perf` 为 8/27，即 29.63%，Test 成本为 0.234 mUSD/查询。候选身份在 Dev、Test 和 summary 中由同一 `workspace_sha256` 对齐。

证据：`ROOT/evolution/evaluations.jsonl#line=5`；`ROOT/evolution/final-test/evaluations.jsonl#line=1`；`ROOT/summary.json#/best_candidate_sha256`。

### 4.2 State 指标与有效性

共恢复 11 个候选 state，其中 baseline 加 9 个 proposal candidates 为 `valid`，`candidate_0001` 为 `invalid` 且指标为空。10 个有效 state 的 Dev `avg_perf` 全部为 7.3170731707%，Dev 成本范围为 0.1293817073 到 0.2978207317 mUSD/查询，中位数为 0.1293817073。

最终 method frontier 明确包含 `candidate_0004`、`candidate_0005`、`candidate_0006`、`candidate_0007`、`candidate_0009`、`candidate_0010`。这 6 个内容身份不同的 state 具有相同 Dev 坐标，CSV 保留全部 6 行及其 `frontier=true`，没有把重合点合并，也没有重算 analytical envelope。

Test 是另一套 assessment protocol，仅覆盖 6 个冻结 frontier members；其 `avg_perf` 为 25.93% 或 29.63%。这些结果不参与 Dev 图、frontier 或 selected-output 决策。

证据：`ROOT/evolution/evaluations.jsonl#line=1-11`；`ROOT/summary.json#/dev_frontier`；`ROOT/evolution/final-test/evaluations.jsonl#line=1-6`。完整清单见 [`performance-points.csv`](assets/performance-points.csv)。

## 5. 实验分析

### 5.1 总体结论

唯一得到支持的改进是同一 Dev 指标下的成本下降。selected output 相比 baseline 的 Dev `avg_perf` 不变，对齐 Dev 成本下降 0.0153 mUSD/查询；一个运行中的并列结果不能证明路由机制提高准确率或能泛化到新样本。

### 5.2 Performance over display coordinates

![Performance over display coordinates](assets/performance-by-iteration.png)

淡色点表示 10 个有效 observations，阶梯线表示截至各显示坐标的最佳 Dev `avg_perf`，空心圆表示 initial，菱形表示唯一 selected output。所有点均为 7.32%；无效的显示坐标 1 保留在 CSV，但不进入图，整数横坐标不表达 lineage。

### 5.3 Cost-performance tradeoff

![Cost-performance tradeoff](assets/performance-vs-cost.png)

横轴是线性 mUSD/查询，所有 10 个有效 state 都有对齐 Dev 成本。实心点是运行明确记录的 method-frontier 坐标，粗线由这些点生成并延伸到最高观测成本；6 个 frontier members 坐标完全重合，图像重合不减少 CSV 中的成员数，空心圆和菱形分别标记 baseline 与 selected output。

## 6. 局限

只有一个 seed，Dev 只有 41 个任务且有效 state 的主指标全部并列，因此无法估计跨 seed 稳定性或分辨细小 performance 差异。Test 缺少 baseline 且只评估 Dev frontier，外部绝对结果不能转换为演化增益；本分析也不从候选代码差异推断因果机制。
