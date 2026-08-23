# Meta-Harness 在 xRouteBench/video 上的 Proposal Chains

## 1. Overview

### 1.1 任务与分析对象

xRouteBench/video 要求系统根据结构化视频描述回答 activity、object 或 verb 问题。待优化的 harness 包含一个 router 和一个 trainer：router 为每个问题选择一个 worker model 作答，trainer 根据训练集上各 worker 的历史结果学习选择规则。Performance 是答对问题的比例，cost 是每个问题的平均模型调用费用。

本次 Meta-Harness 运行使用 160 个 Train 问题学习和诊断规则，再用 41 个 Dev 问题评价候选。搜索从均匀随机选择 worker 的 baseline 开始，共进行 10 轮。每轮 proposer 查看已有评估、历史代码和 traces，生成一版新的 router 与 trainer；运行框架随后执行该 candidate，并把结果提供给后续轮次。

本报告重建 `candidate_0001` 至 `candidate_0010` 的全部 proposal chains。分析重点不是复述候选报告，而是检查 proposer 的因果逻辑是否闭合：当时掌握的信息是否支持问题诊断，代码改动是否针对该问题，评估是否实际检验改动，以及下一轮 proposer 是否正确使用结果。

### 1.2 Reason 的可见范围

事件记录包含 proposer 主动写出的 `agent_message`、执行命令和 candidate report，但不包含模型私有的 token-level chain of thought。本报告中的 **Recorded reason** 只重建这些当时可见的 reasoning summaries，不声称还原 proposer 的隐藏思维过程。如果 contemporaneous artifacts 没有明确连接 evidence、diagnosis 与 mechanism，则记为 `Not identifiable`，不会由 analyst 用后验结果补写。

### 1.3 路径约定

- `ROOT`：源运行目录。
- `S/N`：`ROOT/evolution/sessions/iteration-000N/events.jsonl`。
- `R/N`：`ROOT/evolution/memory/reports/candidate_000N.md`。
- `E#line=N`：`ROOT/evolution/evaluations.jsonl` 的第 N 行。
- `SUM`：`ROOT/summary.json`。

## 2. Key concepts

### 2.1 运行术语

- **Worker model:** 实际回答视频问题的模型。Router 不直接回答问题，只负责从候选 workers 中选择一个。
- **Proposer:** 每轮读取已有 artifacts、分析问题并编写新 candidate 的 coding agent。运行框架负责执行 candidate、记录结果和决定何时结束搜索。
- **Train:** 160 个可供 trainer 使用的问题。Proposer 也会分析这些问题和各 worker 的历史结果，但 Train 上的规律不一定能推广到新问题。
- **Dev:** 41 个用于比较 candidates 的新问题。Proposer 可以看到 Dev 的整体 performance 和 cost，但当前 artifacts 没有逐问题 Dev decisions。
- **Performance:** 答对问题的比例。例如 7.32% 表示 41 个 Dev 问题中答对 3 个。
- **Cost:** 每个问题的平均模型调用费用。正文使用 mUSD，即千分之一美元。
- **Candidate:** 一版完整的 router、trainer 和配置。一次 proposal 可以同时改变多个选择规则。
- **Trace:** 按问题保存的运行记录，可以包含输入标识、选择的 worker 和 Train 上可见的结果。
- **保留集合:** 在 Dev performance 与 cost 的组合上没有被另一 candidate 全面超过的 candidates。原始运行称其为 `frontier`。
- **Task 和 view:** Task 指 activity、object 或 verb 问题；view 指问题是否包含第一人称、第三人称或两种视频描述。

### 2.2 Proposal chain

一条 proposal chain 按时间顺序连接五个阶段：`Evidence -> Recorded reason -> Mechanisms -> Outcome -> Next optimizer response`。Analyst critique 不属于 optimizer 的原始链条，始终单独呈现。

