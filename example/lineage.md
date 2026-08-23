# Meta-Harness 在 xRouteBench/video 上的候选谱系

## 1. Overview

### 1.1 分析对象

本报告分析一次 Meta-Harness 运行中的完整候选谱系。该运行从随机路由 baseline 出发，在 10 次迭代中生成 `candidate_0001` 至 `candidate_0010`。分析目标是回答每个候选基于谁、还受到哪些历史候选的直接影响，以及搜索何时延续当前分支、何时返回旧候选重新分支。

谱系以单次优化运行为单位。本例只有 `router-video-seed0`；如果输入包含多个 seeds，应分别重建、绘图和解释，不能把不同 runs 的候选连接在一起。

`inspection.md` 将完整 harness 快照和最终返回的 harness 确立为 candidate 和 selected-output domains，因此节点 inventory 只包含这些版本。优化器内部的选择记录属于 control-only state，不单独成为节点，但其变化可以作为候选间直接影响的证据。

### 1.2 路径约定

- `ROOT`：源运行目录。
- `R`：`ROOT/evolution/memory/reports`，保存每个候选的分析和 parent 选择。
- `S`：`ROOT/evolution/sessions`，保存候选生成过程中的命令和事件。
- 完整关系和证据见 [`assets/lineage-records.jsonl`](assets/lineage-records.jsonl)。

## 2. Key concepts

### 2.1 Candidate lineage

- **Candidate** 是一次 proposal 生成的完整 harness 快照。
- **Exact ID** 是运行内的正式候选标识，CSV 和边始终使用完整值；**display alias** 只用于图中显示，并在该运行内唯一。
- **Source** 是有直接证据影响目标候选的历史候选。
- **Target** 是接受影响的新候选。
- **Direct influence** 要求 source 与 target 之间存在明确的复制、parent 声明、机制移植或负面响应。仅仅出现在上下文中不构成影响。
- **Transitive inheritance** 通过实现基础链表达，不为每个更早祖先重复连边。
- **Assessment status** 独立记录评估是 `valid`、`partial`、`invalid` 还是 `unevaluated`。
- **Selection role** 独立记录候选是普通 `candidate`、`initial`、最终选择 `final`，还是同时为初始和最终选择的 `initial_final`。一次运行可以有零个、一个或多个最终选择。
- **Dev performance** 是优化器用于选择候选的开发集指标，采用 0% 至 100% 原生尺度，越高越好。本图的 `primary_metric` 是每个候选唯一一次评估的 Dev performance；若输入含重复评估，报告必须另行定义显示摘要规则，performance CSV 仍保留每次观测。
- **Cost** 是开发集每个问题的平均调用成本，越低越好。
- **Frontier** 是独立的布尔状态，表示候选没有被另一候选同时以更高 performance 和更低 cost 超过。
- **主候选** 是搜索结束后实际返回的 `final` 候选；它可以同时属于 frontier，也可以具有 `partial` assessment status。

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
- 节点填充色区分 assessment status，形状区分 selection role，绿色外圈表示 frontier。图中使用 `baseline`、`c1` 至 `c10` 这些唯一 display aliases；正式 exact IDs 仍完整保留在 CSV 和候选索引中。节点标签同时显示 Dev performance，边只表示历史影响，不表示性能提升。

## 3. Overall analysis

- 搜索前半段沿单一路径累积机制，后半段反复返回同一个稳定实现建立替代分支。
- 搜索很快固定在基于历史相似问题的总体路由方法，之后主要收紧其适用条件，没有形成新的总体方法。
- 失败类型决定了不同的后续动作：运行错误被就地修复，效果不佳的扩展则被放弃并从旧版本重新开始。
- 谱系虽然明显分叉，但所有有效候选的开发性能相同，最终选择来自更早出现的低成本实现。

## 4. Lineage analysis

### 4.1 `router-video-seed0` 完整拓扑

![Router candidate lineage](assets/lineage.png)

图覆盖 baseline 和 10 个新候选。主干在 `candidate_0006` 后分成四个直接子候选；红色虚线显示后一个分支如何把前一个分支作为负面样例。

### 4.2 候选索引

