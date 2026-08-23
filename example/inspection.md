# Meta-Harness 在 xRouteBench/video 上的路由运行检查

## 1. Overview

### 1.1 实验与边界

本运行用 Meta-Harness 改写一个路由插件，使它为 xRouteBench/video 的问题选择 worker model；演化对象是包含 `router.py`、`trainer.py`、`config.yaml` 和 `__init__.py` 的完整候选快照。
运行从随机路由 `baseline` 出发，按 10 个 proposal sessions 生成 `candidate_0001` 至 `candidate_0010`。这些 session 读取并更新同一份持久化候选、评估、memory 和 frontier 状态，因此共同构成一个 causal search unit，本文称为 `router-video-seed0`。

本报告只恢复版本、搜索、评估和选择语义，不比较数值表现，不分析候选谱系，也不重建 proposal reasoning。

### 1.2 路径约定

- `ROOT`：`../exps/router-harness-opt-meta-harness-pareto-fit-basic-gpt56luna-seed0-202608200334`。
- `CODE`：`../efficient-harness-discovery`，只用于解释名义控制流。
- JSON 使用 `#/field`，JSONL 使用 `#line=N`，代码使用 `:line`。

## 2. Key concepts

### 2.1 版本身份与搜索单元

- 候选域包含 `baseline` 和 10 个 `candidate_000N` 快照，共 11 个 state；它们全部进入后续候选清单，包括评估失败但已持久化的 `candidate_0001`。
- `candidate_id` 是运行内别名，`workspace_sha256` 是最强的已记录内容身份；11 个 state 均有不同哈希，未发现身份冲突。
- optimizer-control 域包含 `evaluations.jsonl`、`memory/`、`usage.json`、session status 和逐轮 `dev_frontier`；这些状态控制下一轮搜索，但不是候选输出，因此不进入性能 CSV。
- 方法的最终 frontier 是 Dev 两目标下明确记录的保留集合；selected output 则是 `summary.json` 唯一指定的 `best_candidate_id`，两者不能混称。

证据：`ROOT/evolution/evaluations.jsonl#line=1-11`；`ROOT/summary.json#/dev_frontier`；`ROOT/summary.json#/best_candidate_id`。

### 2.2 顺序与生命周期

原生顺序是先评估 `baseline`，再执行 iteration 1 到 10。下游显示坐标定义为 `baseline=0`、`candidate_000N=N`；坐标只保留 proposal 顺序，不表示候选间因果关系、影响强度或等距时间。

每个候选从同一不可变快照依次执行一次聚合 Train lifecycle 和一次聚合 Dev lifecycle；Train 失败即停止该候选的评估。产物未记录 resume 或 checkpoint，搜索在第 10 次尝试后以 `max_iterations` 收尾。

证据：`CODE/experiments/router_harness_opt/evolution.py:198-216,293-338`；`ROOT/summary.json#/optimizer/stop_reason`。

## 3. 实验设置

### 3.1 任务与可编辑边界

xRouteBench/video 要求路由器依据视频问题选择一个 worker model。候选可训练完整插件，允许在 160 个 Train 查询上拟合；协议禁止 query embeddings 和 route-time LLM，Dev 有 41 个任务，Test 有 27 个任务。

证据：`ROOT/config.json#/capabilities`；`ROOT/evolution/dataset/manifest.json`；`ROOT/evaluations/001-dev-997df773ec00/protocol.json`；`ROOT/evaluations/021-test-d4fd9337330e/summary.json#/metrics/task_count`。

### 3.2 搜索配置

方法为 `meta_harness`，proposer 是使用 `gpt-5.6-luna`、`reasoning_effort=max` 的 Codex coding agent，optimizer seed 和 candidate seed 都是 0。配置最多 10 次迭代，session timeout 为 3600 秒，候选 lifecycle timeout 为 900 秒，未设置可靠的 optimizer 美元上限。
每轮 proposer 可见既有候选、Train 逐题 traces、Train 与 Dev 聚合评估、memory 和当前 frontier；其产物是一个新候选快照及报告。`usage.json` 属于 control state，且本运行的 coding-agent 美元成本为 `null`。

证据：`ROOT/config.json#/optimizer`；`ROOT/config.json#/runtime`；`ROOT/evolution/usage.json`；`CODE/experiments/router_harness_opt/evolution.py:231-258,535-550`。