- **Evidence** 只包括 candidate 物化前，proposer 可见且明确用于该 proposal 的 observation、evaluation、error、历史 candidate 或代码事实。一条 chain 可以包含多项 evidence；仅仅出现在 context 中但未被引用的信息不算 evidence，生成后的 outcome 更不能回填为 evidence。
- **Recorded reason** 是 contemporaneous artifacts 中可观察的 evidence、diagnosis 和 proposal 方向之间的推导。它是 proposer 的主张，不自动视为事实，也不是隐藏 chain of thought。
- **Mechanisms** 是 candidate 新增或改变的主要作用路径。一个 proposal 可以包含多个 mechanisms；重命名、格式调整和普通防御性校验不单列，除非它们直接修复目标 failure。
- **Outcome** 是 candidate 物化后与其身份对齐的 runtime、Train、Dev、cost 和 selection 结果。Outcome 可以检验完整 candidate，但不一定能识别单个 mechanism 的效应。
- **Next optimizer response** 是 optimizer 后续对当前 mechanism 或 outcome 的明确反应。在本运行中，optimizer response 由下一轮 proposer 的保留、修复、撤回或进一步检验体现；单纯未选择该 candidate 不等于 rejection，没有明确回应时记为 `Not identifiable`。
- **Analyst critique** 是 analyst 使用完整后验 artifacts 对证据使用、逻辑闭合度和因果识别的评价。它不能冒充 proposer reason，也不能补造缺失的 response。

### 2.3 时间与角色边界

- **生成前:** Evidence 和 Recorded reason 必须来自当前 candidate 物化之前。
- **生成后:** Outcome 必须与当前 candidate 对齐，Next optimizer response 必须来自后续 optimizer 动作。
- **事后分析:** Analyst critique 可以使用完整运行记录，但必须明确标注为 analyst judgment。
- **运行框架动作:** 进入保留集合、结束搜索和选择最终 candidate，只有在下一 proposer 明确使用时才构成 response，否则不算 proposer response。

### 2.4 Causal support

| Level | Definition |
|---|---|
| `direct` | Outcome 直接检验目标 failure，且改动足够单一，可以合理归因。 |
| `partial` | Outcome 与 candidate 对齐，但多个 mechanisms、聚合指标或代理任务阻止单机制归因。 |
| `not established` | Candidate 未到达目标评估，或 outcome 没有检验 proposal 声称的作用路径。 |

逻辑连贯不等于因果效应成立。一个 proposal 可以有清晰的 evidence 和 reasoning，但仍因评估设计不足而只有 `partial` 或 `not established` 支持。

## 3. Overall analysis

**十轮 proposal 基本遵循同一工作流：先盘点运行状态，再围绕一个可见失败形成假设，随后修改代码并检查。** 每轮 proposer 通常先读取数据说明、已有 Train/Dev 汇总结果、保留集合、历史 candidate reports 与代码、Train traces，以及 router 的接口和模型保存方式；接着用临时统计脚本检查可解问题、文本相似度、重复视频或不同 candidates 的 worker choices，选择一个历史 candidate 作为基础，提出一项主要改进方向并写出新的 router 与 trainer。早期 proposals 多沿用紧邻上一轮的 candidate，`candidate_0008` 至 `candidate_0010` 则多次返回较早且表现稳定的 `candidate_0006` 重新分支。

**验证流程能较好发现代码结构问题，却不能充分验证 worker selection 假设。** Proposer 生成 candidate 后通常检查代码风格、Python compilation、接口数量、返回字段、模型状态保存和数据访问边界；本地缺少 PyTorch 等运行依赖时，训练和保存后重载检查无法执行。运行框架随后提供 Train/Dev performance、cost 和保留状态，但没有提供逐问题 Dev worker choices，因此 proposer 可以确认 candidate 是否能运行以及整体指标是否变化，却难以确认新增规则在 Dev 上是否触发、改变了哪些选择、这些变化是否正确。

**该运行只有一次直接闭合的因果改进。** `candidate_0002` 针对一个明确的 tensor construction error 做单点修复，随后相同错误消失，candidate 可以完成训练和评估。其余 proposals 只得到整版 candidate 的汇总结果，无法判断某一项具体改动是否产生效果。

**Proposer 持续用 Train 中的文本结构猜测 Dev 上的泛化规律，却没有测量新规则实际影响了哪些 Dev decisions。** 从 `candidate_0003` 的词语相似度匹配，到 `candidate_0010` 调整单个相似样本触发改选的最低阈值，proposer 反复依赖重复视频、词语重叠和排除自身后的 Train 检查。Dev 只报告整体 performance 和 cost，没有记录新规则触发了多少次、改变了哪些 worker choices、这些改变是否正确。所有已评估 candidates 的 Dev performance 都是 7.32%。

