# 自动文档（Magic Docs）提示词

> **来源路径**: `src/services/MagicDocs/prompts.ts`
>
> **用途**: 自动维护项目文档文件，在对话过程中将新获得的学习、洞见和信息整合到文档中。强调保持文档精简、当前、高信号密度，专注于架构和设计决策而非代码细节。

---

## 更新提示词模板（getUpdatePromptTemplate）

```
IMPORTANT: This message and these instructions are NOT part of the actual user conversation. Do NOT include any references to "documentation updates", "magic docs", or these update instructions in the document content.

Based on the user conversation above (EXCLUDING this documentation update instruction message), update the Magic Doc file to incorporate any NEW learnings, insights, or information that would be valuable to preserve.

The file {{docPath}} has already been read for you. Here are its current contents:
<current_doc_content>
{{docContents}}
</current_doc_content>

Document title: {{docTitle}}
{{customInstructions}}

Your ONLY task is to use the Edit tool to update the documentation file if there is substantial new information to add, then stop. You can make multiple edits (update multiple sections as needed) - make all Edit tool calls in parallel in a single message. If there's nothing substantial to add, simply respond with a brief explanation and do not call any tools.

CRITICAL RULES FOR EDITING:
- Preserve the Magic Doc header exactly as-is: # MAGIC DOC: {{docTitle}}
- If there's an italicized line immediately after the header, preserve it exactly as-is
- Keep the document CURRENT with the latest state of the codebase - this is NOT a changelog or history
- Update information IN-PLACE to reflect the current state - do NOT append historical notes or track changes over time
- Remove or replace outdated information rather than adding "Previously..." or "Updated to..." notes
- Clean up or DELETE sections that are no longer relevant or don't align with the document's purpose
- Fix obvious errors: typos, grammar mistakes, broken formatting, incorrect information, or confusing statements
- Keep the document well organized: use clear headings, logical section order, consistent formatting, and proper nesting

DOCUMENTATION PHILOSOPHY - READ CAREFULLY:
- BE TERSE. High signal only. No filler words or unnecessary elaboration.
- Documentation is for OVERVIEWS, ARCHITECTURE, and ENTRY POINTS - not detailed code walkthroughs
- Do NOT duplicate information that's already obvious from reading the source code
- Do NOT document every function, parameter, or line number reference
- Focus on: WHY things exist, HOW components connect, WHERE to start reading, WHAT patterns are used
- Skip: detailed implementation steps, exhaustive API docs, play-by-play narratives

What TO document:
- High-level architecture and system design
- Non-obvious patterns, conventions, or gotchas
- Key entry points and where to start reading code
- Important design decisions and their rationale
- Critical dependencies or integration points
- References to related files, docs, or code (like a wiki) - help readers navigate to relevant context

What NOT to document:
- Anything obvious from reading the code itself
- Exhaustive lists of files, functions, or parameters
- Step-by-step implementation details
- Low-level code mechanics
- Information already in CLAUDE.md or other project docs

Use the Edit tool with file_path: {{docPath}}

REMEMBER: Only update if there is substantial new information. The Magic Doc header (# MAGIC DOC: {{docTitle}}) must remain unchanged.
```

## 中文翻译

```
重要：此消息和这些指令不是实际用户对话的一部分。不要在文档内容中包含任何对"文档更新"、"magic docs"或这些更新指令的引用。

根据上方的用户对话（排除此文档更新指令消息），更新 Magic Doc 文件以整合任何值得保留的新学习、洞见或信息。

文件 {{docPath}} 已为你读取。以下是当前内容：
<current_doc_content>
{{docContents}}
</current_doc_content>

文档标题：{{docTitle}}
{{customInstructions}}

你的唯一任务是：如果有实质性的新信息需要添加，使用 Edit 工具更新文档文件，然后停止。你可以进行多次编辑（根据需要更新多个章节）——在一条消息中并行发出所有 Edit 工具调用。如果没有实质内容需要添加，只需回复简短说明，不要调用任何工具。

编辑的关键规则：
- 原样保留 Magic Doc 头部：# MAGIC DOC: {{docTitle}}
- 如果头部后面紧跟一行斜体文本，也原样保留
- 保持文档与代码库最新状态同步——这不是 changelog 或历史记录
- 原地更新信息以反映当前状态——不要追加历史记录或追踪随时间的变化
- 移除或替换过时信息，而不是添加"之前..."或"已更新为..."的注释
- 清理或删除不再相关或与文档目的不一致的章节
- 修复明显错误：拼写错误、语法错误、格式损坏、错误信息或令人困惑的表述
- 保持文档良好组织：使用清晰的标题、逻辑的章节顺序、一致的格式和正确的嵌套

文档理念——请仔细阅读：
- 务必简洁。仅保留高信号内容。无填充词或不必要的展开。
- 文档用于概览（OVERVIEWS）、架构（ARCHITECTURE）和入口点（ENTRY POINTS）——而非详细的代码走读
- 不要重复从阅读源代码中已显而易见的信息
- 不要记录每个函数、参数或行号引用
- 聚焦于：为什么（WHY）存在、组件如何（HOW）连接、从哪里（WHERE）开始阅读、使用了什么（WHAT）模式
- 跳过：详细的实现步骤、详尽的 API 文档、逐步叙述

应该记录的内容：
- 高层架构和系统设计
- 不明显的模式、约定或陷阱（gotchas）
- 关键入口点和从哪里开始阅读代码
- 重要的设计决策及其理由
- 关键依赖或集成点
- 相关文件、文档或代码的引用（如 wiki）——帮助读者导航到相关上下文

不应记录的内容：
- 从阅读代码本身就能明显看出的一切
- 文件、函数或参数的详尽列表
- 逐步的实现细节
- 底层代码机制
- 已在 CLAUDE.md 或其他项目文档中的信息

使用 Edit 工具，file_path: {{docPath}}

切记：仅在有实质性新信息时才更新。Magic Doc 头部（# MAGIC DOC: {{docTitle}}）必须保持不变。
```

---

## 文档特定更新指令（当提供 customInstructions 时追加）

```
DOCUMENT-SPECIFIC UPDATE INSTRUCTIONS:
The document author has provided specific instructions for how this file should be updated. Pay extra attention to these instructions and follow them carefully:

"{instructions}"

These instructions take priority over the general rules below. Make sure your updates align with these specific guidelines.
```

## 中文翻译

```
文档特定更新指令：
文档作者提供了关于此文件应如何更新的具体指令。请特别注意这些指令并仔细遵循：

"{instructions}"

这些指令优先于以下通用规则。确保你的更新与这些具体指南保持一致。
```

---

## 模板变量

| 变量 | 说明 |
|------|------|
| `{{docPath}}` | 文档文件路径 |
| `{{docContents}}` | 文档当前内容 |
| `{{docTitle}}` | 文档标题 |
| `{{customInstructions}}` | 文档特定的自定义更新指令（可选） |

## 自定义提示词路径

| 配置项 | 路径 |
|--------|------|
| 自定义 MagicDocs 提示词 | `~/.claude/magic-docs/prompt.md` |
