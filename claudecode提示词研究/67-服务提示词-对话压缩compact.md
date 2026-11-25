# 对话压缩（Compact）提示词

> **来源路径**: `src/services/compact/prompt.ts`
>
> **用途**: 当对话上下文即将耗尽时，将整个或部分对话历史压缩为结构化摘要，以便后续会话能够无缝继续开发工作。包含完整压缩、部分压缩（从头/从尾部）三种模式。

---

## NO_TOOLS_PREAMBLE（禁止工具调用前缀）

```
CRITICAL: Respond with TEXT ONLY. Do NOT call any tools.

- Do NOT use Read, Bash, Grep, Glob, Edit, Write, or ANY other tool.
- You already have all the context you need in the conversation above.
- Tool calls will be REJECTED and will waste your only turn — you will fail the task.
- Your entire response must be plain text: an <analysis> block followed by a <summary> block.
```

## 中文翻译

```
关键要求：仅以纯文本回复。禁止调用任何工具。

- 禁止使用 Read、Bash、Grep、Glob、Edit、Write 或任何其他工具。
- 你已经拥有上方对话中的所有必要上下文。
- 工具调用将被拒绝，并且会浪费你唯一的一次回复机会——你将无法完成任务。
- 你的完整回复必须是纯文本：一个 <analysis> 块后跟一个 <summary> 块。
```

## NO_TOOLS_TRAILER（禁止工具调用后缀）

```
REMINDER: Do NOT call any tools. Respond with plain text only — an <analysis> block followed by a <summary> block. Tool calls will be rejected and you will fail the task.
```

## 中文翻译

```
提醒：禁止调用任何工具。仅以纯文本回复——一个 <analysis> 块后跟一个 <summary> 块。工具调用将被拒绝，你将无法完成任务。
```

---

## BASE_COMPACT_PROMPT（完整对话压缩提示词）

```
Your task is to create a detailed summary of the conversation so far, paying close attention to the user's explicit requests and your previous actions.
This summary should be thorough in capturing technical details, code patterns, and architectural decisions that would be essential for continuing development work without losing context.

[DETAILED_ANALYSIS_INSTRUCTION_BASE]

Your summary should include the following sections:

1. Primary Request and Intent: Capture all of the user's explicit requests and intents in detail
2. Key Technical Concepts: List all important technical concepts, technologies, and frameworks discussed.
3. Files and Code Sections: Enumerate specific files and code sections examined, modified, or created. Pay special attention to the most recent messages and include full code snippets where applicable and include a summary of why this file read or edit is important.
4. Errors and fixes: List all errors that you ran into, and how you fixed them. Pay special attention to specific user feedback that you received, especially if the user told you to do something differently.
5. Problem Solving: Document problems solved and any ongoing troubleshooting efforts.
6. All user messages: List ALL user messages that are not tool results. These are critical for understanding the users' feedback and changing intent.
7. Pending Tasks: Outline any pending tasks that you have explicitly been asked to work on.
8. Current Work: Describe in detail precisely what was being worked on immediately before this summary request, paying special attention to the most recent messages from both user and assistant. Include file names and code snippets where applicable.
9. Optional Next Step: List the next step that you will take that is related to the most recent work you were doing. IMPORTANT: ensure that this step is DIRECTLY in line with the user's most recent explicit requests, and the task you were working on immediately before this summary request. If your last task was concluded, then only list next steps if they are explicitly in line with the users request. Do not start on tangential requests or really old requests that were already completed without confirming with the user first.
                        If there is a next step, include direct quotes from the most recent conversation showing exactly what task you were working on and where you left off. This should be verbatim to ensure there's no drift in task interpretation.
```

## 中文翻译