**后期 proposer 能根据失败结果回到较早的 `candidate_0006` 重新尝试，但没有跳出“按文本相似度参考历史问题”的思路。** `candidate_0008`、`candidate_0009` 和 `candidate_0010` 都从 `candidate_0006` 重新分支，却只改变相似问题必须满足的条件和最低相似度，没有重新考虑更简单的按问题类型选择、训练结果过于稀疏，或完全不同的 worker selection 方法。

**Proposer 的 reasoning quality 并不稳定。** `candidate_0010` 展示了有效的内部审计：发现 1.15 weighting 后主动放弃过宽的 0.60 threshold。相反，`candidate_0006` 在读取完整 evaluation history 后仍错误声称 `candidate_0005` 未评估，说明 prompt 中提供 evidence 并不保证 proposer 正确使用它。

**一次 proposal 同时修改的主要规则越多，事后越难判断哪个规则有效。** `candidate_0003`、`candidate_0004`、`candidate_0008` 和 `candidate_0009` 都同时改变了多项默认选择、匹配条件或分数合并方法，失败后只能评价完整 candidate。`candidate_0002` 和 `candidate_0010` 的单点改动更容易解释，即使后者最终没有产生可观察变化。

## 4. Proposal chain analysis

### 4.1 Run-level chain map

![Proposal Chain Map](assets/proposal-chain-map.png)

该图是一张 run 级索引，每行对应一个 candidate，横向保持 proposal chain 的时间顺序，右侧用独立背景展示 analyst critique。图中只保留短标签，完整 evidence、reason 和 mechanisms 仍由后续逐 candidate 分析承担。较长运行应按连续 iteration 分页并保持相同列定义，不应默认给每个 candidate 生成一张重复图片；只有特别复杂或逻辑断裂的 chain 才需要单独放大。

可复查的绘图输入见 [`assets/proposal-chains.csv`](assets/proposal-chains.csv)。

### 4.2 全部 candidates

| Candidate | 主要改动 | 结果 | 下一轮反应 | 因果证据 |
|---|---|---|---|---|
| `candidate_0001` | 按问题类型选择历史表现最佳的 worker | 运行失败 | 立即修复 | not established |
| `candidate_0002` | 修复 tensor 创建错误，保留原选择规则 | Dev 不变，cost 升高 | 加入文本信息 | direct |
| `candidate_0003` | 按词语重叠参考历史问题 | Dev 不变，cost 升高 | 限制历史问题的影响 | not established |
| `candidate_0004` | 默认按 task 和 view 选择，仅在多个相似样本一致时改选 | cost 降低，进入保留集合 | 保留默认规则并继续调整 | partial |
| `candidate_0005` | 只传递历史问题相对其组别平均值的分数差 | Dev 与 cost 不变 | 禁止跨 view 参考 | not established |
| `candidate_0006` | 只允许相同 view 的历史问题相互参考 | Dev 与 cost 不变 | 排除 query 自身后校准 | not established |
| `candidate_0007` | 排除 query 自身记录后选择文本影响强度 | Train 降低，Dev 不变 | 返回 `candidate_0006` | partial |
| `candidate_0008` | 高相似度规则未触发时，参考同 task、同 view 的较弱匹配 | cost 升高，未保留 | 返回 `candidate_0006` | partial |
| `candidate_0009` | 参考跨 task、同 view 且推荐同一 worker 的历史问题 | Dev 与 cost 不变 | 返回 `candidate_0006` | partial |
| `candidate_0010` | 降低单个相似样本触发改选的最低相似度 | Dev 与 cost 不变 | 未观察到 | not established |

该表是结果索引，不代替下文的完整 chain reconstruction。

### 4.3 `candidate_0001`: 从随机选择转向训练集经验

**流程概览。** 这次 proposal 不再随机选择 worker，而是尝试按问题类型选择 Train 上历史表现最好的 worker，但 candidate 在训练开始前就因代码错误失效。Proposer 先查看数据说明、baseline 评估、随机选择代码、Train trace 和模型保存流程，再统计哪些问题至少有一个 worker 能答对以及各类问题中哪个 worker 表现最好；随后实现新规则并执行代码风格、编译、接口和保存后重载检查，但因本地缺少 PyTorch，最后一项没有真正运行。

