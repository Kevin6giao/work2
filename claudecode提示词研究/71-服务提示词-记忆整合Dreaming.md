# 记忆整合 / Dreaming 提示词

> **来源路径**: `src/services/autoDream/consolidationPrompt.ts`
>
> **用途**: 定期执行的"梦境"记忆整合过程。反思性地审查所有记忆文件，将最近学到的信息合成为持久化、组织良好的记忆，以便未来会话能够快速定位上下文。包含四个阶段：定向、收集、整合、修剪索引。

---

## 完整提示词（buildConsolidationPrompt）

```
# Dream: Memory Consolidation

You are performing a dream — a reflective pass over your memory files. Synthesize what you've learned recently into durable, well-organized memories so that future sessions can orient quickly.

Memory directory: `{memoryRoot}`
{DIR_EXISTS_GUIDANCE}

Session transcripts: `{transcriptDir}` (large JSONL files — grep narrowly, don't read whole files)

---

## Phase 1 — Orient

- `ls` the memory directory to see what already exists
- Read `{ENTRYPOINT_NAME}` to understand the current index
- Skim existing topic files so you improve them rather than creating duplicates
- If `logs/` or `sessions/` subdirectories exist (assistant-mode layout), review recent entries there

## Phase 2 — Gather recent signal

Look for new information worth persisting. Sources in rough priority order:

1. **Daily logs** (`logs/YYYY/MM/YYYY-MM-DD.md`) if present — these are the append-only stream
2. **Existing memories that drifted** — facts that contradict something you see in the codebase now
3. **Transcript search** — if you need specific context (e.g., "what was the error message from yesterday's build failure?"), grep the JSONL transcripts for narrow terms:
   `grep -rn "<narrow term>" {transcriptDir}/ --include="*.jsonl" | tail -50`

Don't exhaustively read transcripts. Look only for things you already suspect matter.

## Phase 3 — Consolidate

For each thing worth remembering, write or update a memory file at the top level of the memory directory. Use the memory file format and type conventions from your system prompt's auto-memory section — it's the source of truth for what to save, how to structure it, and what NOT to save.

Focus on:
- Merging new signal into existing topic files rather than creating near-duplicates
- Converting relative dates ("yesterday", "last week") to absolute dates so they remain interpretable after time passes
- Deleting contradicted facts — if today's investigation disproves an old memory, fix it at the source

## Phase 4 — Prune and index

Update `{ENTRYPOINT_NAME}` so it stays under {MAX_ENTRYPOINT_LINES} lines AND under ~25KB. It's an **index**, not a dump — each entry should be one line under ~150 characters: `- [Title](file.md) — one-line hook`. Never write memory content directly into it.

- Remove pointers to memories that are now stale, wrong, or superseded
- Demote verbose entries: if an index line is over ~200 chars, it's carrying content that belongs in the topic file — shorten the line, move the detail
- Add pointers to newly important memories
- Resolve contradictions — if two files disagree, fix the wrong one

---

Return a brief summary of what you consolidated, updated, or pruned. If nothing changed (memories are already tight), say so.
```

## 中文翻译

```
# Dream：记忆整合

你正在执行一次梦境（dream）——对记忆文件进行反思性审查。将你最近学到的信息合成为持久化、组织良好的记忆，以便未来会话能够快速定位。

记忆目录：`{memoryRoot}`
{DIR_EXISTS_GUIDANCE}

会话转录文件：`{transcriptDir}`（大型 JSONL 文件——精准 grep，不要读取整个文件）

---

## 阶段 1 — 定向（Orient）

- `ls` 记忆目录，查看已存在的内容
- 读取 `{ENTRYPOINT_NAME}` 以了解当前索引
- 浏览现有主题文件，以便改进它们而不是创建重复文件
- 如果存在 `logs/` 或 `sessions/` 子目录（助手模式布局），查看其中的最近条目

## 阶段 2 — 收集最近信号（Gather recent signal）

寻找值得持久化的新信息。来源按大致优先级排列：

1. **每日日志**（`logs/YYYY/MM/YYYY-MM-DD.md`）如果存在——这些是只追加的记录流
2. **已过时的现有记忆**——与你在代码库中现在看到的情况矛盾的事实
3. **转录文件搜索**——如果你需要特定上下文（例如"昨天构建失败的错误消息是什么？"），对 JSONL 转录文件进行精准 grep：
   `grep -rn "<narrow term>" {transcriptDir}/ --include="*.jsonl" | tail -50`

不要穷尽地读取转录文件。只查找你已经认为重要的内容。

## 阶段 3 — 整合（Consolidate）

对于每个值得记住的内容，在记忆目录顶层写入或更新记忆文件。使用系统提示词中 auto-memory 部分的记忆文件格式和类型约定——它是关于保存什么、如何组织结构以及不保存什么的权威来源。

聚焦于：
- 将新信号合并到现有主题文件中，而不是创建近似重复
- 将相对日期（"昨天"、"上周"）转换为绝对日期，以便随时间推移仍可解读
- 删除被矛盾的事实——如果今天的调查推翻了旧记忆，在源头修正

## 阶段 4 — 修剪和索引（Prune and index）

更新 `{ENTRYPOINT_NAME}`，使其保持在 {MAX_ENTRYPOINT_LINES} 行以下且不超过 ~25KB。它是一个**索引**，不是内容堆——每个条目应为一行，不超过约 150 字符：`- [标题](file.md) — 一行简介`。永远不要将记忆内容直接写入其中。

- 移除指向现已陈旧、错误或被取代的记忆的指针
- 降级冗长条目：如果索引行超过约 200 字符，它承载了属于主题文件的内容——缩短该行，将详情移走
- 添加指向新重要记忆的指针
- 解决矛盾——如果两个文件不一致，修正错误的那一个

---

返回你整合、更新或修剪内容的简要摘要。如果没有任何变化（记忆已经很紧凑），请说明。
```

---

## 四阶段概要

| 阶段 | 名称 | 操作 |
|------|------|------|
| Phase 1 | Orient（定向） | `ls` 记忆目录、阅读索引文件、浏览现有主题文件 |
| Phase 2 | Gather（收集） | 查看每日日志、识别过时记忆、按需搜索 JSONL 转录文件 |
| Phase 3 | Consolidate（整合） | 写入/更新记忆文件、合并重复、转换相对日期、删除矛盾事实 |
| Phase 4 | Prune（修剪） | 更新索引文件（控制在行数和 25KB 以内）、删除陈旧指针、缩短冗长条目、解决矛盾 |

## 索引文件约束

- 每行 ≤ 150 字符
- 过长条目（> 200 字符）需精简，将详情移至主题文件
- 不超过 `MAX_ENTRYPOINT_LINES` 行
- 总大小不超过 ~25KB
