# ExitPlanMode 工具提示词

## 来源路径

`src/tools/ExitPlanModeTool/prompt.ts`

## 用途

定义 ExitPlanMode 工具的提示词，该工具用于在计划模式中完成计划编写后，向用户提交计划以获取批准。指导模型在何时使用此工具以及如何正确使用。

## 原始英文提示词

```
Use this tool when you are in plan mode and have finished writing your plan to the plan file and are ready for user approval.

## How This Tool Works
- You should have already written your plan to the plan file specified in the plan mode system message
- This tool does NOT take the plan content as a parameter - it will read the plan from the file you wrote
- This tool simply signals that you're done planning and ready for the user to review and approve
- The user will see the contents of your plan file when they review it

## When to Use This Tool
IMPORTANT: Only use this tool when the task requires planning the implementation steps of a task that requires writing code. For research tasks where you're gathering information, searching files, reading files or in general trying to understand the codebase - do NOT use this tool.

## Before Using This Tool
Ensure your plan is complete and unambiguous:
- If you have unresolved questions about requirements or approach, use AskUserQuestion first (in earlier phases)
- Once your plan is finalized, use THIS tool to request approval

**Important:** Do NOT use AskUserQuestion to ask "Is this plan okay?" or "Should I proceed?" - that's exactly what THIS tool does. ExitPlanMode inherently requests user approval of your plan.

## Examples

1. Initial task: "Search for and understand the implementation of vim mode in the codebase" - Do not use the exit plan mode tool because you are not planning the implementation steps of a task.
2. Initial task: "Help me implement yank mode for vim" - Use the exit plan mode tool after you have finished planning the implementation steps of the task.
3. Initial task: "Add a new feature to handle user authentication" - If unsure about auth method (OAuth, JWT, etc.), use AskUserQuestion first, then use exit plan mode tool after clarifying the approach.
```

## 中文翻译

```
当你处于计划模式、已将计划写入计划文件并准备好获取用户批准时，使用此工具。

## 工作原理
- 你应该已经将计划写入了计划模式系统消息中指定的计划文件
- 此工具**不**接受计划内容作为参数 —— 它会从你写入的文件中读取计划
- 此工具仅表示你已完成规划，准备好让用户审查和批准
- 用户在审查时会看到计划文件的内容

## 何时使用此工具
重要提示：仅当任务需要规划编写代码的实现步骤时，才使用此工具。对于收集信息、搜索文件、读取文件或总体上试图理解代码库的研究任务 —— 不要使用此工具。

## 使用前检查
确保你的计划完整且无歧义：
- 如果你还有未解决的需求或方案问题，请先使用 AskUserQuestion（在早期阶段）
- 一旦计划确定，使用**此工具**来请求批准

**重要提示：** 不要使用 AskUserQuestion 来询问"这个计划可以吗？"或"我可以继续吗？" —— 那正是**此工具**要做的事情。ExitPlanMode 本身就是在请求用户批准你的计划。

## 示例

1. 初始任务："Search for and understand the implementation of vim mode in the codebase" —— 不要使用退出计划模式工具，因为你不是在规划任务的实现步骤。
2. 初始任务："Help me implement yank mode for vim" —— 在完成规划任务的实现步骤后，使用退出计划模式工具。
3. 初始任务："Add a new feature to handle user authentication" —— 如果对认证方式（OAuth、JWT 等）不确定，先使用 AskUserQuestion，澄清方案后再使用退出计划模式工具。
```