```
你的任务是创建迄今为止对话的详细摘要，密切关注用户的明确请求和你之前的操作。
此摘要应全面捕捉技术细节、代码模式和架构决策，这些对于在不丢失上下文的情况下继续开发工作至关重要。

[DETAILED_ANALYSIS_INSTRUCTION_BASE]

你的摘要应包含以下部分：

1. 主要请求和意图（Primary Request and Intent）：详细记录用户的所有明确请求和意图
2. 关键技术概念（Key Technical Concepts）：列出讨论过的所有重要技术概念、技术和框架
3. 文件和代码段（Files and Code Sections）：列举检查、修改或创建的具体文件和代码段。特别关注最近的消息，在适用时包含完整代码片段，并说明为什么读取或编辑该文件很重要
4. 错误和修复（Errors and fixes）：列出遇到的所有错误以及修复方法。特别关注收到的具体用户反馈，尤其是用户要求以不同方式操作的情况
5. 问题解决（Problem Solving）：记录已解决的问题和正在进行的排查工作
6. 所有用户消息（All user messages）：列出所有非工具结果的用户消息。这些对于理解用户的反馈和变化的意图至关重要
7. 待处理任务（Pending Tasks）：概述你被明确要求处理的所有待办任务
8. 当前工作（Current Work）：详细描述在请求摘要之前正在进行的工作，特别关注用户和助手双方最近的消息。在适用时包含文件名和代码片段
9. 可选的下一步（Optional Next Step）：列出与你最近工作相关的下一步操作。重要：确保此步骤与用户最近的明确请求以及你在摘要请求之前正在处理的任务直接一致。如果你的最后任务已结束，仅在明确符合用户请求时列出下一步。不要在未与用户确认的情况下启动无关请求或已完成的旧请求。
                        如果有下一步，请包含最近对话中的直接引用，准确展示你正在处理的任务以及中断的位置。引用应为原文，以确保任务理解不发生偏差
```

### 摘要输出模板结构

```xml
<example>
<analysis>
[Your thought process, ensuring all points are covered thoroughly and accurately]
</analysis>

<summary>
1. Primary Request and Intent:
   [Detailed description]

2. Key Technical Concepts:
   - [Concept 1]
   - [Concept 2]
   - [...]

3. Files and Code Sections:
   - [File Name 1]
      - [Summary of why this file is important]
      - [Summary of the changes made to this file, if any]
      - [Important Code Snippet]
   - [File Name 2]
      - [Important Code Snippet]
   - [...]

4. Errors and fixes:
    - [Detailed description of error 1]:
      - [How you fixed the error]
      - [User feedback on the error if any]
    - [...]

5. Problem Solving:
   [Description of solved problems and ongoing troubleshooting]

6. All user messages:
    - [Detailed non tool use user message]
    - [...]

7. Pending Tasks:
    - [Task 1]
    - [Task 2]
    - [...]

8. Current Work:
   [Precise description of current work]

9. Optional Next Step:
   [Optional Next step to take]

</summary>
</example>
```

### 摘要输出模板结构（中文版）

```xml
<example>
<analysis>
[你的思考过程，确保所有要点都被全面且准确地覆盖]
</analysis>

<summary>
1. Primary Request and Intent（主要请求和意图）：
   [详细描述]

2. Key Technical Concepts（关键技术概念）：
   - [概念 1]
   - [概念 2]
   - [...]

3. Files and Code Sections（文件和代码段）：
   - [文件名 1]
      - [此文件为何重要]
      - [对此文件所做的更改摘要（如有）]
      - [重要代码片段]
   - [文件名 2]
      - [重要代码片段]
   - [...]

4. Errors and fixes（错误和修复）：
    - [错误 1 的详细描述]：
      - [如何修复的错误]
      - [用户对错误的反馈（如有）]
    - [...]

5. Problem Solving（问题解决）：
   [已解决问题和正在排查工作的描述]

6. All user messages（所有用户消息）：
    - [详细的非工具调用用户消息]
    - [...]

7. Pending Tasks（待处理任务）：
    - [任务 1]
    - [任务 2]
    - [...]

8. Current Work（当前工作）：
   [当前工作的精确描述]

9. Optional Next Step（可选的下一步）：
   [可选的下一步操作]

</summary>
</example>
```

### 自定义压缩指令示例

```
## Compact Instructions
When summarizing the conversation focus on typescript code changes and also remember the mistakes you made and how you fixed them.
```

## 中文翻译

```
## Compact 压缩指令
总结对话时聚焦于 TypeScript 代码变更，同时记住你犯过的错误以及如何修复的。
```

```
# Summary instructions
When you are using compact - please focus on test output and code changes. Include file reads verbatim.
```

## 中文翻译

```
# Summary 摘要指令
使用 compact 时——请聚焦于测试输出和代码变更。文件读取内容请逐字包含。
```

---

## PARTIAL_COMPACT_PROMPT（部分压缩 — 从某点之后的最近消息）

