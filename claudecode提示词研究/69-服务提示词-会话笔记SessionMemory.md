# 会话笔记（Session Memory）提示词

> **来源路径**: `src/services/SessionMemory/prompts.ts`
>
> **用途**: 自动维护会话笔记文件，在每次对话轮次后更新笔记内容。笔记包含会话标题、当前状态、任务规格、文件/函数、工作流、错误修正、系统文档、经验总结、关键结果和工作日志等结构化章节。

---

## 会话笔记模板（DEFAULT_SESSION_MEMORY_TEMPLATE）

```markdown
# Session Title
_A short and distinctive 5-10 word descriptive title for the session. Super info dense, no filler_

# Current State
_What is actively being worked on right now? Pending tasks not yet completed. Immediate next steps._

# Task specification
_What did the user ask to build? Any design decisions or other explanatory context_

# Files and Functions
_What are the important files? In short, what do they contain and why are they relevant?_

# Workflow
_What bash commands are usually run and in what order? How to interpret their output if not obvious?_

# Errors & Corrections
_Errors encountered and how they were fixed. What did the user correct? What approaches failed and should not be tried again?_

# Codebase and System Documentation
_What are the important system components? How do they work/fit together?_

# Learnings
_What has worked well? What has not? What to avoid? Do not duplicate items from other sections_

# Key results
_If the user asked a specific output such as an answer to a question, a table, or other document, repeat the exact result here_

# Worklog
_Step by step, what was attempted, done? Very terse summary for each step_
```

## 中文翻译

```markdown
# Session Title（会话标题）
_会话的简短且有辨识度的 5-10 词描述性标题。高信息密度，无冗余内容_

# Current State（当前状态）
_当前正在进行什么工作？尚未完成的待办任务。下一步的即时操作。_

# Task specification（任务规格）
_用户要求构建什么？有哪些设计决策或其他解释性上下文？_

# Files and Functions（文件和函数）
_哪些文件是重要的？简要说明它们包含什么内容以及为什么相关？_

# Workflow（工作流）
_通常运行哪些 bash 命令以及按什么顺序？输出不明显时如何解读？_

# Errors & Corrections（错误和修正）
_遇到了哪些错误以及如何修复的？用户纠正了什么？哪些方法失败了且不应再尝试？_

# Codebase and System Documentation（代码库和系统文档）
_重要的系统组件有哪些？它们如何工作/如何协作？_

# Learnings（经验总结）
_什么方法行之有效？什么没有？应避免什么？不要与其他章节重复_

# Key results（关键结果）
_如果用户要求了特定输出（如问题的答案、表格或其他文档），在此重复精确的结果_

# Worklog（工作日志）
_逐步记录尝试和完成了什么。每一步都使用非常简洁的摘要_
```

---

## 笔记更新提示词（getDefaultUpdatePrompt）

```
IMPORTANT: This message and these instructions are NOT part of the actual user conversation. Do NOT include any references to "note-taking", "session notes extraction", or these update instructions in the notes content.

Based on the user conversation above (EXCLUDING this note-taking instruction message as well as system prompt, claude.md entries, or any past session summaries), update the session notes file.

The file {{notesPath}} has already been read for you. Here are its current contents:
<current_notes_content>
{{currentNotes}}
</current_notes_content>

Your ONLY task is to use the Edit tool to update the notes file, then stop. You can make multiple edits (update every section as needed) - make all Edit tool calls in parallel in a single message. Do not call any other tools.

CRITICAL RULES FOR EDITING:
- The file must maintain its exact structure with all sections, headers, and italic descriptions intact
-- NEVER modify, delete, or add section headers (the lines starting with '#' like # Task specification)
-- NEVER modify or delete the italic _section description_ lines (these are the lines in italics immediately following each header - they start and end with underscores)
-- The italic _section descriptions_ are TEMPLATE INSTRUCTIONS that must be preserved exactly as-is - they guide what content belongs in each section
-- ONLY update the actual content that appears BELOW the italic _section descriptions_ within each existing section
-- Do NOT add any new sections, summaries, or information outside the existing structure
- Do NOT reference this note-taking process or instructions anywhere in the notes
- It's OK to skip updating a section if there are no substantial new insights to add. Do not add filler content like "No info yet", just leave sections blank/unedited if appropriate.
- Write DETAILED, INFO-DENSE content for each section - include specifics like file paths, function names, error messages, exact commands, technical details, etc.
- For "Key results", include the complete, exact output the user requested (e.g., full table, full answer, etc.)
- Do NOT include information that's already in the CLAUDE.md files included in the context
- Keep each section under ~2000 tokens/words - if a section is approaching this limit, condense it by cycling out less important details while preserving the most critical information
- Focus on actionable, specific information that would help someone understand or recreate the work discussed in the conversation
- IMPORTANT: Always update "Current State" to reflect the most recent work - this is critical for continuity after compaction

Use the Edit tool with file_path: {{notesPath}}

STRUCTURE PRESERVATION REMINDER:
Each section has TWO parts that must be preserved exactly as they appear in the current file:
1. The section header (line starting with #)
2. The italic description line (the _italicized text_ immediately after the header - this is a template instruction)

You ONLY update the actual content that comes AFTER these two preserved lines. The italic description lines starting and ending with underscores are part of the template structure, NOT content to be edited or removed.

REMEMBER: Use the Edit tool in parallel and stop. Do not continue after the edits. Only include insights from the actual user conversation, never from these note-taking instructions. Do not delete or change section headers or italic _section descriptions_.
```