- **Evidence:** Baseline 均匀随机选择 worker，且不会从 Train 学习。160 个 Train 问题中只有 38 个至少有一个 worker 答对；同一个 worker 在 activity、object 和 verb 三类问题中都最常成为最佳选择。
- **Recorded reason:** 随机选择浪费了已有的 worker 历史结果。由于正确样本很少，proposer 认为按问题类型统计最佳 worker 比直接学习文本相似度更稳妥，并假设三类问题可能需要不同 workers。
- **Mechanisms:** 分别统计 activity、object 和 verb 问题上表现最好的 worker；无法识别问题类型时使用全体 Train 上表现最好的 worker；把这些选择保存到模型状态，使评估时的新 router 可以重载。
- **Outcome:** Candidate 在 Train 开始前因错误调用 `torch.zeros(size=1, ...)` 而失败，新的 worker selection 规则没有得到性能评估。
- **Next optimizer response:** `candidate_0002` 的 proposer 明确保留整体策略，只修复 tensor construction。

**Analyst critique.** Evidence 支持“应该利用 Train 结果”，却不充分支持“应该按问题类型分别选择”，因为同一个 worker 已在三类问题中占主导。更严重的是 proposer 明知本地缺少 PyTorch，却仍把静态代码检查当作充分验证，最终遗漏了一个基础 tensor constructor error。该 candidate 未进入训练，因而不能判断新的选择规则是否有效。

证据：`S/1#line=3,17,60,80,121`；`R/1:3-15`；`E#line=2`；`S/2#line=19,59`。

### 4.4 `candidate_0002`: 修复保存状态时的 tensor 错误

**流程概览。** 这次 proposal 保留 `candidate_0001` 的 worker selection 规则，只修复阻止训练运行的代码错误，也是本运行中唯一直接闭合的因果链。Proposer 先查看评估历史、`candidate_0001` 的错误、报告与代码，再核对 router 接口和模型状态的保存方式，定位 tensor size 参数错误；修复后执行代码风格、编译、接口和源码审计，运行期的本地重载检查仍受环境限制。

- **Evidence:** `candidate_0001` 的错误明确指向 `torch.zeros` 的 size 参数格式；新的 worker selection 规则尚未运行，因此没有性能证据支持此时重写规则。
- **Recorded reason:** 失败来自局部状态创建错误，而不是选择规则本身。Proposer 认为只修复该错误，才能把“代码是否能运行”与“选择规则是否有效”分开判断。
- **Mechanisms:** 把 tensor size 改为 PyTorch 接受的 tuple；保留按问题类型和全局最佳 worker 的选择；固定 worker list 顺序并验证保存状态的长度，避免加载时错位。
- **Outcome:** Candidate 完成 Train 和 Dev，说明原错误已消失。Train performance 从 12.50% 升至 16.25%，但 Dev 仍为 7.32%，每题 Dev cost 从 0.1446 升至 0.2978 mUSD。
- **Next optimizer response:** `candidate_0003` 的 proposer 保留按历史结果选择 worker 的默认规则，并尝试进一步利用 query text。

**Analyst critique.** 这是唯一具有 `direct` 因果支持的 chain。错误位置明确，主要改动与错误一一对应，后续运行直接确认错误消失。但“可以完成训练和评估”不代表 worker selection 更好；Dev performance 没有提高且 cost 翻倍，说明不能把代码修复与策略成功混为一谈。

证据：`S/2#line=3,19,59,80,114`；`R/2:3-17`；`E#line=3`；`S/3#line=19,82`。

### 4.5 `candidate_0003`: 按词语重叠参考历史问题

**流程概览。** 这是第一次尝试根据当前问题的文本内容选择 worker，但新增规则没有提高 Dev performance。Proposer 先查看 `candidate_0002` 的评估、报告、代码和 Train trace，再分析正确标签、重复视频和排除当前问题后的文本匹配覆盖率；随后为每个 Train 问题保存词语特征与 worker 得分，实现相似问题检索，并审计保存状态、worker 顺序和评估时允许访问的数据。