### 3.3 评估与选择协议

优化主指标是 41 个 Dev 任务上的 `avg_perf`，越高越好；第二目标是同一 Dev lifecycle 的 `avg_cost_usd`，越低越好。每个有效 state 只有一次聚合 Dev observation，没有重复评估证据。
有效边界要求 Train 和 Dev 都返回全部配置目标。Train 结果及 traces 对 optimizer 可见并用于后续 proposal，但 Train 指标不是 Dev 主指标；`candidate_0001` 在 Train 初始化时显式失败，因此没有 Dev observation。

方法在 Dev `avg_perf` 和 `avg_cost_usd` 上维护 frontier，最终明确保留 6 个 state。冻结 frontier 后，方法对 6 个成员执行 Test；Test 对搜索不可见且不参与选择，随后仅按第一项 Dev 目标和 candidate ID 打破并列，唯一 selected output 是 `candidate_0004`。

证据：`ROOT/config.json#/objectives`；`ROOT/evolution/evaluations.jsonl#line=2`；`ROOT/summary.json#/dev_frontier`；`CODE/experiments/router_harness_opt/evolution.py:327-345,631-718`。

## 4. 方法执行

### 4.1 名义流程

1. 控制器读取不可变的 Train、Dev、Test 请求，验证 seed candidate，并创建持久化控制状态。
2. 控制器评估并发布 `baseline`，其快照、Train traces、Dev 聚合指标和当前 frontier 成为下一轮输入。
3. 每轮 proposer 读取既有候选与 control state，在临时目录中产出报告和新候选，控制器先持久化 session 用量与状态。
4. 通过接纳检查的候选先跑 Train，再跑 Dev；失败 state 仍保存快照和错误，有效 state 才加入评估映射并更新方法 frontier。
5. 完成第 10 次 proposal 后，控制器冻结最终 frontier，在 Test 上评估全部 6 个成员，再以 Dev 主目标确定一个 selected output。

证据：`CODE/experiments/router_harness_opt/evolution.py:184-213,228-338`。

### 4.2 实际搜索状态

| Search unit | 恢复 states | Dev assessments | Selected outputs | Search status |
|---|---:|---:|---:|---|
| `router-video-seed0` | 11 | 10 valid，1 Train invalid | 1，`candidate_0004` | completed，`max_iterations` |

10 个 proposal sessions 都由 coding agent 正常退出；`candidate_0001` 随后在 Train lifecycle 失败，其余 9 个 proposal candidates 和 baseline 均完成 Dev。最终方法 frontier 含 `candidate_0004`、`candidate_0005`、`candidate_0006`、`candidate_0007`、`candidate_0009`、`candidate_0010`。

证据：`ROOT/evolution/sessions/iteration-0001/session.json`；`ROOT/evolution/sessions/iteration-0010/session.json`；`ROOT/evolution/evaluations.jsonl#line=1-11`；`ROOT/summary.json#/dev_frontier`。

## 5. 目录与职责

```text
ROOT/
|-- config.json
|-- evolution/{candidates,sessions,traces,memory,evaluations.jsonl,final-test/}
|-- evaluations/
`-- summary.json
```

- `evolution/candidates/` 保存 11 个完整候选快照，`sessions/` 保存 10 次 proposer 调用，`traces/` 保存有效 state 的逐题 Train feedback。
- `evolution/evaluations.jsonl` 保存候选身份、Train/Dev 汇总、失败和逐轮 frontier，`memory/` 与 `usage.json` 保存 optimizer-control state。
- `evolution/final-test/evaluations.jsonl` 保存冻结 frontier 的 Dev 对齐信息与 Test 结果，`summary.json` 保存最终 frontier、单一 selected output 和停止状态。

## 6. 关键结论与解释边界

本例只有一个因果连通的 search unit 和一个候选域。搜索完成不等于每个 state 都有效；11 个 state 中有 10 个有效 Dev observation 和 1 个明确无效 state。
最终 frontier 是方法记录的 6 个候选集合，不是分析者根据 CSV 重算的包络。`candidate_0004` 是唯一 selected output；显示坐标相邻不证明它是后续候选的 parent，Test 也不证明任何改动造成性能变化。
