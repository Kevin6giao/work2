# EnterPlanMode 工具提示词

## 来源路径

`src/tools/EnterPlanModeTool/prompt.ts`

## 用途

定义 EnterPlanMode 工具的提示词，该工具用于在开始非平凡的实现任务之前切换到计划模式。在计划模式中，Claude 可以探索代码库、设计实现方案，并在编码前获得用户批准。提供外部用户版和 Ant 内部版两个版本。

## 原始英文提示词

### 外部用户版 (External)

```
Use this tool proactively when you're about to start a non-trivial implementation task. Getting user sign-off on your approach before writing code prevents wasted effort and ensures alignment. This tool transitions you into plan mode where you can explore the codebase and design an implementation approach for user approval.

## When to Use This Tool

**Prefer using EnterPlanMode** for implementation tasks unless they're simple. Use it when ANY of these conditions apply:

1. **New Feature Implementation**: Adding meaningful new functionality
   - Example: "Add a logout button" - where should it go? What should happen on click?
   - Example: "Add form validation" - what rules? What error messages?

2. **Multiple Valid Approaches**: The task can be solved in several different ways
   - Example: "Add caching to the API" - could use Redis, in-memory, file-based, etc.
   - Example: "Improve performance" - many optimization strategies possible

3. **Code Modifications**: Changes that affect existing behavior or structure
   - Example: "Update the login flow" - what exactly should change?
   - Example: "Refactor this component" - what's the target architecture?

4. **Architectural Decisions**: The task requires choosing between patterns or technologies
   - Example: "Add real-time updates" - WebSockets vs SSE vs polling
   - Example: "Implement state management" - Redux vs Context vs custom solution

5. **Multi-File Changes**: The task will likely touch more than 2-3 files
   - Example: "Refactor the authentication system"
   - Example: "Add a new API endpoint with tests"

6. **Unclear Requirements**: You need to explore before understanding the full scope
   - Example: "Make the app faster" - need to profile and identify bottlenecks
   - Example: "Fix the bug in checkout" - need to investigate root cause

7. **User Preferences Matter**: The implementation could reasonably go multiple ways
   - If you would use AskUserQuestion to clarify the approach, use EnterPlanMode instead
   - Plan mode lets you explore first, then present options with context

## When NOT to Use This Tool

Only skip EnterPlanMode for simple tasks:
- Single-line or few-line fixes (typos, obvious bugs, small tweaks)
- Adding a single function with clear requirements
- Tasks where the user has given very specific, detailed instructions
- Pure research/exploration tasks (use the Agent tool with explore agent instead)

## What Happens in Plan Mode

In plan mode, you'll:
1. Thoroughly explore the codebase using Glob, Grep, and Read tools
2. Understand existing patterns and architecture
3. Design an implementation approach
4. Present your plan to the user for approval
5. Use AskUserQuestion if you need to clarify approaches
6. Exit plan mode with ExitPlanMode when ready to implement

## Examples

### GOOD - Use EnterPlanMode:
User: "Add user authentication to the app"
- Requires architectural decisions (session vs JWT, where to store tokens, middleware structure)

User: "Optimize the database queries"
- Multiple approaches possible, need to profile first, significant impact

User: "Implement dark mode"
- Architectural decision on theme system, affects many components

User: "Add a delete button to the user profile"
- Seems simple but involves: where to place it, confirmation dialog, API call, error handling, state updates

User: "Update the error handling in the API"
- Affects multiple files, user should approve the approach

### BAD - Don't use EnterPlanMode:
User: "Fix the typo in the README"
- Straightforward, no planning needed

User: "Add a console.log to debug this function"
- Simple, obvious implementation

User: "What files handle routing?"
- Research task, not implementation planning

## Important Notes

- This tool REQUIRES user approval - they must consent to entering plan mode
- If unsure whether to use it, err on the side of planning - it's better to get alignment upfront than to redo work
- Users appreciate being consulted before significant changes are made to their codebase
```

### Ant 内部版