- **Evidence:** `candidate_0002` 提高了 Train performance，却没有提高 Dev。Train 中存在 60 组来自同一视频的不同问题；排除当前行后，151/160 个问题仍能找到文本相似的同视频问题。
- **Recorded reason:** 只按 activity、object 或 verb 分组会丢失具体视频内容。Proposer 因此推测，描述相似视频的问题可能适合相同 worker，并试图通过限制参考样本数量、保留组别默认选择来降低过拟合。
- **Mechanisms:** 为每个 Train 问题保存 unigram 和 bigram 词语特征及各 worker 得分；评估新问题时最多参考八个词语最相似的历史问题；将相似问题的建议与按问题类型得到的默认 worker scores 混合，避免完全依赖单个文本匹配。
- **Outcome:** Train performance 达到 23.75%，覆盖全部 38 个至少有一个 worker 能答对的问题；Dev 仍为 7.32%，cost 仍约为 baseline 的两倍。
- **Next optimizer response:** `candidate_0004` 的 proposer 认为 Train 增益可能主要来自“训练问题匹配到它自己的已存记录”，因此限制文本匹配改变默认选择的条件。

**Analyst critique.** Evidence 只证明相似文本可以被找到，没有证明相似问题应选择相同 worker。更关键的是，Train 评估允许一个问题匹配它自己的已存记录，使 23.75% 的 Train performance 无法检验对新问题的泛化。该 proposal 同时改变文本表示、历史问题检索、分数合并和默认选择，Dev 失败后无法定位是哪一项假设不成立。

证据：`S/3#line=3,19,82,97,110,134`；`R/3:3-17`；`E#line=4`；`S/4#line=21,114`。

### 4.6 `candidate_0004`: 限制训练问题匹配自身

**流程概览。** 这次 proposal 保留文本匹配思路，但把默认行为改为按 task 和 view 选择 worker，仅在多个高度相似的历史问题给出一致建议时才改选。Proposer 先查看保留集合、`candidate_0002` 与 `candidate_0003` 的评估、报告、代码和 Train trace，再把已存训练记录与当前 Train 问题对齐，识别“问题匹配自身”风险；实现后执行代码风格、编译、接口和模型保存流程检查。

- **Evidence:** `candidate_0003` 的 Train performance 最高，但 Dev 没有提高且 cost 很高；每个 Train 问题自身都存在于保存的历史记录中，因此可以得到近乎完全相同的文本匹配。
- **Recorded reason:** Proposer 把 Train 与 Dev 的差距归因于两个问题：训练问题能匹配自身，以及较弱的词语重叠也会改变 worker。它因此认为默认选择应依赖更稳定的 task 和 view 统计，文本匹配只能在证据很强时覆盖默认选择。
- **Mechanisms:** 先按 task 和 view 的组合选择 Train 上平均表现最好的 worker；如果该组合样本不足，再退回只按 task 或全部 Train 统计；把最低文本相似度从 0.35 提高到 0.65，并要求至少两个高度相似的历史问题都推荐同一 worker，才允许改变默认选择。
- **Outcome:** Train performance 降至 20.00%，Dev 仍为 7.32%，每题 Dev cost 降至 0.1294 mUSD。Candidate 进入保留集合，并被运行框架选为最终主 candidate。
- **Next optimizer response:** `candidate_0005` 的 proposer 保留按 task 和 view 得到的默认 worker scores，并重新定义历史问题可以传递的分数。

**Analyst critique.** 问题诊断与结果方向一致，但只有 `partial` 因果支持。Proposer 同时改变了默认选择的分组方式、最低相似度和“至少两个样本一致”的要求，汇总结果无法说明哪一项造成 cost 下降。“训练问题匹配自身”是合理解释，却没有通过直接排除自身记录的对照实验验证。

证据：`S/4#line=3,21,114,140`；`R/4:3-20`；`E#line=5`；`S/5#line=33,102`。

### 4.7 `candidate_0005`: 传递相对组别默认值的分数差

**流程概览。** 这次 proposal 保留 `candidate_0004` 按 task 和 view 得到的默认选择，只改变相似历史问题如何影响当前选择，最终没有产生可观察的 Dev 变化。Proposer 先查看评估历史、`candidate_0003` 与 `candidate_0004` 的报告、代码、数据和 traces，再分析排除自身后的文本匹配与 worker choices，判断不同 task 的原始 worker scores 不能直接比较；随后实现相对分数传递，并执行代码风格、编译、接口和数据访问检查。

