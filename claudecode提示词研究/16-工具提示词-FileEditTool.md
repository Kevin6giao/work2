# FileEdit 工具提示词

## 来源

`src/tools/FileEditTool/prompt.ts`

## 用途

定义文件编辑工具的提示词，指导 Claude 如何使用精确字符串替换来编辑文件，包括必须先读取文件、保留原始缩进、old_string 唯一性要求、replace_all 用法等关键规则。

## 工具名称

`Edit`

## 描述函数

`getEditToolDescription()` — 返回 `getDefaultEditDescription()` 的结果，构建完整的文件编辑工具描述。

## 原始英文提示词

以下为 `getDefaultEditDescription()` 函数返回的完整提示词内容：

```
Performs exact string replacements in files.

Usage:
- You must use your `Read` tool at least once in the conversation before editing. This tool will error if you attempt an edit without reading the file.
- When editing text from Read tool output, ensure you preserve the exact indentation (tabs/spaces) as it appears AFTER the line number prefix. The line number prefix format is: line number + tab. Everything after that is the actual file content to match. Never include any part of the line number prefix in the old_string or new_string.
- ALWAYS prefer editing existing files in the codebase. NEVER write new files unless explicitly required.
- Only use emojis if the user explicitly requests it. Avoid adding emojis to files unless asked.
- The edit will FAIL if `old_string` is not unique in the file. Either provide a larger string with more surrounding context to make it unique or use `replace_all` to change every instance of `old_string`.
- Use `replace_all` for replacing and renaming strings across the file. This parameter is useful if you want to rename a variable for instance.
```

## 注意

`line number prefix format` 在运行时根据 `isCompactLinePrefixEnabled()` 的值动态决定，可能是 `line number + tab` 或 `spaces + line number + arrow`。对于 `ant` 用户，还会额外添加关于使用最小唯一 `old_string` 的提示。

## 中文翻译

```
在文件中执行精确的字符串替换（exact string replacements）。

使用说明（Usage）：
- 编辑前你必须至少在对话中使用过一次 `Read` 工具。如果未读取文件就尝试编辑，此工具将会报错。
- 从 Read 工具输出中编辑文本时，请确保保留行号前缀（line number prefix）之后显示的精确缩进（tabs/spaces）。行号前缀格式为：行号 + 制表符。此后面的所有内容都是需要匹配的实际文件内容。永远不要在 old_string 或 new_string 中包含行号前缀的任何部分。
- 始终优先编辑代码库中的现有文件。除非明确需要，否则永远不要创建新文件。
- 仅在用户明确要求时才使用 emoji（表情符号）。除非被要求，否则避免在文件中添加 emoji。
- 如果 `old_string` 在文件中不唯一，编辑将会失败。请提供更大的字符串和更多上下文使其唯一，或者使用 `replace_all` 来更改 `old_string` 的所有实例。
- 使用 `replace_all` 可以在整个文件中替换和重命名字符串。例如当你想要重命名一个变量时，此参数非常有用。
```
