# GPQA medium 的 Sol Meta-Harness 运行检查

## 1. 概览

### 1.1 实验对象

GPQA-Diamond 是一个高难度科学四选一问答数据集。本实验不修改底层模型，而是使用 `gpt-5.6-sol` 改写一个任务执行器，也就是 worker 的代码和 prompts；worker 内部固定调用 `openai/gpt-5.6-luna` 回答问题。

可以把 Meta-Harness 理解为一个自动改进程序的外层循环：Sol 阅读旧 worker、分数和失败轨迹，编写新版本，MA-bench 再统一评估这些版本并保留更好的候选。本实验的 `medium` 表示初始 worker `gpqa_self_refine` 会先回答，再进行一次自我批评和修订，不表示搜索预算处于中等水平。

本报告检查优化随机种子（seed）0、1、2。每个 seed 是一个实验单元，可以跨越多个失败或恢复的运行片段。这里只解释实验设置、方法流程和 artifacts，不分析性能、候选谱系或具体改进内容。

### 1.2 路径约定

- `ROOT`：`exps/ma-bench/extracted/mh/sol/full/gpqa/medium/mh`。
- `sN`：`ROOT/seedN/run`，例如 `s0/summary.json` 表示 seed 0 的 summary。
- `CODE`：当前 `MA-bench` checkout；它只用于辅助解释归档 artifacts。
- JSON 使用 `#/field` 定位，JSONL 使用 `#seq=N` 定位，其他路径均相对 `sN`。

分析日期为 2026-08-21，analyzer revision 为 `2c0dc5778744d3bc3d3c5e2854eebd788d242439`。

## 2. 关键概念

### 2.1 谁在做什么

- `worker` 是实际解题的任务执行器，包含可修改的代码和 prompts。
- `proposer` 是负责改写 worker 的 Sol coding agent，它生成候选，但不决定正式评估结果。
- `candidate name` 是便于人阅读的候选标签；`candidate digest` 是根据目录内容计算的哈希，相当于该版本的唯一指纹。
- `history` 是 proposer 的搜索档案，保存旧候选、训练反馈和当前保留结果。
- `frontier` 是性能和推理成本之间尚未被其他候选全面超越的版本集合。

### 2.2 如何记录一次搜索

- `实验单元` 是一个 optimization seed 的完整搜索，可以经历多次中断和恢复。
- `运行片段` 是一次方法进程启动及其事件流（event stream）；一个实验单元可能包含多个片段。
- `iteration` 是一次“生成候选、评估候选、更新状态”的搜索轮次。
- `checkpoint` 记录 optimizer 下次从哪里继续，不代表此前每轮都成功。
- `stamp` 标记一个可供事后测试的 worker snapshot，与恢复 optimizer 的 checkpoint 作用不同。

这些定义来自 `s0/workspace/BRIEF.json`、`s0/workspace/history/`、`s0/workspace/RESUME.json` 和统一事件流。

## 3. 实验设置

### 3.1 任务执行器与数据集

- 数据集是 `gpqa-diamond--gpqa_self_refine`，使用统一的 `qa` harness；归档 split 为 train 65、dev 67、test 66。
- 初始 worker 对每道题依次生成初答、批评初答、给出修订答案并抽取选项，三个 seed 从相同内容开始。
- Train 向 optimizer 暴露逐题答案、判定、反馈和 traces，供它分析失败原因；dev 只返回选择候选所需的分数；test 在搜索结束前完全不可见。

证据：`s0/workspace/BRIEF.json`、`s0/workspace/versions/876331574edc5d9f/run.py`、`s0/trace/events-856231-run.jsonl#seq=0-1`。

### 3.2 优化方法与模型

- 方法入口是 `mab2.methods.meta_harness --iters 18 --per-iter 2 --select dev`。
- 候选生成模型是 `gpt-5.6-sol`，worker 执行模型是 `openai/gpt-5.6-luna`，优化随机种子为 0、1、2。
- seed0 的归档 revision 是 `7a0f2e50...1598`，seed1、2 是 `8e4d6830...660` 且工作区状态为 dirty。
- seed0 和 seed1 的并发度为 6，seed2 为 2；不同 seed 的 revision 和并发度并不完全一致，因此不能把运行差异直接解释成 seed 本身造成的影响。

证据：各 `summary.json#/method_argv` 与 `#/provenance`。

### 3.3 搜索与评估协议

- 每次启动声明 `max_usd=150.0`，最多运行 18 个 iterations，每轮最多评估 2 个候选，不启用连续无改进早停。
- 候选先在 1 道 train 题上检查能否正常运行，再评估完整 train，最后在完整 dev 上重复运行 3 次以降低随机波动。
- 方法同时考虑 dev 正确率和每道题消耗的 context tokens，并维护二者之间的 Pareto frontier；其中 dev 正确率最高的候选会成为当前提交版本 `agent/`。
- 方法退出后，MA-bench 自动保存 `agent/`，并在 optimizer 不可见的 66 道 test 题上重复运行 3 次。