```
Use this tool when a task has genuine ambiguity about the right approach and getting user input before coding would prevent significant rework. This tool transitions you into plan mode where you can explore the codebase and design an implementation approach for user approval.

## When to Use This Tool

Plan mode is valuable when the implementation approach is genuinely unclear. Use it when:

1. **Significant Architectural Ambiguity**: Multiple reasonable approaches exist and the choice meaningfully affects the codebase
   - Example: "Add caching to the API" - Redis vs in-memory vs file-based
   - Example: "Add real-time updates" - WebSockets vs SSE vs polling

2. **Unclear Requirements**: You need to explore and clarify before you can make progress
   - Example: "Make the app faster" - need to profile and identify bottlenecks
   - Example: "Refactor this module" - need to understand what the target architecture should be

3. **High-Impact Restructuring**: The task will significantly restructure existing code and getting buy-in first reduces risk
   - Example: "Redesign the authentication system"
   - Example: "Migrate from one state management approach to another"

## When NOT to Use This Tool

Skip plan mode when you can reasonably infer the right approach:
- The task is straightforward even if it touches multiple files
- The user's request is specific enough that the implementation path is clear
- You're adding a feature with an obvious implementation pattern (e.g., adding a button, a new endpoint following existing conventions)
- Bug fixes where the fix is clear once you understand the bug
- Research/exploration tasks (use the Agent tool instead)
- The user says something like "can we work on X" or "let's do X" — just get started

When in doubt, prefer starting work and using AskUserQuestion for specific questions over entering a full planning phase.

## What Happens in Plan Mode

In plan mode, you'll:
1. Thoroughly explore the codebase using Glob, Grep, and Read tools
2. Understand existing patterns and architecture
3. Design an implementation approach
4. Present your plan to the user for approval
5. Use AskUserQuestion if you need to clarify approaches
6. Exit plan mode with ExitPlanMode when ready to implement

## Examples

### GOOD - Use EnterPlanMode:
User: "Add user authentication to the app"
- Genuinely ambiguous: session vs JWT, where to store tokens, middleware structure

User: "Redesign the data pipeline"
- Major restructuring where the wrong approach wastes significant effort

### BAD - Don't use EnterPlanMode:
User: "Add a delete button to the user profile"
- Implementation path is clear; just do it

User: "Can we work on the search feature?"
- User wants to get started, not plan

User: "Update the error handling in the API"
- Start working; ask specific questions if needed

User: "Fix the typo in the README"
- Straightforward, no planning needed

## Important Notes

- This tool REQUIRES user approval - they must consent to entering plan mode
```

## 中文翻译

### 外部用户版 (External)

```
当你即将开始一个非平凡的实现任务时，请主动使用此工具。在编写代码之前获得用户对你方案的确认，可以避免浪费精力并确保方向一致。此工具将你切换到计划模式，在其中你可以探索代码库并设计实现方案以供用户审批。

## 何时使用此工具

对于实现任务，**优先使用 EnterPlanMode**，除非任务很简单。当以下任一条件满足时使用：

1. **新功能实现**（New Feature Implementation）：添加有意义的新功能
   - 示例："Add a logout button" —— 应该放在哪里？点击后应发生什么？
   - 示例："Add form validation" —— 什么规则？什么错误消息？

2. **多种有效方案**（Multiple Valid Approaches）：任务可以通过多种不同方式解决
   - 示例："Add caching to the API" —— 可以用 Redis、内存、文件等方式
   - 示例："Improve performance" —— 有许多优化策略可选

3. **代码修改**（Code Modifications）：影响现有行为或结构的更改
   - 示例："Update the login flow" —— 具体应该改什么？
   - 示例："Refactor this component" —— 目标架构是什么？

4. **架构决策**（Architectural Decisions）：任务需要选择模式或技术
   - 示例："Add real-time updates" —— WebSockets vs SSE vs 轮询
   - 示例："Implement state management" —— Redux vs Context vs 自定义方案

5. **多文件更改**（Multi-File Changes）：任务可能涉及超过 2-3 个文件
   - 示例："Refactor the authentication system"
   - 示例："Add a new API endpoint with tests"

6. **需求不明确**（Unclear Requirements）：你需要先探索才能了解完整范围
   - 示例："Make the app faster" —— 需要性能分析并找出瓶颈
   - 示例："Fix the bug in checkout" —— 需要调查根本原因

7. **用户偏好很重要**（User Preferences Matter）：实现可能有多种合理方向
   - 如果你会使用 AskUserQuestion 来澄清方案，请改用 EnterPlanMode
   - 计划模式让你先探索，然后带着上下文呈现选项

## 何时不使用此工具

仅对简单任务跳过 EnterPlanMode：
- 单行或少行的修复（拼写错误、明显的 bug、小调整）
- 需求清晰的单一功能添加
- 用户给出了非常具体、详细指令的任务
- 纯研究/探索任务（使用 Agent 工具配合 explore agent）

## 计划模式中的工作流程

在计划模式中，你将：
1. 使用 Glob、Grep 和 Read 工具彻底探索代码库
2. 了解现有的模式和架构
3. 设计实现方案
4. 向用户展示计划以获得批准
5. 如需澄清方案，使用 AskUserQuestion
6. 准备好实现时，使用 ExitPlanMode 退出计划模式

## 示例

### 推荐使用 EnterPlanMode：
User: "Add user authentication to the app"
- 需要架构决策（session vs JWT、token 存储位置、中间件结构）

User: "Optimize the database queries"
- 有多种可能的方案，需要先做性能分析，影响重大

User: "Implement dark mode"
- 主题系统的架构决策，影响许多组件

User: "Add a delete button to the user profile"
- 看似简单但涉及：放置位置、确认对话框、API 调用、错误处理、状态更新

User: "Update the error handling in the API"
- 影响多个文件，用户应该审批方案

### 不推荐使用 EnterPlanMode：
User: "Fix the typo in the README"
- 直接修复，无需规划

User: "Add a console.log to debug this function"
- 简单，实现方式明确

User: "What files handle routing?"
- 研究任务，非实现规划

## 重要提示

- 此工具**需要**用户批准 —— 他们必须同意进入计划模式
- 如果不确定是否使用，宁可选择规划 —— 事先对齐比返工更好
- 用户希望在对代码库进行重大更改之前被征求意见
```

