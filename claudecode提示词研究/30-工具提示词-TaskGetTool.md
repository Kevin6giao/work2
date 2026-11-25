# TaskGetTool 工具提示词

## 源文件路径

`src/tools/TaskGetTool/prompt.ts`

## 用途

定义 TaskGet（任务获取）工具的系统提示词，指导模型如何通过 ID 获取单个任务的完整详细信息，包括描述、状态、依赖关系等。

## 原始英文提示词

```
Use this tool to retrieve a task by its ID from the task list.

## When to Use This Tool

- When you need the full description and context before starting work on a task
- To understand task dependencies (what it blocks, what blocks it)
- After being assigned a task, to get complete requirements

## Output

Returns full task details:
- **subject**: Task title
- **description**: Detailed requirements and context
- **status**: 'pending', 'in_progress', or 'completed'
- **blocks**: Tasks waiting on this one to complete
- **blockedBy**: Tasks that must complete before this one can start

## Tips

- After fetching a task, verify its blockedBy list is empty before beginning work.
- Use TaskList to see all tasks in summary form.
```

## 中文翻译

```
使用此工具通过 ID 从任务列表中获取一个任务。

## 何时使用此工具

- 在开始处理任务之前，需要完整描述和上下文时
- 了解任务依赖关系（它阻塞了什么，什么阻塞了它）
- 被分配任务后，获取完整的需求信息

## 输出

返回完整的任务详情：
- **subject**：任务标题
- **description**：详细的需求和上下文
- **status**：'pending'、'in_progress' 或 'completed'
- **blocks**：等待此任务完成的后续任务
- **blockedBy**：在此任务开始之前必须完成的任务

## 技巧

- 获取任务后，在开始工作之前验证其 blockedBy 列表为空。
- 使用 TaskList 以摘要形式查看所有任务。
```

## 工具描述

`Get a task by ID from the task list`
