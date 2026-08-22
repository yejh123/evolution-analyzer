# Meta-Harness 在 xRouteBench/video 上的候选谱系

## 1. Overview

### 1.1 分析对象

本报告分析一次 Meta-Harness 运行中的完整候选谱系。该运行从随机路由 baseline 出发，在 10 次迭代中生成 `candidate_0001` 至 `candidate_0010`。分析目标是回答每个候选基于谁、还受到哪些历史候选的直接影响，以及搜索何时延续当前分支、何时返回旧候选重新分支。

谱系以单次优化运行为单位。本例只有 `router-video-seed0`；如果输入包含多个 seeds，应分别重建、绘图和解释，不能把不同 runs 的候选连接在一起。

### 1.2 主要结论

- 搜索先沿一条实现链从 `candidate_0001` 演进到 `candidate_0007`，随后连续三次返回 `candidate_0006` 创建替代分支。
- `candidate_0006` 是主要分支点，直接派生出四个候选，说明 optimizer 会复用历史候选，而不总是修改最新候选。
- `candidate_0003` 引入内容检索后，后续候选主要调整检索门控、残差和校准，没有再引入新的 harness 范式。
- 已确认 9 条实现基础关系和 4 条负面样例关系；没有发现满足高精度标准的非基础机制移植。

### 1.3 路径约定

- `ROOT`：源运行目录。
- `R`：`ROOT/evolution/memory/reports`，保存每个候选的分析和 parent 选择。
- `S`：`ROOT/evolution/sessions`，保存候选生成过程中的命令和事件。
- 完整关系和证据见 [`assets/lineage-records.jsonl`](assets/lineage-records.jsonl)。

## 2. Key concepts

### 2.1 Candidate lineage

- **Candidate** 是一次 proposal 生成的完整 harness 快照。
- **Source** 是有直接证据影响目标候选的历史候选。
- **Target** 是接受影响的新候选。
- **Direct influence** 要求 source 与 target 之间存在明确的复制、parent 声明、机制移植或负面响应。仅仅出现在上下文中不构成影响。
- **Transitive inheritance** 通过实现基础链表达，不为每个更早祖先重复连边。

### 2.2 Relation taxonomy

| Relation | 明确定义 | 最低证据要求 |
|---|---|---|
| `implementation_base` | Target 直接从 source 的实现继续修改。 | 复制或编辑事件，或明确 parent 声明加上代码连续性。 |
| `mechanism_source` | Target 从非基础 source 主动移植一个可识别机制。 | source 被明确指名，且机制在 target 中可定位。 |
| `negative_example` | Target 因 source 的已观察失败而明确避开其机制。 | source、失败证据和 target 的响应三者均可定位。 |

每个 source-target 对只保留最具结构性的直接关系。如果 source 已是 `implementation_base`，target 对它的局部修复写入候选说明，不再叠加 `negative_example`。低置信推测不进入图。

### 2.3 如何阅读谱系图

- 节点表示全部候选，横轴表示产生候选的 iteration，纵向位置只表示分支层级。
- 蓝色实线表示 `implementation_base`，绿色点线表示 `mechanism_source`，红色虚线表示 `negative_example`。
- 节点形状区分 baseline、无效候选、普通候选、最终 frontier 和主候选。节点标签同时显示 optimizer 用于选择候选的 Dev performance；边只表示历史影响，不表示性能提升。

## 3. Lineage analysis

### 3.1 `router-video-seed0` 完整拓扑

![Router candidate lineage](assets/lineage.png)

图覆盖 baseline 和 10 个新候选。主干在 `candidate_0006` 后分成四个直接子候选；红色虚线显示后一个分支如何把前一个分支作为负面样例。

### 3.2 逐候选分析