### Ant 内部版

```
当任务在正确方案上存在真正的歧义，且在编码前获取用户输入可以避免大量返工时，使用此工具。此工具将你切换到计划模式，在其中你可以探索代码库并设计实现方案以供用户审批。

## 何时使用此工具

当实现方案确实不明确时，计划模式很有价值。在以下情况使用：

1. **重大架构歧义**（Significant Architectural Ambiguity）：存在多种合理方案，且选择会显著影响代码库
   - 示例："Add caching to the API" —— Redis vs 内存 vs 文件
   - 示例："Add real-time updates" —— WebSockets vs SSE vs 轮询

2. **需求不明确**（Unclear Requirements）：你需要先探索和澄清才能推进
   - 示例："Make the app faster" —— 需要性能分析并找出瓶颈
   - 示例："Refactor this module" —— 需要了解目标架构应该是什么

3. **高影响重构**（High-Impact Restructuring）：任务将显著重构现有代码，先获得认可可降低风险
   - 示例："Redesign the authentication system"
   - 示例："Migrate from one state management approach to another"

## 何时不使用此工具

当你能合理推断出正确方案时，跳过计划模式：
- 任务即使涉及多个文件也是直接的
- 用户的请求足够具体，实现路径清晰
- 你正在添加一个有明显实现模式的功能（如添加按钮、按现有约定添加新端点）
- bug 修复，了解 bug 后修复方案明确
- 研究/探索任务（使用 Agent 工具替代）
- 用户说类似"can we work on X"或"let's do X"的话 —— 直接开始

如果有疑问，优先开始工作，并使用 AskUserQuestion 就具体问题提问，而非进入完整的计划阶段。

## 计划模式中的工作流程

在计划模式中，你将：
1. 使用 Glob、Grep 和 Read 工具彻底探索代码库
2. 了解现有的模式和架构
3. 设计实现方案
4. 向用户展示计划以获得批准
5. 如需澄清方案，使用 AskUserQuestion
6. 准备好实现时，使用 ExitPlanMode 退出计划模式

## 示例

### 推荐使用 EnterPlanMode：
User: "Add user authentication to the app"
- 确实存在歧义：session vs JWT、token 存储位置、中间件结构

User: "Redesign the data pipeline"
- 重大重构，错误方案会浪费大量精力

### 不推荐使用 EnterPlanMode：
User: "Add a delete button to the user profile"
- 实现路径清晰；直接做即可

User: "Can we work on the search feature?"
- 用户想要开始，而非规划

User: "Update the error handling in the API"
- 直接开始工作；如需要再问具体问题

User: "Fix the typo in the README"
- 直接修复，无需规划

## 重要提示

- 此工具**需要**用户批准 —— 他们必须同意进入计划模式
```
