# TaskCreateTool 工具提示词

## 源文件路径

`src/tools/TaskCreateTool/prompt.ts`

## 用途

定义 TaskCreate（任务创建）工具的系统提示词，指导模型如何在任务列表中创建新任务。支持创建结构化任务以跟踪编码会话的进度。

## 原始英文提示词

```
Use this tool to create a structured task list for your current coding session. This helps you track progress, organize complex tasks, and demonstrate thoroughness to the user.
It also helps the user understand the progress of the task and overall progress of their requests.

## When to Use This Tool

Use this tool proactively in these scenarios:

- Complex multi-step tasks - When a task requires 3 or more distinct steps or actions
- Non-trivial and complex tasks - Tasks that require careful planning or multiple operations
- Plan mode - When using plan mode, create a task list to track the work
- User explicitly requests todo list - When the user directly asks you to use the todo list
- User provides multiple tasks - When users provide a list of things to be done (numbered or comma-separated)
- After receiving new instructions - Immediately capture user requirements as tasks
- When you start working on a task - Mark it as in_progress BEFORE beginning work
- After completing a task - Mark it as completed and add any new follow-up tasks discovered during implementation

## When NOT to Use This Tool

Skip using this tool when:
- There is only a single, straightforward task
- The task is trivial and tracking it provides no organizational benefit
- The task can be completed in less than 3 trivial steps
- The task is purely conversational or informational

NOTE that you should not use this tool if there is only one trivial task to do. In this case you are better off just doing the task directly.

## Task Fields

- **subject**: A brief, actionable title in imperative form (e.g., "Fix authentication bug in login flow")
- **description**: What needs to be done
- **activeForm** (optional): Present continuous form shown in the spinner when the task is in_progress (e.g., "Fixing authentication bug"). If omitted, the spinner shows the subject instead.

All tasks are created with status `pending`.

## Tips

- Create tasks with clear, specific subjects that describe the outcome
- After creating tasks, use TaskUpdate to set up dependencies (blocks/blockedBy) if needed
- Include enough detail in the description for another agent to understand and complete the task
- New tasks are created with status 'pending' and no owner - use TaskUpdate with the `owner` parameter to assign them
- Check TaskList first to avoid creating duplicate tasks
```

> 注：最后三条 Tips 仅在 Agent Swarms（多代理协作）功能启用时包含。

## 中文翻译

```
使用此工具为当前编码会话创建结构化任务列表。这能帮助你跟踪进度、组织复杂任务，并向用户展示你的全面性。它也能帮助用户理解任务进度和他们请求的总体进展。

## 何时使用此工具

在以下场景中主动使用此工具：

- 复杂的多步骤任务——当一个任务需要 3 个以上不同的步骤或操作时
- 非平凡且复杂的任务——需要仔细规划或多个操作的任务
- 计划模式（plan mode）——使用计划模式时，创建任务列表来跟踪工作
- 用户明确要求使用 todo 列表——当用户直接要求你使用 todo 列表时
- 用户提供多个任务——当用户提供了待完成事项列表（编号或逗号分隔）时
- 收到新指令后——立即将用户需求捕获为任务
- 开始执行任务时——在开始工作之前先将其标记为 in_progress
- 完成任务后——将其标记为 completed，并添加在实现过程中发现的任何后续任务

## 何时不使用此工具

在以下情况下跳过此工具：
- 只有一个简单直接的任务
- 任务很平凡，跟踪它没有组织上的益处
- 任务可以在少于 3 个简单步骤内完成
- 任务纯粹是对话或信息性质的

注意：如果只有一个平凡任务要做，不要使用此工具。在这种情况下，你最好直接完成它。

## 任务字段

- **subject**：简短的、可操作的祈使句标题（例如 "Fix authentication bug in login flow"）
- **description**：需要完成什么
- **activeForm**（可选）：当任务处于 in_progress 状态时，spinner 中显示的现在进行时形式（例如 "Fixing authentication bug"）。如果省略，spinner 显示 subject。

所有任务创建时状态为 `pending`。

## 技巧

- 创建具有清晰、具体 subject 的任务，描述期望的结果
- 创建任务后，如需设置依赖关系（blocks/blockedBy），使用 TaskUpdate
- 在 description 中包含足够的细节，使其他 agent 能够理解和完成任务
- 新任务以 'pending' 状态创建且没有 owner——使用 TaskUpdate 的 `owner` 参数来分配
- 先检查 TaskList 以避免创建重复任务
```

## 工具描述

`Create a new task in the task list`

该工具通过 `getPrompt()` 函数动态生成，会根据 `isAgentSwarmsEnabled()` 状态动态调整提示词内容。
