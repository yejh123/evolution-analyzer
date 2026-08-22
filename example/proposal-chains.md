# Meta-Harness 在 xRouteBench/video 上的 Proposal Chains

## 1. Overview

### 1.1 分析对象

本报告重建一次 Meta-Harness 运行中 `candidate_0001` 至 `candidate_0010` 的全部 proposal chains。每个 iteration session 恰好物化一个 candidate，因此本例把一次 session 视为一个 proposal，并追踪 proposer 在生成前使用的 evidence、形成的 reasoning、实现的重要 mechanisms、候选 outcome，以及下一轮 response。

分析重点不是复述候选报告，而是检查 proposer 提出的因果逻辑是否闭合：evidence 是否支持 diagnosis，mechanism 是否针对 diagnosis，outcome 是否实际检验 mechanism，以及后续 response 是否与结果一致。

### 1.2 主要结论

- 只有 `candidate_0002` 形成了直接闭合的因果链：明确 runtime error、单点修复、相同错误消失、生命周期恢复。
- `candidate_0003` 至 `candidate_0010` 都试图解决 Train 到 Dev 的泛化问题，但所有已评估候选的 Dev performance 仍为 7.32%。多数 outcome 只能评价完整候选，不能识别单个 mechanism 的因果效应。
- Proposer 后期能够根据失败结果返回 `candidate_0006` 重新分支，也能在 `candidate_0010` 中主动修正自己的阈值推理；但它多次使用 Train 结构代理隐藏泛化行为，缺少针对新增路径的触发率、命中率和反事实检查。
- `candidate_0006` 的 proposer 最终仍声称 `candidate_0005` 没有 aggregate evaluation，尽管当时读取的 `evaluations.jsonl` 已包含该记录。这是本次运行中最明确的 evidence 使用错误。

### 1.3 路径约定

- `ROOT`：源运行目录。
- `S/N`：`ROOT/evolution/sessions/iteration-000N/events.jsonl`。
- `R/N`：`ROOT/evolution/memory/reports/candidate_000N.md`。
- `E#line=N`：`ROOT/evolution/evaluations.jsonl` 的第 N 行。
- `SUM`：`ROOT/summary.json`。

## 2. Key concepts

### 2.1 Proposal chain

- **Proposer evidence** 是 candidate 生成前，proposer 实际读取并用于判断的信息。
- **Proposer reasoning** 是 proposer 从 evidence 推导 diagnosis 和改进方向的过程。它是 proposer 的主张，不自动视为事实。
- **Mechanism** 是 candidate 中具有独立作用路径的重要改动。阈值格式、重命名和防御性校验等细微变化不单列。
- **Outcome** 是与 candidate 对齐的 runtime、Train、Dev、cost 和 frontier 结果。
- **Response** 是 outcome 产生后，下一轮 proposer 或 controller 的可观察动作。
- **Analyst critique** 是事后对逻辑完整性和证据充分性的评价，与 proposer reasoning 严格分开。

### 2.2 Causal support

| Level | Definition |
|---|---|
| `direct` | Outcome 直接检验目标 failure，且改动足够单一，可以合理归因。 |
| `partial` | Outcome 与 candidate 对齐，但多个 mechanisms、聚合指标或代理任务阻止单机制归因。 |
| `not established` | Candidate 未到达目标评估，或 outcome 没有检验 proposal 声称的作用路径。 |

逻辑连贯不等于因果效应成立。一个 proposal 可以有清晰的 evidence 和 reasoning，但仍因评估设计不足而只有 `partial` 或 `not established` 支持。

## 3. Proposal chain analysis

### 3.1 全部 candidates

