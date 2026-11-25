# TaskStopTool 工具提示词

## 源文件路径

`src/tools/TaskStopTool/prompt.ts`

## 用途

定义 TaskStop（任务停止）工具的系统提示词，指导模型如何停止正在运行的后台任务。

## 原始英文提示词

```
- Stops a running background task by its ID
- Takes a task_id parameter identifying the task to stop
- Returns a success or failure status
- Use this tool when you need to terminate a long-running task
```

## 中文翻译

```
- 通过 ID 停止一个正在运行的后台任务
- 接受一个 task_id 参数来标识要停止的任务
- 返回成功或失败状态
- 当你需要终止一个长时间运行的任务时使用此工具
```

## 工具描述

此工具较为简洁，主要用于终止长时间运行的后台任务，通过任务 ID 来指定要停止的任务，返回成功或失败状态。
