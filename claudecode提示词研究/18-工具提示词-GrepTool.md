# Grep 工具提示词

## 来源

`src/tools/GrepTool/prompt.ts`

## 用途

定义 Grep 内容搜索工具的描述，指导 Claude 使用基于 ripgrep 的搜索工具查找文件内容，强调必须使用 Grep 工具而非 Bash 中的 grep/rg 命令，并说明正则语法、文件过滤、输出模式和多行匹配等功能。

## 工具名称

`Grep`（`GREP_TOOL_NAME`）

## 描述函数

`getDescription()` — 构建完整的 Grep 工具描述。

## 原始英文提示词

以下为 `getDescription()` 函数返回的完整提示词内容：

```
A powerful search tool built on ripgrep

  Usage:
  - ALWAYS use Grep for search tasks. NEVER invoke `grep` or `rg` as a BashTool command. The Grep tool has been optimized for correct permissions and access.
  - Supports full regex syntax (e.g., "log.*Error", "function\s+\w+")
  - Filter files with glob parameter (e.g., "*.js", "**/*.tsx") or type parameter (e.g., "js", "py", "rust")
  - Output modes: "content" shows matching lines, "files_with_matches" shows only file paths (default), "count" shows match counts
  - Use AgentTool tool for open-ended searches requiring multiple rounds
  - Pattern syntax: Uses ripgrep (not grep) - literal braces need escaping (use `interface\{\}` to find `interface{}` in Go code)
  - Multiline matching: By default patterns match within single lines only. For cross-line patterns like `struct \{[\s\S]*?field`, use `multiline: true`
```

## 中文翻译

```
基于 ripgrep 构建的强大搜索工具

  使用说明（Usage）：
  - 始终使用 Grep 执行搜索任务。永远不要通过 BashTool 命令调用 `grep` 或 `rg`。Grep 工具已针对正确的权限和访问进行了优化。
  - 支持完整的 regex 语法（例如 "log.*Error"、"function\s+\w+"）
  - 使用 glob 参数（例如 "*.js"、"**/*.tsx"）或 type 参数（例如 "js"、"py"、"rust"）过滤文件
  - 输出模式（Output modes）："content" 显示匹配行，"files_with_matches" 仅显示文件路径（默认），"count" 显示匹配计数
  - 对于需要多轮搜索的开放式搜索，请使用 AgentTool 工具
  - 模式语法（Pattern syntax）：使用 ripgrep（而非 grep）——字面花括号需要转义（使用 `interface\{\}` 来查找 Go 代码中的 `interface{}`）
  - 多行匹配（Multiline matching）：默认情况下，模式仅在单行内匹配。对于跨行模式如 `struct \{[\s\S]*?field`，请使用 `multiline: true`
```