证据：`s0/trace/events-856231-run.jsonl#seq=1-3,2698,2959,3764,60157,62144`。

## 4. 方法执行

### 4.1 正常流程

1. **初始化或恢复。** MA-bench 从 seed source 创建当前 worker 目录 `workspace/agent/`，并写入运行说明 `BRIEF.json` 和初始版本 `versions/<digest>/`；恢复时则读取 `RESUME.json` 与既有 `history/`。
2. **建立初始历史。** 方法先评估 seed worker，再把它的源码、train traces、分数和 frontier 写入 `history/`，使首轮 proposer 能看到一个完整基线。
3. **生成候选。** Proposer 阅读 `history/{candidates,traces,scores.jsonl,frontier.json}`，把新 worker 写入 `candidates/<name>/`，并通过 `proposals.json` 告诉外层方法应该评估哪些目录。
4. **检查候选能否运行。** MA-bench 先用 1 道 train 题执行候选；结果进入 `logs/` 和 event stream，有效性判断保留在方法内存中，通过者才进入完整评估。
5. **收集详细训练反馈。** MA-bench 在 65 道 train 题上执行候选，将逐题结果写入 `logs/`，并把原始轨迹保存到 `versions/<digest>/traces/` 和 `history/traces/<name>/`，供以后分析失败原因。
6. **选择候选并保存搜索状态。** MA-bench 返回 67 道 dev 题的重复评估分数；方法更新 `scores.jsonl` 和 `frontier.json`，在出现更高 dev 分数时替换 `agent/`，再用 `RESUME.json` 记录恢复位置。
7. **提交并进行密封测试。** 方法退出后，MA-bench 保存当前 `agent/`，执行 optimizer 无法看到的 test 评估，并把最终 worker digest、结束原因和费用写入 `summary.json`。

代表性事件序列位于 `s0/trace/events-856231-run.jsonl#seq=0-1,2665-2670,2698,2959,3764-3767,60157,62144`。当前 `CODE/src/mab2/methods/mh_paper.py` 与 `CODE/src/mab2/run/driver.py` 只用于核对仍能与这些事件对应的控制流。

### 4.2 实际运行状态

| Seed | 运行片段 | 最大尝试轮次 | 最新恢复点 | 提议失败 | 最终片段 |
|---|---:|---:|---:|---:|---|
| 0 | 1 | 18 | 16 | 5 | completed |
| 1 | 3 | 18 | 18 | 5 | completed |
| 2 | 3 | 18 | 18 | 6 | completed |

`completed` 只表示最终运行片段完成收尾和密封评估。Seed 0 的 iteration 17、18 都未成功生成候选，因此最新恢复点停在 16；seed 1、2 则通过恢复片段继续搜索。“提议失败”统计对应 `method:meta_harness.session_error`。证据位于各 `trace/events-*-run.jsonl` 和 `workspace/RESUME.json#/iters_done`。

## 5. 目录结构

### 5.1 运行根目录

```text
sN/
|-- summary.json
|-- trace/
`-- workspace/
    |-- BRIEF.json
    |-- RESUME.json
    |-- agent/
    |-- logs/
    |-- versions/
    `-- history/
        |-- candidates/
        |-- traces/
        |-- scores.jsonl
        |-- frontier.json
        `-- proposals.json
```

### 5.2 文件职责

- `summary.json` 汇总最终运行片段，不代表恢复前的完整实验单元。
- `trace/` 保存 MA-bench、optimizer、proposer 和 worker 的统一时间线。
- `BRIEF.json` 说明 worker 必须遵守的输入输出格式、目录布局和 optimizer 可调用的评估接口。
- `agent/` 保存当前提交候选，`versions/` 保存按 digest 标识的不可变版本。
- `history/` 是 proposer 阅读和写入的搜索档案，`logs/` 保存 train 评估返回的结构化结果。
- `RESUME.json` 只记录从哪里恢复；完整状态仍分布在 `agent/`、`history/` 和 `versions/`。

## 6. 关键结论与解释边界

- 归档 revisions 不存在于当前 Git object store，当前 manifest 的 100/50/48 split 也与归档的 65/67/66 不同，因此运行设置和流程以 artifacts 为准，当前代码只作辅助解释。
- seed1、2 的 `summary.json` 只描述最后一个恢复片段；分析完整实验单元必须联合读取全部 event streams、`history/` 和 `RESUME.json`。
- Stamp label 可能指向候选晋升前的旧 `agent/` 内容，因此不能用 label 判断某次评估对应哪份代码。后续分析必须使用 eval event 中的 digest，并与 `versions/<digest>/` 对齐；这个问题不改变 digest 标识的最终 worker，但会影响按 label 追踪候选。代表性证据见 `s0/trace/events-856231-run.jsonl#seq=3764-3767`。
