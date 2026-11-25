# TaskListTool 工具提示词

## 源文件路径

`src/tools/TaskListTool/prompt.ts`

## 用途

定义 TaskList（任务列表）工具的系统提示词，指导模型如何列出和查看所有任务。帮助模型了解可用工作、整体进度和被阻塞的任务。

## 原始英文提示词

```
Use this tool to list all tasks in the task list.

## When to Use This Tool

- To see what tasks are available to work on (status: 'pending', no owner, not blocked)
- To check overall progress on the project
- To find tasks that are blocked and need dependencies resolved
- Before assigning tasks to teammates, to see what's available
- After completing a task, to check for newly unblocked work or claim the next available task
- **Prefer working on tasks in ID order** (lowest ID first) when multiple tasks are available, as earlier tasks often set up context for later ones

## Output

Returns a summary of each task:
- **id**: Task identifier (use with TaskGet, TaskUpdate)
- **subject**: Brief description of the task
- **status**: 'pending', 'in_progress', or 'completed'
- **owner**: Agent ID if assigned, empty if available
- **blockedBy**: List of open task IDs that must be resolved first (tasks with blockedBy cannot be claimed until dependencies resolve)

Use TaskGet with a specific task ID to view full details including description and comments.

## Teammate Workflow

When working as a teammate:
1. After completing your current task, call TaskList to find available work
2. Look for tasks with status 'pending', no owner, and empty blockedBy
3. **Prefer tasks in ID order** (lowest ID first) when multiple tasks are available, as earlier tasks often set up context for later ones
4. Claim an available task using TaskUpdate (set `owner` to your name), or wait for leader assignment
5. If blocked, focus on unblocking tasks or notify the team lead
```

> 注：`Teammate Workflow` 部分仅在 Agent Swarms 功能启用时包含。

## 中文翻译

```
使用此工具列出任务列表中的所有任务。

## 何时使用此工具

- 查看有哪些可用的任务（status 为 'pending'，无 owner，未被阻塞）
- 检查项目的总体进度
- 查找被阻塞且需要解决依赖的任务
- 在给团队成员分配任务之前，查看可用的任务
- 完成一个任务后，检查是否有新解除阻塞的工作，或认领下一个可用任务
- **优先按 ID 顺序处理任务**（最低 ID 优先），因为较早的任务通常为后续任务建立上下文

## 输出

返回每个任务的摘要：
- **id**：任务标识符（配合 TaskGet、TaskUpdate 使用）
- **subject**：任务的简要描述
- **status**：'pending'、'in_progress' 或 'completed'
- **owner**：如果已分配则显示 agent ID，如果可用则为空
- **blockedBy**：必须先解决的开放任务 ID 列表（有 blockedBy 的任务在依赖解决之前不能被认领）

使用 TaskGet 配合特定任务 ID 可以查看完整详情，包括描述和评论。

## 团队成员工作流（Teammate Workflow）

作为团队成员工作时：
1. 完成当前任务后，调用 TaskList 查找可用工作
2. 查找 status 为 'pending'、无 owner 且 blockedBy 为空的任务
3. **优先按 ID 顺序处理任务**（最低 ID 优先），因为较早的任务通常为后续任务建立上下文
4. 使用 TaskUpdate 认领可用任务（将 `owner` 设为你的名称），或等待 leader 分配
5. 如果被阻塞，专注于解除阻塞的任务或通知 team lead
```

## 工具描述

`List all tasks in the task list`

该工具通过 `getPrompt()` 函数动态生成，会根据 `isAgentSwarmsEnabled()` 状态动态添加团队协作工作流部分。