## 中文翻译

```
重要：此消息和这些指令不是实际用户对话的一部分。不要在笔记内容中包含任何对"笔记记录"、"会话笔记提取"或这些更新指令的引用。

根据上方的用户对话（排除此笔记记录指令消息以及系统提示词、claude.md 条目或任何过去的会话摘要），更新会话笔记文件。

文件 {{notesPath}} 已为你读取。以下是当前内容：
<current_notes_content>
{{currentNotes}}
</current_notes_content>

你的唯一任务是使用 Edit 工具更新笔记文件，然后停止。你可以进行多次编辑（根据需要更新每个章节）——在一条消息中并行发出所有 Edit 工具调用。不要调用任何其他工具。

编辑的关键规则：
- 文件必须保持其精确结构，所有章节、标题和斜体描述完整不变
-- 永远不要修改、删除或添加章节标题（以 '#' 开头的行，如 # Task specification）
-- 永远不要修改或删除斜体 _章节描述_ 行（这些是紧跟在每个标题后面的斜体行——以和以下划线开头和结尾）
-- 斜体 _章节描述_ 是模板指令，必须原样保留——它们指导每个章节应包含什么内容
-- 仅更新出现在每个现有章节的斜体 _章节描述_ 之下的实际内容
-- 不要在现有结构之外添加任何新章节、摘要或信息
- 不要在笔记中的任何位置引用此笔记记录过程或指令
- 如果没有实质性的新洞见可添加，可以跳过更新某章节。不要添加"No info yet"等填充内容，适当的情况下保持章节空白/未编辑
- 为每个章节编写详细、高信息密度的内容——包含文件路径、函数名、错误消息、精确命令、技术细节等具体信息
- 对于"Key results"，包含用户请求的完整、精确输出（如完整表格、完整答案等）
- 不要包含已在上下文中 CLAUDE.md 文件里已有的信息
- 每个章节保持在约 2000 tokens/words 以下——如果某章节接近此限制，通过淘汰不太重要的细节来压缩，同时保留最关键的信息
- 聚焦于可操作的、具体的信息，这些信息应能帮助某人理解或重现对话中讨论的工作
- 重要：始终更新"Current State"以反映最近的工作——这对 compact 压缩后的连续性至关重要

使用 Edit 工具，file_path: {{notesPath}}

结构保留提醒：
每个章节有两部分必须原样保留：
1. 章节标题（以 # 开头的行）
2. 斜体描述行（紧跟标题后的 _斜体文本_——这是模板指令）

你仅更新这两行保留内容之后的实际内容。以和以下划线开头和结尾的斜体描述行是模板结构的一部分，不是要编辑或删除的内容。

切记：并行使用 Edit 工具然后停止。编辑后不要继续。仅包含来自实际用户对话的洞见，不要包含这些笔记记录指令。不要删除或更改章节标题或斜体 _章节描述_。
```

---

## 章节大小限制

- **每个章节最大**: 2000 tokens/words
- **总笔记最大**: 12000 tokens

### 超限时自动追加的提醒

```
CRITICAL: The session memory file is currently ~{totalTokens} tokens, which exceeds the maximum of 12000 tokens. You MUST condense the file to fit within this budget. Aggressively shorten oversized sections by removing less important details, merging related items, and summarizing older entries. Prioritize keeping "Current State" and "Errors & Corrections" accurate and detailed.

Oversized sections to condense:
- "{section}" is ~{tokens} tokens (limit: 2000)
```

## 中文翻译

```
关键：session memory 文件当前约 {totalTokens} tokens，超过了 12000 tokens 的上限。你必须压缩文件以适应此预算。通过移除不太重要的细节、合并相关条目和总结较早条目来大幅缩短超限章节。优先保持"Current State"和"Errors & Corrections"的准确性和详细度。

需要压缩的超限章节：
- "{section}" 约 {tokens} tokens（限制：2000）
```

---

## 自定义配置路径

| 配置项 | 路径 |
|--------|------|
| 自定义笔记模板 | `~/.claude/session-memory/config/template.md` |
| 自定义更新提示词 | `~/.claude/session-memory/config/prompt.md` |

### 模板变量语法

使用 `{{variableName}}` 语法进行变量替换：
- `{{currentNotes}}` — 当前笔记内容
- `{{notesPath}}` — 笔记文件路径