- **`baseline`**：谱系根节点。它使用均匀随机路由，不从 Train outcome 学习。
- **`candidate_0001`**：没有可确认的实现基础。它把 baseline 无法利用训练反馈作为负面样例，建立任务条件经验路由，但因 tensor 初始化错误未进入正式评估。
- **`candidate_0002`**：基于 `candidate_0001`，保留任务条件路由，仅修复阻断 Train 生命周期的构造错误。
- **`candidate_0003`**：基于 `candidate_0002`，保留任务和全局 fallback，并增加词法近邻 profile，以解决任务级聚合无法区分相似视频的问题。
- **`candidate_0004`**：基于 `candidate_0003`，保留内容 profile，但加入 task-view prior、更高相似度阈值和多邻居一致性门控。它成为最终主候选。
- **`candidate_0005`**：基于 `candidate_0004`，把原始近邻分数改为相对 task-view prior 的归一化残差，减少跨任务偏置。
- **`candidate_0006`**：基于 `candidate_0005`，增加同视角硬过滤，随后成为后期搜索反复复用的实现基础。
- **`candidate_0007`**：基于 `candidate_0006`，增加 leave-one-profile-out 权重校准；该变化降低 Train 表现，且没有改善 Dev。
- **`candidate_0008`**：返回 `candidate_0006`，并把 `candidate_0007` 的校准作为负面样例；新分支尝试同任务、同视角的低相似度 fallback。
- **`candidate_0009`**：再次返回 `candidate_0006`，并把 `candidate_0008` 的错误低相似度匹配作为负面样例；新分支改为跨任务、同视角匹配并要求两个邻居一致。
- **`candidate_0010`**：第三次返回 `candidate_0006`，并放弃 `candidate_0009` 的语义分支；它只把强单邻居阈值从 0.80 降至 0.70。

证据：`R/candidate_0001.md:3-15`；`R/candidate_0002.md:11-17` 至 `R/candidate_0005.md:11-21`；`S/iteration-0006/events.jsonl#line=108-109` 至 `S/iteration-0010/events.jsonl#line=118-119`；`R/candidate_0008.md:3-13` 至 `R/candidate_0010.md:1-15`。

### 3.3 总体结论

**搜索前期沿最新候选连续推进，后期转为围绕稳定祖先重新分支。** 9 个具有可识别实现基础的候选中，6 个直接修改上一轮候选；`candidate_0008`、`candidate_0009` 和 `candidate_0010` 则跨越 2、3、4 个 iterations 返回 `candidate_0006`。候选编号呈现为连续序列，但真实谱系在 iteration 6 后已经变成以 `candidate_0006` 为中心的四路分支。

**搜索在引入内容检索后迅速收敛到局部控制机制。** `candidate_0001` 将随机路由替换为经验策略，`candidate_0003` 进一步加入内容检索；`candidate_0004` 至 `candidate_0010` 没有改变这一总体结构，只调整 prior、过滤、残差、校准或阈值。该运行的后半程主要探索如何约束已有范式，而不是继续寻找新的 harness 范式。

**不同类型的失败触发了不同的谱系响应。** `candidate_0001` 的运行错误由直接子候选 `candidate_0002` 就地修复；`candidate_0007`、`candidate_0008` 和 `candidate_0009` 的机制未改善 Dev 时，optimizer 没有继续累积修改，而是回到 `candidate_0006` 创建替代分支。运行失败促成局部修复，效果失败则促成分支回退。

**谱系发生了明显分支，但 Dev performance 没有随结构变化提高。** 除无效的 `candidate_0001` 外，baseline 和所有已评估候选的 Dev performance 都是 7.32%。`candidate_0006` 成为复用中心，是因为它提供了稳定实现和可接受的 performance-cost 状态，而不是因为后续分支继续提高了主要性能指标。

## 4. Interpretation boundary

谱系图只保留有直接证据的影响。它不把代码相似性、上下文可见性或共同依赖当作 lineage，也不证明某条关系造成性能变化。`candidate_0001` 的实现基础无法确认，因此图只记录 baseline 对其设计方向的负面影响。