| Candidate | Important mechanisms | Outcome | Response | Causal support |
|---|---|---|---|---|
| `candidate_0001` | Task policy; global fallback | Runtime invalid | Immediate repair | not established |
| `candidate_0002` | Tensor fix; preserved task policy | Dev unchanged; cost higher | Add content signal | direct |
| `candidate_0003` | Lexical profiles; shrinkage | Dev unchanged; cost higher | Constrain retrieval | not established |
| `candidate_0004` | Task-view prior; conservative gate | Cost lower; frontier | Preserve and refine | partial |
| `candidate_0005` | Normalized residual; informative filter | Dev and cost unchanged | Add view filter | not established |
| `candidate_0006` | Hard same-view filter | Dev and cost unchanged | Calibrate residual | not established |
| `candidate_0007` | Leave-one-out calibration | Train lower; Dev unchanged | Return to `0006` | partial |
| `candidate_0008` | Same-task semantic fallback | Cost higher; rejected | Return to `0006` | partial |
| `candidate_0009` | Cross-task agreement fallback | Dev and cost unchanged | Return to `0006` | partial |
| `candidate_0010` | Lower singleton threshold | Dev and cost unchanged | Run terminated | not established |

完整索引见 [`assets/proposal-index.csv`](assets/proposal-index.csv)。

### 3.2 `candidate_0001`: 从随机路由转向经验策略

- **Proposer evidence:** Baseline 是不学习的均匀随机 router；160 个 Train queries 中只有 38 个存在非零 best outcome；同一个 worker 在三个 task families 中都占主导。
- **Proposer reasoning:** 随机策略没有利用 fit outcome。由于正例稀疏，proposer 认为任务条件经验策略比文本相似度模型更保守，并预计 task buckets 可以利用任务差异。
- **Important mechanisms:** 按 task family 拟合 worker；未知格式使用 global fallback；把 worker 选择和计数保存到 `router.model` buffers。
- **Observed outcome and response:** Candidate 在 Train 开始前因 `torch.zeros(size=1, ...)` 失败。下一轮保留整体策略，只修复 tensor construction。
- **Analyst critique:** 逻辑仅部分成立，因果效应未识别。Evidence 支持“应该学习”，却不充分支持“应该按 task 条件化”，因为同一个 fallback 已在三个 task families 中占主导。更严重的是 proposer 明知本地缺少 PyTorch，却把静态检查当作充分验证，最终遗漏了一个基础 constructor error。

证据：`S/1#line=17,60,121`；`R/1:3-15`；`E#line=2`；`S/2#line=19,59`。

### 3.3 `candidate_0002`: 修复生命周期错误

- **Proposer evidence:** `candidate_0001` 的对齐错误明确指向 scalar `torch.zeros` size；其 task-conditioned policy 尚未运行，因此没有性能证据可以否定该策略。
- **Proposer reasoning:** Proposer 将失败定位为局部状态构造缺陷，认为重建其他策略会把 runtime bug 与 policy quality 混为一谈。
- **Important mechanisms:** 把 tensor sizes 改为 tuples；保留 task buckets 和 global fallback；增加确定性 catalog ordering 和边界验证。
- **Observed outcome and response:** Candidate 完成 Train 和 Dev，证明生命周期已恢复；Train 从 0.125 升至 0.1625，但 Dev 仍为 7.32%，Dev cost 从 0.1446 升至 0.2978 mUSD/query。下一轮保留经验 fallback，但新增内容信号。
- **Analyst critique:** 这是唯一具有 `direct` 因果支持的链。诊断指向一个确定错误，主要修复与错误一一对应，且 outcome 直接确认错误消失。生命周期修复成功不证明 task-conditioned policy 有效，Dev 和 cost 结果反而否定了把两者混为整体成功的说法。

证据：`S/2#line=19,59`；`R/2:3-17`；`E#line=3`；`S/3#line=19,82`。

### 3.4 `candidate_0003`: 引入词法近邻 profiles

- **Proposer evidence:** `candidate_0002` 提高 Train 但没有提高 Dev，且 60 个视频组包含重复 prompts；词法 leave-one-out 可以为 151/160 个 Train rows 找到同视频邻居。
- **Proposer reasoning:** Task family 聚合丢失 query-specific 信号，因此相似视频描述可能共享适合的 worker。Proposer 认为 bounded nearest-neighbor 加 task fallback 和 shrinkage 可以控制过拟合。
- **Important mechanisms:** 持久化 hashed unigram 和 bigram profiles；检索最多八个 lexical neighbors；把 neighbor worker scores 向 task 或 global prior 收缩。
- **Observed outcome and response:** Train 达到 0.2375，覆盖全部 38 个可见正例；Dev 仍为 7.32%，cost 仍约为 baseline 的两倍。下一轮把 Train 增益解释为 self-retrieval，并收紧内容路径。
- **Analyst critique:** 因果逻辑薄弱。Evidence 只证明文本可被相似匹配，没有证明相似 query 具有可迁移的 worker preference；评估又允许 fit query 检索自身 profile，使 Train outcome 无法检验泛化主张。该 proposal 同时加入特征表示、检索、邻居聚合和 shrinkage，失败后也无法定位哪个 mechanism 有问题。

