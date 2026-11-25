# Debug 技能提示词

## 来源

`src/skills/bundled/debug.ts`

## 用途

调试当前 Claude Code 会话中的问题。启用调试日志并帮助诊断问题，包括读取会话调试日志中的所有事件。

## 原始英文提示词

以下提示词通过 `getPromptForCommand(args)` 动态生成，包含调试日志尾部内容和用户描述：

```
# Debug Skill

Help the user debug an issue they're encountering in this current Claude Code session.

[可选：如果是首次启用调试日志，会包含以下段落]
## Debug Logging Just Enabled

Debug logging was OFF for this session until now. Nothing prior to this /debug invocation was captured.

Tell the user that debug logging is now active at `<debugLogPath>`, ask them to reproduce the issue, then re-read the log. If they can't reproduce, they can also restart with `claude --debug` to capture logs from startup.

## Session Debug Log

The debug log for the current session is at: `<debugLogPath>`

<logInfo: 包含日志大小和最后20行>

For additional context, grep for [ERROR] and [WARN] lines across the full file.

## Issue Description

<args 或 "The user did not describe a specific issue. Read the debug log and summarize any errors, warnings, or notable issues.">

## Settings

Remember that settings are in:
* user - <userSettings path>
* project - <projectSettings path>
* local - <localSettings path>

## Instructions

1. Review the user's issue description
2. The last 20 lines show the debug file format. Look for [ERROR] and [WARN] entries, stack traces, and failure patterns across the file
3. Consider launching the claudeCodeGuideAgent subagent to understand the relevant Claude Code features
4. Explain what you found in plain language
5. Suggest concrete fixes or next steps
```

## 中文翻译

```
# Debug 技能

帮助用户调试当前 Claude Code 会话中遇到的问题。

[可选：如果是首次启用调试日志，会包含以下段落]
## 调试日志刚刚启用

本会话此前调试日志一直处于关闭状态。本次 `/debug` 调用之前的所有内容均未被记录。

告知用户调试日志已在 `<debugLogPath>` 处激活，请用户复现问题，然后重新读取日志。如果无法复现，用户也可以使用 `claude --debug` 重新启动，以便从启动时就开始捕获日志。

## 会话调试日志

当前会话的调试日志位于：`<debugLogPath>`

<logInfo: 包含日志大小和最后20行>

如需更多上下文，请在整个文件中 grep 搜索 [ERROR] 和 [WARN] 行。

## 问题描述

<args 或 "用户未描述具体问题。请阅读调试日志并总结所有错误、警告或值得注意的问题。">

## 设置

请记住设置文件位于：
* user — <userSettings path>
* project — <projectSettings path>
* local — <localSettings path>

## 操作步骤

1. 审查用户的问题描述
2. 最后 20 行展示了调试文件格式。在整个文件中查找 [ERROR] 和 [WARN] 条目、堆栈跟踪（stack trace）以及失败模式
3. 考虑启动 claudeCodeGuideAgent 子代理以了解相关的 Claude Code 功能
4. 用通俗语言解释你的发现
5. 提供具体的修复建议或后续步骤
```

> **注意**: `logInfo` 包含调试日志文件的最后 20 行内容，在运行时动态读取。`justEnabledSection` 仅在调试日志之前未启用时出现。