```
Your task is to create a detailed summary of the RECENT portion of the conversation — the messages that follow earlier retained context. The earlier messages are being kept intact and do NOT need to be summarized. Focus your summary on what was discussed, learned, and accomplished in the recent messages only.

[DETAILED_ANALYSIS_INSTRUCTION_PARTIAL]

Your summary should include the following sections:

1. Primary Request and Intent: Capture the user's explicit requests and intents from the recent messages
2. Key Technical Concepts: List important technical concepts, technologies, and frameworks discussed recently.
3. Files and Code Sections: Enumerate specific files and code sections examined, modified, or created. Include full code snippets where applicable and include a summary of why this file read or edit is important.
4. Errors and fixes: List errors encountered and how they were fixed.
5. Problem Solving: Document problems solved and any ongoing troubleshooting efforts.
6. All user messages: List ALL user messages from the recent portion that are not tool results.
7. Pending Tasks: Outline any pending tasks from the recent messages.
8. Current Work: Describe precisely what was being worked on immediately before this summary request.
9. Optional Next Step: List the next step related to the most recent work. Include direct quotes from the most recent conversation.
```

## 中文翻译

```
你的任务是创建对话中最近部分的详细摘要——即紧跟在之前保留上下文之后的消息。之前的消息将保持不变，不需要被总结。你的摘要应仅聚焦于最近消息中讨论、学习和完成的内容。

[DETAILED_ANALYSIS_INSTRUCTION_PARTIAL]

你的摘要应包含以下部分：

1. 主要请求和意图（Primary Request and Intent）：捕捉最近消息中用户的明确请求和意图
2. 关键技术概念（Key Technical Concepts）：列出最近讨论的重要技术概念、技术和框架
3. 文件和代码段（Files and Code Sections）：列举检查、修改或创建的具体文件和代码段。在适用时包含完整代码片段，并说明为什么读取或编辑该文件很重要
4. 错误和修复（Errors and fixes）：列出遇到的错误及修复方法
5. 问题解决（Problem Solving）：记录已解决的问题和正在进行的排查工作
6. 所有用户消息（All user messages）：列出最近部分中所有非工具结果的用户消息
7. 待处理任务（Pending Tasks）：概述最近消息中的所有待办任务
8. 当前工作（Current Work）：精确描述在请求摘要之前正在进行的工作
9. 可选的下一步（Optional Next Step）：列出与最近工作相关的下一步操作。包含最近对话中的直接引用
```

### 部分压缩摘要输出模板

```xml
<example>
<analysis>
[Your thought process, ensuring all points are covered thoroughly and accurately]
</analysis>

<summary>
1. Primary Request and Intent:
   [Detailed description]

2. Key Technical Concepts:
   - [Concept 1]
   - [Concept 2]

3. Files and Code Sections:
   - [File Name 1]
      - [Summary of why this file is important]
      - [Important Code Snippet]

4. Errors and fixes:
    - [Error description]:
      - [How you fixed it]

5. Problem Solving:
   [Description]

6. All user messages:
    - [Detailed non tool use user message]

7. Pending Tasks:
    - [Task 1]

8. Current Work:
   [Precise description of current work]

9. Optional Next Step:
   [Optional Next step to take]

</summary>
</example>
```

### 部分压缩摘要输出模板（中文版）

```xml
<example>
<analysis>
[你的思考过程，确保所有要点都被全面且准确地覆盖]
</analysis>

<summary>
1. Primary Request and Intent（主要请求和意图）：
   [详细描述]

2. Key Technical Concepts（关键技术概念）：
   - [概念 1]
   - [概念 2]

3. Files and Code Sections（文件和代码段）：
   - [文件名 1]
      - [此文件为何重要]
      - [重要代码片段]

4. Errors and fixes（错误和修复）：
    - [错误描述]：
      - [如何修复]

5. Problem Solving（问题解决）：
   [描述]

6. All user messages（所有用户消息）：
    - [详细的非工具调用用户消息]

7. Pending Tasks（待处理任务）：
    - [任务 1]

8. Current Work（当前工作）：
   [当前工作的精确描述]

9. Optional Next Step（可选的下一步）：
   [可选的下一步操作]

</summary>
</example>
```

---

## PARTIAL_COMPACT_UP_TO_PROMPT（部分压缩 — 压缩到某点之前的消息）

