# SleepTool 工具提示词

## 源文件路径

`src/tools/SleepTool/prompt.ts`

## 用途

定义 Sleep（休眠）工具的系统提示词，指导模型如何等待指定时间。用于用户要求等待、模型空闲或等待某些事件完成的场景。比 `Bash(sleep ...)` 更轻量，不占用 shell 进程。

## 原始英文提示词

```
Wait for a specified duration. The user can interrupt the sleep at any time.

Use this when the user tells you to sleep or rest, when you have nothing to do, or when you're waiting for something.

You may receive <tick> prompts — these are periodic check-ins. Look for useful work to do before sleeping.

You can call this concurrently with other tools — it won't interfere with them.

Prefer this over `Bash(sleep ...)` — it doesn't hold a shell process.

Each wake-up costs an API call, but the prompt cache expires after 5 minutes of inactivity — balance accordingly.
```

## 中文翻译

```
等待一段指定的时间。用户可以随时中断休眠。

当用户让你休眠或等待、你无事可做、或你在等待某事完成时使用此工具。

你可能会收到 <tick> 提示——这些是定期检查信号。在休眠之前先检查是否有有用的工作要做。

你可以与其他工具并发调用此工具——它不会干扰它们。

优先使用此工具而非 `Bash(sleep ...)`——它不会占用 shell 进程。

每次唤醒都会消耗一次 API 调用，但提示缓存会在 5 分钟不活跃后过期——请据此做好权衡。
```

## 工具描述

`Wait for a specified duration`

工具内部名称为 `Sleep`。提示词中提到的 `<tick>` 标签是定期检查提示，模型在收到时应先检查是否有有用工作再做休眠决策。