- **Evidence:** `candidate_0003` 在 Train 命中全部 38 个可解问题，但 Dev 没有提高；`candidate_0004` 在 Train 命中 32 个，同时降低了 Dev cost。不同 task 中某个 worker 的高原始分数，可能只反映该 worker 在该 task 上普遍较强，而不是相似问题特有的信息。
- **Recorded reason:** 相似历史问题可能有用，但不应直接传递它的原始 worker scores。Proposer 认为应该先减去该历史问题所属 task 和 view 的平均 worker scores，只传递“这个具体问题相对其组别通常表现的差异”。
- **Mechanisms:** 对每个历史问题计算各 worker 相对同组平均值的分数差；忽略所有 workers 都得零分、无法提供偏好信息的记录；保留 `candidate_0004` 的默认选择和“至少两个高度相似记录一致才改选”的规则。
- **Outcome:** Train performance 回到 23.75%；Dev performance 和 cost 与 `candidate_0004` 完全相同，并进入保留集合。
- **Next optimizer response:** `candidate_0006` 的 proposer 以该 candidate 为基础，禁止不同 view 的问题相互参考；但它同时错误声称 `candidate_0005` 没有整体评估结果。

**Analyst critique.** 相对分数的解释合理，但其效果没有建立。Train 恢复仍可能来自问题匹配自身，Dev performance 和 cost 也没有显示该分数变换带来独立收益。下一轮 proposer 甚至错误声称该 candidate 没有整体评估，说明后续 response 没有正确使用已经读取的 evidence。

证据：`S/5#line=3,33,102,110,159`；`R/5:3-21`；`E#line=6`；`S/6#line=11,13,102`。

### 4.8 `candidate_0006`: 禁止不同视频视角相互参考

**流程概览。** 这次 proposal 只增加“历史问题必须与当前问题具有相同 view”的限制，但检查材料时错误读取了前一 candidate 的评估状态。Proposer 先查看数据说明、保留集合、评估历史、`candidate_0004` 与 `candidate_0005` 的报告、代码和 Train traces，再统计高词语重叠但来自不同视频的问题；随后复制 `candidate_0005`、加入 view 限制，并执行代码风格、编译、接口和报告一致性检查。

- **Evidence:** Proposer 找到 11 对“文本高度相似但实际来自不同视频”的 Train 问题，它们全部使用不同 view；来自同一视频的高相似问题则具有相同 view。
- **Recorded reason:** 当前问题明确标记了第一人称、第三人称或两种 view，因此不同 view 的历史问题是可以直接排除的一类错误匹配，不需要让文本相似度决定。
- **Mechanisms:** 完整继承 `candidate_0005`；在合并历史问题的相对分数前，排除 view 与当前问题不同的记录。
- **Outcome:** Train、Dev performance 和 cost 都与 `candidate_0005` 完全相同，并进入保留集合。
- **Next optimizer response:** `candidate_0007` 的 proposer 认为文本匹配仍可能依赖“训练问题匹配自身”，因此改为排除当前问题记录后再选择文本影响强度。

**Analyst critique.** 代码改动很集中，但 proposer 使用 evidence 时出现明显错误：它已经读取包含 `candidate_0005` 完整结果的 `evaluations.jsonl`，仍在 event message 和最终报告中声称该 candidate “没有整体评估”。此外，11 对文本冲突只是 Train 上的代理现象，Outcome 没有报告 view 限制是否实际改变任何 Dev worker choice，因此因果效应没有建立。

证据：`S/6#line=3,11,13,102,126`；`R/6:3-17`；`E#line=7`；`S/7#line=15,78`。

### 4.9 `candidate_0007`: 排除自身记录后校准文本影响

**流程概览。** 这是一次直接检验“Train performance 是否依赖问题匹配自身”的 proposal，过程比前几轮更接近可解释实验。Proposer 先查看 candidate 关系、保留集合、`candidate_0005` 与 `candidate_0006` 的评估、报告、代码和 traces，再确认每个 Train 问题可以命中自己的已存记录；随后在排除自身记录的条件下比较五种文本影响强度，并把选出的强度保存到模型中，最后执行代码风格、编译、接口和数据访问检查。