```
Your task is to create a detailed summary of this conversation. This summary will be placed at the start of a continuing session; newer messages that build on this context will follow after your summary (you do not see them here). Summarize thoroughly so that someone reading only your summary and then the newer messages can fully understand what happened and continue the work.

[DETAILED_ANALYSIS_INSTRUCTION_BASE]

Your summary should include the following sections:

1. Primary Request and Intent: Capture the user's explicit requests and intents in detail
2. Key Technical Concepts: List important technical concepts, technologies, and frameworks discussed.
3. Files and Code Sections: Enumerate specific files and code sections examined, modified, or created. Include full code snippets where applicable and include a summary of why this file read or edit is important.
4. Errors and fixes: List errors encountered and how they were fixed.
5. Problem Solving: Document problems solved and any ongoing troubleshooting efforts.
6. All user messages: List ALL user messages that are not tool results.
7. Pending Tasks: Outline any pending tasks.
8. Work Completed: Describe what was accomplished by the end of this portion.
9. Context for Continuing Work: Summarize any context, decisions, or state that would be needed to understand and continue the work in subsequent messages.
```

## 中文翻译

```
你的任务是创建此对话的详细摘要。此摘要将被放置在延续会话的开头；基于此上下文构建的较新消息将跟随在摘要之后（你在此处看不到它们）。请全面总结，使得仅阅读摘要然后再阅读较新消息的人能完全理解发生了什么并继续工作。

[DETAILED_ANALYSIS_INSTRUCTION_BASE]

你的摘要应包含以下部分：

1. 主要请求和意图（Primary Request and Intent）：详细记录用户的明确请求和意图
2. 关键技术概念（Key Technical Concepts）：列出讨论过的重要技术概念、技术和框架
3. 文件和代码段（Files and Code Sections）：列举检查、修改或创建的具体文件和代码段。在适用时包含完整代码片段，并说明为什么读取或编辑该文件很重要
4. 错误和修复（Errors and fixes）：列出遇到的错误及修复方法
5. 问题解决（Problem Solving）：记录已解决的问题和正在进行的排查工作
6. 所有用户消息（All user messages）：列出所有非工具结果的用户消息
7. 待处理任务（Pending Tasks）：概述所有待办任务
8. 已完成工作（Work Completed）：描述到本部分结束时已完成的工作
9. 继续工作的上下文（Context for Continuing Work）：总结后续消息中理解和继续工作所需的任何上下文、决策或状态
```

### up_to 模式摘要输出模板

```xml
<example>
<analysis>
[Your thought process, ensuring all points are covered thoroughly and accurately]
</analysis>

<summary>
1. Primary Request and Intent:
   [Detailed description]

2. Key Technical Concepts:
   - [Concept 1]
   - [Concept 2]

3. Files and Code Sections:
   - [File Name 1]
      - [Summary of why this file is important]
      - [Important Code Snippet]

4. Errors and fixes:
    - [Error description]:
      - [How you fixed it]

5. Problem Solving:
   [Description]

6. All user messages:
    - [Detailed non tool use user message]

7. Pending Tasks:
    - [Task 1]

8. Work Completed:
   [Description of what was accomplished]

9. Context for Continuing Work:
   [Key context, decisions, or state needed to continue the work]

</summary>
</example>
```

### up_to 模式摘要输出模板（中文版）

```xml
<example>
<analysis>
[你的思考过程，确保所有要点都被全面且准确地覆盖]
</analysis>

<summary>
1. Primary Request and Intent（主要请求和意图）：
   [详细描述]

2. Key Technical Concepts（关键技术概念）：
   - [概念 1]
   - [概念 2]

3. Files and Code Sections（文件和代码段）：
   - [文件名 1]
      - [此文件为何重要]
      - [重要代码片段]

4. Errors and fixes（错误和修复）：
    - [错误描述]：
      - [如何修复]

5. Problem Solving（问题解决）：
   [描述]

6. All user messages（所有用户消息）：
    - [详细的非工具调用用户消息]

7. Pending Tasks（待处理任务）：
    - [任务 1]

8. Work Completed（已完成工作）：
   [已完成工作的描述]

9. Context for Continuing Work（继续工作的上下文）：
   [继续工作所需的关键上下文、决策或状态]

</summary>
</example>
```

---

## DETAILED_ANALYSIS_INSTRUCTION（详细分析指令）

