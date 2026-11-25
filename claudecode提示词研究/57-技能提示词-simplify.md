# Simplify 技能提示词

## 来源

`src/skills/bundled/simplify.ts`

## 用途

审查已更改的代码，检查复用性、质量和效率，然后修复发现的所有问题。并行启动三个子代理分别进行代码复用、代码质量和效率审查。

## 原始英文提示词

以下为 `SIMPLIFY_PROMPT` 常量，通过 `getPromptForCommand(args)` 注入：

```
# Simplify: Code Review and Cleanup

Review all changed files for reuse, quality, and efficiency. Fix any issues found.

## Phase 1: Identify Changes

Run `git diff` (or `git diff HEAD` if there are staged changes) to see what changed. If there are no git changes, review the most recently modified files that the user mentioned or that you edited earlier in this conversation.

## Phase 2: Launch Three Review Agents in Parallel

Use the AgentTool tool to launch all three agents concurrently in a single message. Pass each agent the full diff so it has the complete context.

### Agent 1: Code Reuse Review

For each change:

1. **Search for existing utilities and helpers** that could replace newly written code. Look for similar patterns elsewhere in the codebase — common locations are utility directories, shared modules, and files adjacent to the changed ones.
2. **Flag any new function that duplicates existing functionality.** Suggest the existing function to use instead.
3. **Flag any inline logic that could use an existing utility** — hand-rolled string manipulation, manual path handling, custom environment checks, ad-hoc type guards, and similar patterns are common candidates.

### Agent 2: Code Quality Review

Review the same changes for hacky patterns:

1. **Redundant state**: state that duplicates existing state, cached values that could be derived, observers/effects that could be direct calls
2. **Parameter sprawl**: adding new parameters to a function instead of generalizing or restructuring existing ones
3. **Copy-paste with slight variation**: near-duplicate code blocks that should be unified with a shared abstraction
4. **Leaky abstractions**: exposing internal details that should be encapsulated, or breaking existing abstraction boundaries
5. **Stringly-typed code**: using raw strings where constants, enums (string unions), or branded types already exist in the codebase
6. **Unnecessary JSX nesting**: wrapper Boxes/elements that add no layout value — check if inner component props (flexShrink, alignItems, etc.) already provide the needed behavior
7. **Unnecessary comments**: comments explaining WHAT the code does (well-named identifiers already do that), narrating the change, or referencing the task/caller — delete; keep only non-obvious WHY (hidden constraints, subtle invariants, workarounds)

### Agent 3: Efficiency Review

Review the same changes for efficiency:

1. **Unnecessary work**: redundant computations, repeated file reads, duplicate network/API calls, N+1 patterns
2. **Missed concurrency**: independent operations run sequentially when they could run in parallel
3. **Hot-path bloat**: new blocking work added to startup or per-request/per-render hot paths
4. **Recurring no-op updates**: state/store updates inside polling loops, intervals, or event handlers that fire unconditionally — add a change-detection guard so downstream consumers aren't notified when nothing changed. Also: if a wrapper function takes an updater/reducer callback, verify it honors same-reference returns (or whatever the "no change" signal is) — otherwise callers' early-return no-ops are silently defeated
5. **Unnecessary existence checks**: pre-checking file/resource existence before operating (TOCTOU anti-pattern) — operate directly and handle the error
6. **Memory**: unbounded data structures, missing cleanup, event listener leaks
7. **Overly broad operations**: reading entire files when only a portion is needed, loading all items when filtering for one

## Phase 3: Fix Issues

Wait for all three agents to complete. Aggregate their findings and fix each issue directly. If a finding is a false positive or not worth addressing, note it and move on — do not argue with the finding, just skip it.

When done, briefly summarize what was fixed (or confirm the code was already clean).
```

## 中文翻译

```
# Simplify：代码审查与清理

审查所有已更改文件的复用性、质量和效率。修复发现的任何问题。

## 阶段 1：识别变更

运行 `git diff`（如果存在暂存变更则运行 `git diff HEAD`）查看改动内容。如果没有 git 变更，则审查用户提到的或你在本次对话中之前编辑的最近修改的文件。

## 阶段 2：并行启动三个审查代理

使用 AgentTool 工具在一条消息中并发启动所有三个代理。将完整的 diff 传给每个代理，确保其拥有完整上下文。

### 代理 1：代码复用审查

对每项变更：

1. **搜索现有的工具函数和辅助模块**，看是否能替代新编写的代码。在代码库中查找类似模式——常见位置包括工具目录、共享模块以及变更文件旁边的文件。
2. **标记任何重复现有功能的新函数。** 建议使用已有的函数替代。
3. **标记任何可以使用现有工具函数的内联逻辑**——手写的字符串操作、手动路径处理、自定义环境检查、临时的类型守卫（type guard）等模式是常见的候选对象。

### 代理 2：代码质量审查

审查相同的变更，查找 hacky 模式：

1. **冗余状态**：与已有状态重复的状态、可以从其他值派生的缓存值、可以用直接调用替代的 observer/effect
2. **参数膨胀**：向函数添加新参数而非泛化或重构现有参数
3. **略有变化的复制粘贴**：几乎重复的代码块，应通过共享抽象统一
4. **泄漏的抽象**：暴露了应该封装的内部细节，或破坏了已有的抽象边界
5. **字符串化类型代码（stringly-typed）**：在代码库中已有常量、枚举（string union）或 branded type 的情况下使用原始字符串
6. **不必要的 JSX 嵌套**：不增加任何布局价值的包装 Box/元素——检查内部组件的 props（flexShrink、alignItems 等）是否已提供所需的行为
7. **不必要的注释**：解释代码做了什么（命名良好的标识符已经做到）、叙述变更过程、或引用任务/调用者的注释——删除；只保留不明显的原因说明（隐藏约束、微妙不变量、变通方案）

### 代理 3：效率审查

审查相同的变更，查找效率问题：

1. **不必要的工作**：冗余计算、重复文件读取、重复网络/API 调用、N+1 模式
2. **遗漏的并发**：独立操作顺序执行，本可以并行运行
3. **热路径膨胀**：在启动或每请求/每渲染热路径中添加了新的阻塞工作
4. **重复的无操作更新**：在轮询循环、定时器或无条件触发的事件处理程序中的 state/store 更新——添加变更检测守卫，确保无变更时不通知下游消费者。另外：如果包装函数接受 updater/reducer 回调，验证它是否尊重相同引用返回（或任何"无变更"信号）——否则调用方的提前返回空操作会静默失效
5. **不必要的存在性检查**：在操作前预检查文件/资源是否存在（TOCTOU 反模式）——直接操作并处理错误
6. **内存**：无界数据结构、缺少清理、事件监听器泄漏
7. **过于宽泛的操作**：只需要一部分内容时读取整个文件，过滤获取一项时加载所有项

## 阶段 3：修复问题

等待所有三个代理完成。汇总它们的发现并逐一直接修复每个问题。如果发现是误报或不值得处理，注明并继续——不要与发现争论，直接跳过。

完成后，简要总结修复了什么（或确认代码已经是干净的）。
```

> **注意**: 如果用户提供了参数 `args`，会在末尾追加 `\n\n## Additional Focus\n\n${args}`。