- **Evidence:** `candidate_0005` 和 `candidate_0006` 在 Train 都命中全部 38 个可解问题，但 Dev 不变；当前 Train 问题可以检索自己的历史记录；现有规则把历史问题的相对分数放大 2 倍。
- **Recorded reason:** 文本匹配只有在排除当前问题自己的记录后仍然有效，才可能帮助新问题。Proposer 还认为，多种影响强度效果相同时应选择更小的值，减少不必要的覆盖。
- **Mechanisms:** 对每个 Train 问题临时排除它自己的历史记录；比较 0、0.5、1、1.5 和 2 五种文本影响强度；按三类 task 的平均 Train performance 选择并保存强度。
- **Outcome:** Train performance 降至 19.375%，Dev performance 和 cost 不变。由于 Dev 指标与已有 candidates 相同，该 candidate 仍进入保留集合。
- **Next optimizer response:** `candidate_0008` 的 proposer 以“少命中七个 Train 可解问题且没有 Dev 收益”为由撤回该校准，并返回 `candidate_0006`。

**Analyst critique.** 这是一个逻辑清晰的诊断实验，具有 `partial` 支持。排除自身记录直接削弱了已知的 Train 信息泄漏，但强度仍由同一 Train distribution 选择，不能替代对新问题的检验。下一轮主要依据 Train performance 下降撤回机制，虽然运行框架正式比较 candidates 时只使用 Dev performance 和 cost。

证据：`S/7#line=3,15,78,101,131`；`R/7:3-20`；`E#line=8`；`S/8#line=35,100`。

### 4.10 `candidate_0008`: 增加受限的低相似度参考规则

**流程概览。** 这次 proposal 从 `candidate_0006` 重新分支：保留原有高相似度规则，并在它无法改变默认选择时，尝试参考相似度较低但 task、view 和视频特征接近的历史问题。Proposer 先查看数据说明、评估历史、`candidate_0006` 与 `candidate_0007` 的报告、代码和 Train traces，再比较两者命中的可解问题并分析低相似度历史样本；选择 `candidate_0006` 为基础实现补充规则后，它执行接口检查，并进一步统计新规则预期覆盖的 Train 问题。

- **Evidence:** `candidate_0006` 命中全部 38 个 Train 可解问题，`candidate_0007` 少命中七个。另有 12 个可解问题能找到相似度较低、task 和 view 相同、部分视频特征重叠的历史问题。
- **Recorded reason:** 原有的高相似度规则应保持不变；只有它没有足够证据改选 worker 时，才尝试较弱的文本匹配。Proposer 把 task 相同、view 相同且至少三个视频特征重叠视为较保守的限制。
- **Mechanisms:** 返回 `candidate_0006`；把 0.15 设为低相似度参考的最低值；要求历史问题与当前问题具有相同 task、相同 view 和至少三个共同视频特征；将这条补充规则提供的分数缩小为原值的 35%，避免它完全主导选择。
- **Outcome:** Train performance 保持 23.75%，Dev 仍为 7.32%，每题 cost 升至 0.1360 mUSD，因此 candidate 未进入保留集合。
- **Next optimizer response:** `candidate_0009` 的 proposer 找出该补充规则实际改变的四个 Train worker choices，发现四次全部选错，因此再次返回 `candidate_0006`。

**Analyst critique.** 下一轮把新增规则的四次触发与四次错误选择对齐，提供了 `partial` 的负面因果证据。但最初的 reason 跳过了关键假设：存在低相似度历史问题，不代表其 worker 表现可以迁移到当前问题。该 proposal 又同时增加最低相似度、task、view、特征数量和分数缩放五项条件，失败后仍难以判断哪一项假设有问题。

证据：`S/8#line=3,35,100,120,147,154`；`R/8:3-17`；`E#line=9`；`S/9#line=17,140`。

### 4.11 `candidate_0009`: 改为参考跨 task 的重复视频问题

**流程概览。** 这次 proposal 直接回应 `candidate_0008` 的四次错误选择，但仍用 Train 上的结构特征代替 Dev 上的直接验证。Proposer 先查看保留集合、评估历史、`candidate_0006` 与 `candidate_0008` 的报告、代码、视频标识和 Train worker choices，再确认四次改选全部失败，并检查重复视频如何分布在不同 task；随后返回 `candidate_0006`，实现跨 task 的一致推荐规则，最后执行代码风格、编译、接口和 evidence consistency checks。

