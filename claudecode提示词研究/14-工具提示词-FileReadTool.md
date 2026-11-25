# FileRead 工具提示词

## 来源

`src/tools/FileReadTool/prompt.ts`

## 用途

定义文件读取工具的提示词，指导 Claude 如何使用文件读取工具访问本地文件系统中的文件，包括路径规范、行偏移、图片/PDF/Notebook 支持等功能说明。

## 工具名称

`Read`（`FILE_READ_TOOL_NAME`）

## 常量

- `DESCRIPTION = 'Read a file from the local filesystem.'`
- `MAX_LINES_TO_READ = 2000`
- `LINE_FORMAT_INSTRUCTION = '- Results are returned using cat -n format, with line numbers starting at 1'`
- `OFFSET_INSTRUCTION_DEFAULT = "- You can optionally specify a line offset and limit (especially handy for long files), but it's recommended to read the whole file by not providing these parameters"`
- `OFFSET_INSTRUCTION_TARGETED = '- When you already know which part of the file you need, only read that part. This can be important for larger files.'`

## 描述函数

`renderPromptTemplate(lineFormat, maxSizeInstruction, offsetInstruction)` — 根据运行时参数渲染完整提示词。

## 原始英文提示词

以下为 `renderPromptTemplate()` 函数返回的完整提示词内容：

```
Reads a file from the local filesystem. You can access any file directly by using this tool.
Assume this tool is able to read all files on the machine. If the User provides a path to a file assume that path is valid. It is okay to read a file that does not exist; an error will be returned.

Usage:
- The file_path parameter must be an absolute path, not a relative path
- By default, it reads up to 2000 lines starting from the beginning of the file
- You can optionally specify a line offset and limit (especially handy for long files), but it's recommended to read the whole file by not providing these parameters
- Results are returned using cat -n format, with line numbers starting at 1
- This tool allows Claude Code to read images (eg PNG, JPG, etc). When reading an image file the contents are presented visually as Claude Code is a multimodal LLM.
- This tool can read PDF files (.pdf). For large PDFs (more than 10 pages), you MUST provide the pages parameter to read specific page ranges (e.g., pages: "1-5"). Reading a large PDF without the pages parameter will fail. Maximum 20 pages per request.
- This tool can read Jupyter notebooks (.ipynb files) and returns all cells with their outputs, combining code, text, and visualizations.
- This tool can only read files, not directories. To read a directory, use an ls command via the BashTool tool.
- You will regularly be asked to read screenshots. If the user provides a path to a screenshot, ALWAYS use this tool to view the file at the path. This tool will work with all temporary file paths.
- If you read a file that exists but has empty contents you will receive a system reminder warning in place of file contents.
```

## 中文翻译

```
从本地文件系统读取文件。你可以使用此工具直接访问任何文件。
请假设此工具能够读取机器上的所有文件。如果用户提供了文件路径，请假设该路径是有效的。读取不存在的文件也是可以的；系统会返回错误。

使用说明（Usage）：
- file_path 参数必须是绝对路径（absolute path），不能是相对路径（relative path）
- 默认情况下，从文件开头读取最多 2000 行
- 你可以可选地指定行偏移（line offset）和行数限制（limit）（对长文件特别有用），但建议不提供这些参数以读取整个文件
- 结果使用 cat -n 格式返回，行号从 1 开始
- 此工具允许 Claude Code 读取图片（例如 PNG、JPG 等）。读取图片文件时，内容会以视觉方式呈现，因为 Claude Code 是多模态 LLM。
- 此工具可以读取 PDF 文件（.pdf）。对于大型 PDF（超过 10 页），你必须提供 pages 参数来读取特定页面范围（例如 pages: "1-5"）。不提供 pages 参数读取大型 PDF 将会失败。每次请求最多 20 页。
- 此工具可以读取 Jupyter notebook（.ipynb 文件），并返回所有单元格及其输出，包括代码、文本和可视化内容。
- 此工具只能读取文件，不能读取目录。要读取目录，请通过 BashTool 工具使用 ls 命令。
- 你会经常被要求读取截图。如果用户提供了截图路径，请始终使用此工具查看该路径下的文件。此工具支持所有临时文件路径。
- 如果你读取的文件存在但内容为空，你将收到一个系统提醒警告，而不是文件内容。
```