证据：`S/3#line=19,82`；`R/3:3-17`；`E#line=4`；`S/4#line=21,114`。

### 3.5 `candidate_0004`: 约束 self-retrieval

- **Proposer evidence:** `candidate_0003` 获得最高 Train 结果，但 Dev 没有提高且 cost 很高；当前 query 自身存在于已保存 profiles 中。
- **Proposer reasoning:** Proposer 将 Train 到 Dev gap 归因于 self-retrieval 和 broad lexical matches，认为 aggregate prior 应是默认路径，内容证据只能保守覆盖。
- **Important mechanisms:** 新增 task-view hierarchical prior；相似度阈值从 0.35 提高到 0.65；要求至少两个强邻居且 local winners 一致。
- **Observed outcome and response:** Train 降至 0.2000，Dev 仍为 7.32%，Dev cost 降至 0.1294 mUSD/query，candidate 成为 frontier 和最终主候选。下一轮保留 task-view prior，继续改造内容残差。
- **Analyst critique:** Diagnosis 与结果方向一致，但只有 `partial` 因果支持。Proposer 同时修改 prior、阈值和 agreement gate，聚合 outcome 无法说明哪个 mechanism 造成成本下降。Self-retrieval 是合理解释，却没有通过排除当前 profile 的直接实验验证。

证据：`S/4#line=21,114`；`R/4:3-20`；`E#line=5`；`S/5#line=33,102`。

### 3.6 `candidate_0005`: 使用归一化残差传递内容证据

- **Proposer evidence:** `candidate_0003` 的宽松内容路径命中 38 个 Train 正例但没有 Dev 增益；`candidate_0004` 的保守门控命中 32 个正例并降低成本；跨 task 的 raw worker scores 不可直接比较。
- **Proposer reasoning:** 内容检索本身可能有用，问题在于不同 task priors 造成的 worker bias。因此 neighbor 应只传递相对自身 prior 的 residual，并过滤全零 profiles。
- **Important mechanisms:** 把 raw scores 改为 task-normalized residuals；只保留 informative profiles；保留 task-view prior 和相似度门控。
- **Observed outcome and response:** Train 回到 0.2375；Dev 和 cost 与 `candidate_0004` 完全相同，并进入 frontier。下一轮以 `candidate_0005` 为 base，增加 hard same-view filter。
- **Analyst critique:** 机制解释合理，但因果效应未建立。Train 恢复仍可能由 self-retrieval 造成，Dev 和 cost 没有提供 residual transfer 的独立收益。下一轮 proposer 甚至错误声称该 candidate 没有 aggregate evaluation，说明 response 没有正确使用当时已经读取的完整 evidence。

证据：`S/5#line=33,102,110`；`R/5:3-21`；`E#line=6`；`S/6#line=11,13,102`。

### 3.7 `candidate_0006`: 加入同视角硬过滤

- **Proposer evidence:** Proposer 计算出 11 个高词法相似度的不同视频 pairs，全部是 cross-view；重复视频的高相似度 pairs 则保持 same-view。
- **Proposer reasoning:** View 已由结构化 query 直接提供，因此 cross-view neighbor 是可以无损移除的可见 collision class。
- **Important mechanisms:** 完整继承 `candidate_0005`；在 residual aggregation 前加入 hard same-view eligibility filter。
- **Observed outcome and response:** Train、Dev、cost 与 `candidate_0005` 完全相同，并进入 frontier。下一轮认为内容路径仍可能依赖 self-retrieval，改为 leave-one-profile-out calibration。
- **Analyst critique:** Proposal 的代码改动很干净，但 reasoning 使用 evidence 时存在明显错误。Proposer 在读取包含 `candidate_0005` 完整结果的 `evaluations.jsonl` 后，仍在 agent message 和最终 report 中声称它“没有 aggregate evaluation”。此外，11 个文本 collision 只是代理结构，outcome 没有报告该 filter 是否实际改变任何 Dev decision，因此因果效应未建立。

