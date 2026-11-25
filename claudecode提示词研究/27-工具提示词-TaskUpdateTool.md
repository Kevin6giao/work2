# TaskUpdateTool 工具提示词

## 源文件路径

`src/tools/TaskUpdateTool/prompt.ts`

## 用途

定义 TaskUpdate（任务更新）工具的系统提示词，指导模型如何更新任务列表中的任务状态、详情、依赖关系等。支持标记完成、删除任务、修改所有字段。

## 原始英文提示词

```
Use this tool to update a task in the task list.

## When to Use This Tool

**Mark tasks as resolved:**
- When you have completed the work described in a task
- When a task is no longer needed or has been superseded
- IMPORTANT: Always mark your assigned tasks as resolved when you finish them
- After resolving, call TaskList to find your next task

- ONLY mark a task as completed when you have FULLY accomplished it
- If you encounter errors, blockers, or cannot finish, keep the task as in_progress
- When blocked, create a new task describing what needs to be resolved
- Never mark a task as completed if:
  - Tests are failing
  - Implementation is partial
  - You encountered unresolved errors
  - You couldn't find necessary files or dependencies

**Delete tasks:**
- When a task is no longer relevant or was created in error
- Setting status to `deleted` permanently removes the task

**Update task details:**
- When requirements change or become clearer
- When establishing dependencies between tasks

## Fields You Can Update

- **status**: The task status (see Status Workflow below)
- **subject**: Change the task title (imperative form, e.g., "Run tests")
- **description**: Change the task description
- **activeForm**: Present continuous form shown in spinner when in_progress (e.g., "Running tests")
- **owner**: Change the task owner (agent name)
- **metadata**: Merge metadata keys into the task (set a key to null to delete it)
- **addBlocks**: Mark tasks that cannot start until this one completes
- **addBlockedBy**: Mark tasks that must complete before this one can start

## Status Workflow

Status progresses: `pending` → `in_progress` → `completed`

Use `deleted` to permanently remove a task.

## Staleness

Make sure to read a task's latest state using `TaskGet` before updating it.

## Examples

Mark task as in progress when starting work:
```json
{"taskId": "1", "status": "in_progress"}
```

Mark task as completed after finishing work:
```json
{"taskId": "1", "status": "completed"}
```

Delete a task:
```json
{"taskId": "1", "status": "deleted"}
```

Claim a task by setting owner:
```json
{"taskId": "1", "owner": "my-name"}
```

Set up task dependencies:
```json
{"taskId": "2", "addBlockedBy": ["1"]}
```
```

## 中文翻译

```
使用此工具更新任务列表中的一个任务。

## 何时使用此工具

**将任务标记为已完成（resolved）：**
- 当你完成了任务描述的工作时
- 当任务不再需要或已被替代时
- 重要：完成分配给你的任务后，务必将其标记为已解决
- 解决后，调用 TaskList 查找你的下一个任务

- 只有在你完全完成任务时才将其标记为 completed
- 如果遇到错误、阻塞或无法完成，保持任务为 in_progress
- 被阻塞时，创建一个新任务描述需要解决的问题
- 以下情况不要将任务标记为完成：
  - 测试失败
  - 实现不完整
  - 遇到未解决的错误
  - 找不到必要的文件或依赖

**删除任务：**
- 当任务不再相关或创建错误时
- 将 status 设置为 `deleted` 可永久移除任务

**更新任务详情：**
- 当需求变更或变得更清晰时
- 当建立任务之间的依赖关系时

## 你可以更新的字段

- **status**：任务状态（见下方状态流转）
- **subject**：修改任务标题（祈使句形式，如 "Run tests"）
- **description**：修改任务描述
- **activeForm**：in_progress 时 spinner 中显示的现在进行时形式（如 "Running tests"）
- **owner**：修改任务负责人（agent 名称）
- **metadata**：将 metadata 键合并到任务中（将键设为 null 可删除）
- **addBlocks**：标记在此任务完成之前不能开始的任务
- **addBlockedBy**：标记在此任务可以开始之前必须完成的任务

## 状态流转

状态推进：`pending` → `in_progress` → `completed`

使用 `deleted` 永久删除任务。

## 过期问题（Staleness）

更新任务之前，务必使用 `TaskGet` 读取任务的最新状态。

## 示例

开始工作时将任务标记为进行中：
```json
{"taskId": "1", "status": "in_progress"}
```

完成工作后将任务标记为已完成：
```json
{"taskId": "1", "status": "completed"}
```

删除一个任务：
```json
{"taskId": "1", "status": "deleted"}
```

通过设置 owner 认领任务：
```json
{"taskId": "1", "owner": "my-name"}
```

设置任务依赖关系：
```json
{"taskId": "2", "addBlockedBy": ["1"]}
```
```

## 工具描述

`Update a task in the task list`
