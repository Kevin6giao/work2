# FileWrite 工具提示词

## 来源

`src/tools/FileWriteTool/prompt.ts`

## 用途

定义文件写入工具的提示词，指导 Claude 如何使用文件写入工具创建或覆盖文件，强调必须先读取已有文件、优先使用 Edit 工具修改现有文件、不主动创建文档文件等规则。

## 工具名称

`Write`（`FILE_WRITE_TOOL_NAME`）

## 常量

- `DESCRIPTION = 'Write a file to the local filesystem.'`

## 描述函数

`getWriteToolDescription()` — 构建完整的文件写入工具描述。

## 原始英文提示词

以下为 `getWriteToolDescription()` 函数返回的完整提示词内容：

```
Writes a file to the local filesystem.

Usage:
- This tool will overwrite the existing file if there is one at the provided path.
- If this is an existing file, you MUST use the Read tool first to read the file's contents. This tool will fail if you did not read the file first.
- Prefer the Edit tool for modifying existing files — it only sends the diff. Only use this tool to create new files or for complete rewrites.
- NEVER create documentation files (*.md) or README files unless explicitly requested by the User.
- Only use emojis if the user explicitly requests it. Avoid writing emojis to files unless asked.
```

## 中文翻译

```
将文件写入本地文件系统。

使用说明（Usage）：
- 如果提供的路径下已存在文件，此工具将覆盖现有文件。
- 如果是已有文件，你必须先使用 Read 工具读取文件内容。如果未先读取文件，此工具将会失败。
- 修改现有文件时请优先使用 Edit 工具——它只发送 diff。仅使用此工具来创建新文件或进行完全重写。
- 除非用户明确要求，否则永远不要创建文档文件（*.md）或 README 文件。
- 仅在用户明确要求时才使用 emoji（表情符号）。除非被要求，否则避免在文件中写入 emoji。
```
