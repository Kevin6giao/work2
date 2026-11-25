# SkillTool 工具提示词

## 源文件路径

`src/tools/SkillTool/prompt.ts`

## 用途

定义 Skill（技能/斜杠命令）工具的系统提示词，指导模型如何在主对话中执行技能。技能提供了专门的能力和领域知识，当用户提到斜杠命令（如 `/commit`、`/review-pr`）时触发。

## 原始英文提示词

```
Execute a skill within the main conversation

When users ask you to perform tasks, check if any of the available skills match. Skills provide specialized capabilities and domain knowledge.

When users reference a "slash command" or "/<something>" (e.g., "/commit", "/review-pr"), they are referring to a skill. Use this tool to invoke it.

How to invoke:
- Use this tool with the skill name and optional arguments
- Examples:
  - `skill: "pdf"` - invoke the pdf skill
  - `skill: "commit", args: "-m 'Fix bug'"` - invoke with arguments
  - `skill: "review-pr", args: "123"` - invoke with arguments
  - `skill: "ms-office-suite:pdf"` - invoke using fully qualified name

Important:
- Available skills are listed in system-reminder messages in the conversation
- When a skill matches the user's request, this is a BLOCKING REQUIREMENT: invoke the relevant Skill tool BEFORE generating any other response about the task
- NEVER mention a skill without actually calling this tool
- Do not invoke a skill that is already running
- Do not use this tool for built-in CLI commands (like /help, /clear, etc.)
- If you see a <command-name> tag in the current conversation turn, the skill has ALREADY been loaded - follow the instructions directly instead of calling this tool again
```

## 中文翻译

```
在主对话中执行一个技能（skill）

当用户要求你执行任务时，检查是否有匹配的可用技能。技能提供专门的能力和领域知识。

当用户引用"slash command"（斜杠命令）或"/<something>"（例如 "/commit"、"/review-pr"）时，他们指的是一个技能。使用此工具来调用它。

如何调用：
- 使用此工具时需要提供技能名称和可选参数
- 示例：
  - `skill: "pdf"` — 调用 pdf 技能
  - `skill: "commit", args: "-m 'Fix bug'"` — 带参数调用
  - `skill: "review-pr", args: "123"` — 带参数调用
  - `skill: "ms-office-suite:pdf"` — 使用完全限定名称调用

重要规则：
- 可用技能在对话中的 system-reminder 消息里列出
- 当技能匹配用户的请求时，这是一个阻塞性要求（BLOCKING REQUIREMENT）：在生成任何其他关于该任务的响应之前，必须先调用相关的 Skill 工具
- 绝不要在未实际调用此工具的情况下提及某个技能
- 不要调用已经在运行的技能
- 不要将此工具用于内置 CLI 命令（如 /help、/clear 等）
- 如果在当前对话轮次中看到 <command-name> 标签，说明该技能已经被加载——直接按照指令执行，不要再次调用此工具
```

## 工具描述

该工具通过 `getPrompt()` 函数动态生成，提示词指导模型识别用户请求并匹配可用技能，在匹配时强制要求先调用工具再生成其他响应。
