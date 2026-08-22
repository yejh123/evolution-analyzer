# GPQA medium 的 Sol Meta-Harness 性能分析

## 1. 范围

本报告分析 Meta-Harness 是否改善三个 GPQA worker，并研究候选性能与执行成本如何随搜索变化。

- `ROOT`：`exps/ma-bench/extracted/mh/sol/full/gpqa/medium/mh`。
- `s0`、`s1`、`s2`：三个独立 optimization seeds。
- 主要结果：搜索结束后的 Test 准确率，Test 对 optimizer 不可见。
- 搜索指标：Dev 准确率，越高越好。
- 候选成本：每题 context tokens，越低越好，不包含 proposer 成本。

三个 seed 共享相同的初始 Self-Refine worker。每个候选在 67 道 Dev 题上重复评估 3 次，最终 worker 在 66 道 Test 题上重复评估 3 次。

## 2. TL;DR

- 三个返回候选的 Dev 准确率均提高，候选成本均降低。
- 只有 s0 有可对齐的初始 Test，结果从 85.86% 降至 85.35%。现有证据不能证明整体 Test 性能提高。
- 最佳 Dev 候选均在 iteration 7 前出现。后续搜索没有提高性能上界，主要贡献是扩展 performance-cost frontier。

## 3. 实验设置

| 项目 | 设置 |
|---|---|
| Dataset | GPQA Diamond |
| Initial worker | Self-Refine |
| Proposer | `gpt-5.6-sol` |
| Worker model | `openai/gpt-5.6-luna` |
| Search | 18 iterations，每轮最多 2 个候选 |
| Selection | Dev accuracy 和 context tokens |
| Final evaluation | Sealed Test |

三个搜索最终都产生了可测试 worker，但均出现 proposer session errors，因此搜索状态记为“部分”。候选只要完成完整 Train 和 Dev 评估，就仍记为有效。

证据：`inspection.md#3.2`、`inspection.md#3.3`、`inspection.md#4.2`。

## 4. 实验结果

### 4.1 主结果

| Run | Final Test | Dev accuracy | Candidate cost | Status |
|---|---:|---:|---:|---|
| s0 | 85.35% | 84.08% → 90.55% | 1456 → 875 | 部分 |
| s1 | 85.35% | 83.58% → 90.05% | 1454 → 1111 | 部分 |
| s2 | 87.88% | 84.58% → 89.05% | 1437 → 358 | 部分 |

结论：搜索在 optimizer 可见的 Dev 指标上改善了全部三个 runs，同时降低了返回候选的执行成本，但没有证据表明这种改善稳定迁移到 Test。

证据：s0 的候选成本下降 39.9%，s1 下降 23.6%，s2 下降 75.1%。只有 s0 保存了真实初始 worker 的 Test，其结果下降 0.51 个百分点。s1 和 s2 的恢复摘要把已演化 worker 记作 genesis，不能提供原始 Test 基线。

证据位置：`s0/summary.json`、`s1/summary.json`、`s2/summary.json`、各 run 的 `workspace/history/scores.jsonl`。

### 4.2 每个 seed 的 Candidate 核心指标

#### s0

- 全部候选：27 个，均有效；Dev 中位数 87.06%，范围 82.09% 至 90.55%；成本中位数 925，范围 295 至 1916 tokens/题；最终 frontier 有 6 个候选。
- 返回候选：`cand009_consensus_appeal`，iteration 6，Dev 90.55%，成本 875 tokens/题。
- 主要改进：从直接解题扩展到 compact verification、challenger、选择性 consensus appeal、option falsification 和 terse constraint。

#### s1

- 全部候选：33 个，均有效；Dev 中位数 88.06%，范围 82.59% 至 90.05%；成本中位数 1192，范围 318 至 2981 tokens/题；最终 frontier 有 5 个候选。
- 返回候选：`cand013_adaptiveconsensus`，iteration 7，Dev 90.05%，成本 1111 tokens/题。
- 主要改进：引入多视角 consensus、分歧触发 adjudication、重复错误 guards 和 domain routing。

#### s2

- 全部候选：31 个，均有效；Dev 中位数 84.08%，范围 81.09% 至 89.05%；成本中位数 457，范围 312 至 2222 tokens/题；最终 frontier 有 3 个候选。
- 返回候选：`cand011_literal_ledger`，iteration 7，Dev 89.05%，成本 358 tokens/题。
- 主要改进：从 conservative 单次解题扩展到 selective verification，最终收敛为一次显式约束和选项审计。

证据位置：各 run 的 `workspace/history/scores.jsonl`、`workspace/RESUME.json#/method_state/frontier` 和返回候选源码。

完整候选数据见 [performance-points.csv](assets/performance-points.csv)。

## 5. 实验分析

### 5.1 总体结论

- **搜索指标稳定改善。** 三个返回候选的 Dev 准确率均高于初始候选，平均提高 5.80 个百分点。
- **候选执行成本稳定下降。** 三个返回候选均比初始候选更便宜，平均成本从 1449 降至 781 tokens/题，下降 46.1%。
- **性能提升较早进入平台期。** 三个 runs 都在 iteration 7 前找到最终最高 Dev 准确率，后续迭代没有继续抬高性能上界。
- **优化方向从通用反思转向受控决策。** 三个返回候选分别使用条件 appeal、分歧触发 adjudication 和单次约束审计，减少了无条件重复推理。
- **Test 泛化仍未得到支持。** 只有一个 run 保留可对齐的初始 Test，无法把单个下降结果推广为总体结论，也无法证明总体提升。

证据：主结果表、三个候选分布、返回候选源码和各 run 的 `summary.json`。

### 5.2 Performance over iterations

![Performance over iterations](assets/performance-by-iteration.png)

结论：三条历史最佳曲线都在前 7 个 iterations 内进入平台期，后半程没有产生新的最高 Dev 准确率。

证据：淡色点表示所有有效候选，阶梯线表示截至当前 iteration 的最佳 Dev 准确率，空心圆和菱形分别表示初始候选与返回候选。纵轴使用 80% 至 92% 的聚焦范围。

### 5.3 Performance-cost frontier

![Performance-cost frontier](assets/performance-vs-cost.png)

结论：三个 runs 都找到了同时优于初始 worker 的候选，平均 Dev 提高 5.80 个百分点，平均成本下降 46.1%。

证据：彩色阶梯表示每个 run 的最终 Pareto frontier，空心圆和菱形分别表示初始候选与返回候选。三颗菱形都位于对应空心圆的左上方。

## 6. 局限

- 只有三个 optimization seeds，且三个搜索均为部分状态。
- s1 和 s2 缺少真实初始 worker 的 Test 结果，无法计算三 seed 的平均 Test 变化。
- Dev 候选记录没有候选级置信区间，小幅差异可能包含评估噪声。