- **启动与修复：** `baseline ← unresolved root`（`valid`；role `initial`；frontier `false`；Dev 7.32%；第 1 页）；`candidate_0001 ← unresolved root`（`invalid`；role `candidate`；frontier `false`；Dev N/A；第 1 页）；`candidate_0002 ← candidate_0001`（`valid`；role `candidate`；frontier `false`；Dev 7.32%；第 1 页）。前两次变化建立任务条件路由并修复阻断训练的构造错误。
- **相似问题路由主干：** `candidate_0003 ← candidate_0002`（`valid`；role `candidate`；frontier `false`；Dev 7.32%；第 1 页）；`candidate_0004 ← candidate_0003`（`valid`；role `final`；frontier `true`；Dev 7.32%；第 1 页）；`candidate_0005 ← candidate_0004`（`valid`；role `candidate`；frontier `true`；Dev 7.32%；第 1 页）；`candidate_0006 ← candidate_0005`（`valid`；role `candidate`；frontier `true`；Dev 7.32%；第 1 页）；`candidate_0007 ← candidate_0006`（`valid`；role `candidate`；frontier `true`；Dev 7.32%；第 1 页）。这一主干依次加入历史相似问题、保守覆盖、相对分数转移、同视角过滤和留一调节。
- **返回旧版本后的替代分支：** `candidate_0008 ← candidate_0006`（`valid`；role `candidate`；frontier `false`；Dev 7.32%；第 1 页）；`candidate_0009 ← candidate_0006`（`valid`；role `candidate`；frontier `true`；Dev 7.32%；第 1 页）；`candidate_0010 ← candidate_0006`（`valid`；role `candidate`；frontier `true`；Dev 7.32%；第 1 页）。三个候选分别尝试同任务弱匹配、跨任务弱匹配和较低的强单邻居阈值，并把前一失败分支作为负面样例。

证据：`R/candidate_0001.md:3-15`；`R/candidate_0002.md:11-17` 至 `R/candidate_0005.md:11-21`；`S/iteration-0006/events.jsonl#line=108-109` 至 `S/iteration-0010/events.jsonl#line=118-119`；`R/candidate_0008.md:3-13` 至 `R/candidate_0010.md:1-15`。

### 4.3 运行结论

**搜索前期沿最新候选连续推进，后期转为围绕稳定祖先重新分支。** 9 个具有可识别实现基础的候选中，6 个直接修改上一轮候选；`candidate_0008`、`candidate_0009` 和 `candidate_0010` 则跨越 2、3、4 个 iterations 返回 `candidate_0006`。候选编号呈现为连续序列，但真实谱系在 iteration 6 后已经变成以 `candidate_0006` 为中心的四路分支。

**搜索在引入相似问题检索后迅速收敛到局部控制机制。** `candidate_0001` 将随机路由替换为经验策略，`candidate_0003` 进一步加入相似问题检索；`candidate_0004` 至 `candidate_0010` 没有改变这一总体结构，只调整默认选择、历史记录过滤、分数转移、影响强度或阈值。该运行的后半程主要探索如何约束已有方法，而不是继续寻找新的总体路由方法。

**不同类型的失败触发了不同的谱系响应。** `candidate_0001` 的运行错误由直接子候选 `candidate_0002` 就地修复；`candidate_0007`、`candidate_0008` 和 `candidate_0009` 的机制未改善 Dev 时，optimizer 没有继续累积修改，而是回到 `candidate_0006` 创建替代分支。运行失败促成局部修复，效果失败则促成分支回退。

**谱系发生了明显分支，但 Dev performance 没有随结构变化提高。** 除无效的 `candidate_0001` 外，baseline 和所有已评估候选的 Dev performance 都是 7.32%。`candidate_0006` 成为复用中心，是因为它提供了稳定实现和可接受的 performance-cost 状态，而不是因为后续分支继续提高了主要性能指标。

## 5. Interpretation boundary

谱系图只保留有直接证据的影响。它不把代码相似性、上下文可见性或共同依赖当作 lineage，也不证明某条关系造成性能变化。Control-only state 不属于本报告中经 inspection 确立的 candidate 或 selected-output domain，因此未建节点。`candidate_0001` 的实现基础无法确认，所以图只记录 baseline 对其设计方向的负面影响。完整 machine records、节点和边分别见 [`assets/lineage-records.jsonl`](assets/lineage-records.jsonl)、[`assets/lineage-nodes.csv`](assets/lineage-nodes.csv) 和 [`assets/lineage-edges.csv`](assets/lineage-edges.csv)。