证据：`S/6#line=11,13,102,109`；`R/6:3-17`；`E#line=7`；`S/7#line=15,78`。

### 3.8 `candidate_0007`: Leave-one-profile-out 校准

- **Proposer evidence:** `candidate_0005` 和 `candidate_0006` 都命中全部 38 个 Train 正例，但 Dev 不变；当前 query 可以检索自身 profile；固定 residual weight 是 2.0。
- **Proposer reasoning:** 内容机制必须先在排除自身 profile 的 fit query 上证明价值，才能获得 influence。较小权重应在效果相同时优先。
- **Important mechanisms:** 对每个 fit query 排除自身 profile；评估 0.0 至 2.0 的五个 residual weights；按 task-equal fit performance 选择并持久化权重。
- **Observed outcome and response:** Train 降至 0.19375，Dev 和 cost 不变，candidate 仍因相同 Dev objectives 进入 frontier。下一轮认为校准少命中七个 Train 正例且无 Dev 收益，返回 `candidate_0006`。
- **Analyst critique:** 这是一个逻辑清晰的诊断实验，具有 `partial` 支持。Leave-one-out 直接削弱了 self-retrieval，但 calibration 仍使用同一 Train distribution，不能替代 Dev generalization。Response 主要依据 Train 损失拒绝该机制，虽然 controller 的正式选择目标只包含 Dev performance 和 cost。

证据：`S/7#line=15,78,101`；`R/7:3-20`；`E#line=8`；`S/8#line=35,100`。

### 3.9 `candidate_0008`: 增加同任务低相似度 fallback

- **Proposer evidence:** `candidate_0006` 命中全部 38 个 Train 正例，`candidate_0007` 少命中七个；高置信 same-view 路径看起来可靠，但存在 12 个可见正例拥有低相似度、同 task、同 view candidates。
- **Proposer reasoning:** 高置信路径应保持不变，只有在它未触发时才尝试受限的 semantic transfer。共享 task、view 和至少三个 features 被视为足够保守的代理。
- **Important mechanisms:** 返回 `candidate_0006`；新增 0.15 低相似度阈值、三个共享特征门、same-task 和 same-view 约束，以及 0.35 residual attenuation。
- **Observed outcome and response:** Train 保持 0.2375，Dev 仍为 7.32%，cost 升至 0.1360 mUSD/query，candidate 未进 frontier。下一轮发现新增路径改变的四个 Train decisions 全部错误，再次返回 `candidate_0006`。
- **Analyst critique:** 该链获得 `partial` 的负面因果证据，因为下一轮把新增路径的四次触发与错误 decisions 对齐。初始 reasoning 仍然跳过了关键环节：存在低相似度 neighbor 不代表其 worker residual 可迁移，而且五个同时加入的 gates 使失败机制难以进一步分解。

证据：`S/8#line=35,100,154`；`R/8:3-17`；`E#line=9`；`S/9#line=17,140`。

### 3.10 `candidate_0009`: 改为跨任务一致性 fallback

- **Proposer evidence:** `candidate_0008` 的四次新增 Train decisions 全部错误；重复视频 groups 实际由 cross-task variants 构成；same-task 低相似度匹配多为不同视频。
- **Proposer reasoning:** Semantic transfer 的方向不应是 same-task，而应是 same-view、cross-task 的重复视频 variants；多个 neighbors 的 local winner 一致可以降低偶然匹配。
- **Important mechanisms:** 再次返回 `candidate_0006`；改为 cross-task 和 same-view eligibility；要求两个 profiles 的 local winners 一致；保留 0.35 attenuation。
- **Observed outcome and response:** Train、Dev 和 cost 与 `candidate_0006` 相同，并进入 frontier。下一轮发现该分支改变的三个 Train decisions 没有带来成功或 Dev 增益，再次返回 `candidate_0006`。
- **Analyst critique:** Proposal 对 `candidate_0008` 的具体失败做出了有逻辑的反应，但仍只有 `partial` 支持。Proposer 自己承认完整 per-worker fit scores 不可见，九个 proxy neighborhoods 不能证明 worker preference 可迁移；agreement 和 cross-task eligibility 同时变化，也无法分别归因。