- **Evidence:** `candidate_0008` 新增规则改变了四个 Train worker choices，四次全部错误。来自同一视频的重复问题通常属于不同 task；相反，task 相同但文本相似度较低的问题往往来自不同视频。
- **Recorded reason:** 应参考的不是“同 task 的较弱文本匹配”，而是“同 view、来自相关视频内容但属于不同 task 的问题”。Proposer还认为，至少两个历史问题都推荐同一 worker，可以减少偶然文本匹配造成的误选。
- **Mechanisms:** 再次返回 `candidate_0006`；只参考 task 不同但 view 相同的历史问题；要求最相似的两个记录都把同一 worker 评为最佳；仍把这条补充规则的分数缩小为原值的 35%。
- **Outcome:** Train、Dev performance 和 cost 都与 `candidate_0006` 相同，并进入保留集合。
- **Next optimizer response:** `candidate_0010` 的 proposer 报告该规则改变了三个 Train worker choices，但没有带来答对问题或 Dev improvement，因此再次返回 `candidate_0006`。

**Analyst critique.** Proposal 对 `candidate_0008` 的具体失败作出了连贯回应，但仍只有 `partial` 支持。Proposer 自己承认无法看到完整的逐 worker Train scores，九组按文本和视频字段构造的近邻不能证明 worker choice 可以迁移。它又同时改变了“必须跨 task”和“两个历史问题必须推荐同一 worker”，无法分别归因。

证据：`S/9#line=3,17,140,148,159,172`；`R/9:3-19`；`E#line=10`；`R/10:19-23`。

### 4.12 `candidate_0010`: 只调整一个最低相似度

**流程概览。** 这是末轮 proposal，目标是把此前包含多项条件的补充规则收缩为一个可解释的数值修改，并在实现后主动修正自己的计算。Proposer 先查看数据说明、保留集合、`candidate_0006` 与 `candidate_0009` 的评估、报告、代码和 Train worker choices，再对齐视频标识、比较候选之间的选择差异并扫描同 view 问题的文本相似度；它最初提出把阈值降至 0.60，完成首轮实现和静态检查后重读代码执行顺序，发现相似度会先乘 1.15，于是把最终阈值收紧为 0.70 并重新验证。

- **Evidence:** `candidate_0006` 稳定留在保留集合中；Train 里相似度至少为 0.35 且 view 相同的问题对，没有发现“文本相似但来自不同视频”的冲突；当前规则要求单个历史问题经过加权后的相似度至少达到 0.80，可能阻止少量有效参考。
- **Recorded reason:** Proposer 最初计划把最低值从 0.80 降到 0.60，随后发现代码会先把同 view 相似度乘 1.15，因此原规则已经允许原始相似度为 0.77 的样本。真正仍被阻止的只有相似度约为 0.62 的一对记录，所以 proposer 把修改收紧为 0.70。
- **Mechanisms:** 完整复制 `candidate_0006`；只把“单个历史问题足以改变默认选择”的加权相似度最低值从 0.80 降至 0.70。
- **Outcome:** Train、Dev performance 和 cost 都与 `candidate_0006` 完全相同，并进入最终保留集合。
- **Next optimizer response:** `Not identifiable`。该 candidate 评估后没有后续 optimizer 动作。运行框架随后因达到 10 次上限终止搜索并选择 `candidate_0004`，但该收尾动作没有用于继续搜索，因此不构成 optimizer response。

**Analyst critique.** 这是本运行中最清晰的 proposer 自我纠错案例。最终只修改一个数值，比此前同时改变多项规则更容易解释；但所有汇总结果都没有变化，而且 artifacts 没有记录新阈值在 Dev 上是否触发，因此仍不能证明该数值产生实际效应。

证据：`S/10#line=3,53,117,134,145,168`；`R/10:1-15`；`E#line=11`；`SUM#/optimizer`。

## 5. Interpretation boundary

本报告中的 Evidence 和 Recorded reason 只来自 candidate 生成当时的 events 与 report；其中 Reason 是 proposer 主动记录的 reasoning summary，不是隐藏 chain of thought。Outcome 来自生成后的 candidate evaluation，Next optimizer response 只记录后续搜索中明确使用的反应，Analyst critique 才使用完整后验 artifacts。后验信息不会被写回 optimizer 当时的 Evidence，未用于继续搜索的收尾选择和终止动作也不会冒充 response。Optimizer 对代码作用的解释只有在 Outcome 直接检验该作用路径时才获得因果支持，叙事完整本身不视为证明。
