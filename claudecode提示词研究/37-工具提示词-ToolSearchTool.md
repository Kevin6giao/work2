# ToolSearch 工具提示词

## 来源路径

`src/tools/ToolSearchTool/prompt.ts`

## 用途

定义 ToolSearch 工具的提示词，该工具用于获取延迟加载工具（deferred tools）的完整 schema 定义，使模型能够调用这些工具。延迟工具在初始提示中仅显示名称，需要通过此工具获取完整参数定义后才能调用。

## 原始英文提示词

```
Fetches full schema definitions for deferred tools so they can be called.

{tool_location_hint} Until fetched, only the name is known — there is no parameter schema, so the tool cannot be invoked. This tool takes a query, matches it against the deferred tool list, and returns the matched tools' complete JSONSchema definitions inside a <functions> block. Once a tool's schema appears in that result, it is callable exactly like any tool defined at the top of the prompt.

Result format: each matched tool appears as one <function>{"description": "...", "name": "...", "parameters": {...}}</function> line inside the <functions> block — the same encoding as the tool list at the top of this prompt.

Query forms:
- "select:Read,Edit,Grep" — fetch these exact tools by name
- "notebook jupyter" — keyword search, up to max_results best matches
- "+slack send" — require "slack" in the name, rank by remaining terms
```

> 注: `{tool_location_hint}` 在运行时动态替换为:
> - `"Deferred tools appear by name in <system-reminder> messages."` (delta 模式启用时)
> - `"Deferred tools appear by name in <available-deferred-tools> messages."` (默认模式)

## 中文翻译

```
获取延迟加载工具（deferred tools）的完整 schema 定义，使其可以被调用。

{tool_location_hint} 在获取之前，仅知道工具的名称 —— 没有参数 schema，因此无法调用该工具。此工具接受一个查询，将其与延迟工具列表进行匹配，并在 <functions> 块中返回匹配工具的完整 JSONSchema 定义。一旦工具的 schema 出现在结果中，它就可以像提示词顶部定义的任何工具一样被调用。

结果格式：每个匹配的工具在 <functions> 块中显示为一行 <function>{"description": "...", "name": "...", "parameters": {...}}</function> —— 与本提示词顶部的工具列表使用相同的编码方式。

查询形式：
- "select:Read,Edit,Grep" —— 按名称精确获取这些工具
- "notebook jupyter" —— 关键词搜索，最多返回 max_results 个最佳匹配
- "+slack send" —— 要求名称中包含 "slack"，按剩余关键词排序
```