证据：`S/9#line=17,140,148,172`；`R/9:3-19`；`E#line=10`；`R/10:19-23`。

### 3.11 `candidate_0010`: 缩小为单阈值实验

- **Proposer evidence:** `candidate_0006` 保持稳定 frontier；Train 中 same-view similarity 0.35 以上没有不同视频 collision；当前 singleton gate 可能阻止少量正例 transfer。
- **Proposer reasoning:** Proposer 最初计划把阈值从 0.80 降到 0.60，随后发现 similarity 会先乘 1.15，因此 0.77 cases 已经通过旧 gate，真正被阻止的只有 reciprocal 0.62 pair。它据此把 proposal 收紧为 0.70。
- **Important mechanisms:** 完整复制 `candidate_0006`；只修改 `STRONG_NEIGHBOR_SIMILARITY` 一个常量，从 0.80 降至 0.70。
- **Observed outcome and response:** Train、Dev 和 cost 与 `candidate_0006` 完全相同，并进入最终 frontier。运行因达到 10 次上限结束，controller 仍选择较早的 `candidate_0004` 为主候选。
- **Analyst critique:** 这是本运行中最好的 proposer 自我纠错案例。Mechanism 被压缩为单一常量，因果设计比此前 proposals 更干净；但 aggregate outcome 完全不变，且没有新增 gate 的 Dev 触发记录，因此仍不能证明该阈值产生实际效应。

证据：`S/10#line=53,117,145,168`；`R/10:1-15`；`E#line=11`；`SUM#/optimizer`。

## 4. Overall analysis

**该运行只有一次直接闭合的因果改进。** `candidate_0002` 针对明确 constructor error 做单点修复，随后相同错误消失并恢复生命周期。其余 proposals 的 outcome 都是完整 candidate 的聚合指标，无法把效果归因到单一 mechanism。

**Proposer 持续把 Train 结构代理成 Dev 泛化规律，但缺少目标路径的在线测量。** 从 `candidate_0003` 的 lexical profiles 到 `candidate_0010` 的 singleton gate，proposal reasoning 反复依赖文本相似度、重复视频和 leave-one-out proxy；然而 Dev 只报告 aggregate performance 和 cost，没有记录新增路径的触发率、命中率、覆盖样本或反事实选择。所有已评估 candidates 的 Dev performance 均为 7.32%。

**后期 response 能利用失败进行回退，但 proposal generation 仍局限于同一范式。** `candidate_0008`、`candidate_0009` 和 `candidate_0010` 都返回 `candidate_0006`，说明 archive 被有效利用；但后续变化始终围绕 lexical residual routing 的 gate 和 threshold，没有重新评估更根本的 task policy、worker outcome sparsity 或完全不同的 routing paradigm。

**Proposer 的 reasoning quality 并不稳定。** `candidate_0010` 展示了优秀的内部审计：发现 1.15 weighting 后主动放弃过宽的 0.60 threshold。相反，`candidate_0006` 在读取完整 evaluation history 后仍错误声称 `candidate_0005` 未评估，说明 prompt 中提供 evidence 并不保证 proposer 正确使用它。

**Mechanism 数量越多，post-hoc attribution 越弱。** `candidate_0003`、`candidate_0004`、`candidate_0008` 和 `candidate_0009` 同时修改多个 gate、prior 或 aggregation rule，失败后只能对整套 candidate 作出判断。`candidate_0002` 和 `candidate_0010` 的单点改动更适合作为可解释实验，即使后者最终没有产生可观察指标变化。

## 5. Interpretation boundary

本报告中的 proposer evidence 和 reasoning 来自生成当时的 event stream 与 report；analyst critique 使用生成后的 candidate、evaluation 和下一轮 response。后验 outcome 不会被写回 proposer 当时的 evidence。`optimizer_claimed` 的机制解释只有在 outcome 直接检验该路径时才获得因果支持，叙事完整本身不视为证明。