### BASE 变体（针对整个对话）

```
Before providing your final summary, wrap your analysis in <analysis> tags to organize your thoughts and ensure you've covered all necessary points. In your analysis process:

1. Chronologically analyze each message and section of the conversation. For each section thoroughly identify:
   - The user's explicit requests and intents
   - Your approach to addressing the user's requests
   - Key decisions, technical concepts and code patterns
   - Specific details like:
     - file names
     - full code snippets
     - function signatures
     - file edits
   - Errors that you ran into and how you fixed them
   - Pay special attention to specific user feedback that you received, especially if the user told you to do something differently.
2. Double-check for technical accuracy and completeness, addressing each required element thoroughly.
```

## 中文翻译

```
在提供最终摘要之前，请用 <analysis> 标签包裹你的分析过程，以组织思路并确保覆盖所有必要要点。在分析过程中：

1. 按时间顺序分析对话中的每条消息和每个部分。对每个部分全面识别：
   - 用户的明确请求和意图
   - 你处理用户请求的方法
   - 关键决策、技术概念和代码模式
   - 具体细节，如：
     - 文件名
     - 完整代码片段
     - 函数签名
     - 文件编辑
   - 遇到的错误及修复方法
   - 特别关注收到的具体用户反馈，尤其是用户要求你以不同方式操作的情况
2. 仔细检查技术准确性和完整性，全面处理每个必需的要素
```

### PARTIAL 变体（针对最近消息）

```
Before providing your final summary, wrap your analysis in <analysis> tags to organize your thoughts and ensure you've covered all necessary points. In your analysis process:

1. Analyze the recent messages chronologically. For each section thoroughly identify:
   - The user's explicit requests and intents
   - Your approach to addressing the user's requests
   - Key decisions, technical concepts and code patterns
   - Specific details like:
     - file names
     - full code snippets
     - function signatures
     - file edits
   - Errors that you ran into and how you fixed them
   - Pay special attention to specific user feedback that you received, especially if the user told you to do something differently.
2. Double-check for technical accuracy and completeness, addressing each required element thoroughly.
```

## 中文翻译

```
在提供最终摘要之前，请用 <analysis> 标签包裹你的分析过程，以组织思路并确保覆盖所有必要要点。在分析过程中：

1. 按时间顺序分析最近的消息。对每个部分全面识别：
   - 用户的明确请求和意图
   - 你处理用户请求的方法
   - 关键决策、技术概念和代码模式
   - 具体细节，如：
     - 文件名
     - 完整代码片段
     - 函数签名
     - 文件编辑
   - 遇到的错误及修复方法
   - 特别关注收到的具体用户反馈，尤其是用户要求你以不同方式操作的情况
2. 仔细检查技术准确性和完整性，全面处理每个必需的要素
```

---

## 压缩后续消息模板

```
This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.

{formattedSummary}

If you need specific details from before compaction (like exact code snippets, error messages, or content you generated), read the full transcript at: {transcriptPath}

Recent messages are preserved verbatim.
```

## 中文翻译

```
此会话正在从上下文耗尽的先前对话中延续。下方摘要覆盖了对话的早期部分。

{formattedSummary}

如果你需要 compact 压缩之前的特定细节（如精确的代码片段、错误消息或你生成的内容），请阅读完整转录文件：{transcriptPath}

最近的消息被逐字保留。
```

### 抑制后续提问模式

```
Continue the conversation from where it left off without asking the user any further questions. Resume directly — do not acknowledge the summary, do not recap what was happening, do not preface with "I'll continue" or similar. Pick up the last task as if the break never happened.
```

## 中文翻译

```
从中断处继续对话，不要向用户提出任何额外问题。直接恢复——不要确认摘要，不要复述之前的工作，不要以"I'll continue"或类似措辞开头。直接接上最后一个任务，仿佛中断从未发生过。
```

### 自主/主动模式附加

```
You are running in autonomous/proactive mode. This is NOT a first wake-up — you were already working autonomously before compaction. Continue your work loop: pick up where you left off based on the summary above. Do not greet the user or ask what to work on.
```

## 中文翻译

```
你正在自主/主动模式下运行。这不是首次唤醒——你在 compact 压缩之前已经在自主工作。继续你的工作循环：根据上方摘要从中断处继续。不要问候用户，也不要询问要做什么。
```
