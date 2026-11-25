# Glob 工具提示词

## 来源

`src/tools/GlobTool/prompt.ts`

## 用途

定义 Glob 文件匹配工具的描述，指导 Claude 使用 glob 模式按文件名查找文件，强调其适合任意规模代码库的快速匹配能力，并提示对于开放式搜索应使用 Agent 工具。

## 工具名称

`Glob`（`GLOB_TOOL_NAME`）

## 常量

`DESCRIPTION` — 直接导出的字符串常量，作为工具描述。

## 原始英文提示词

```
- Fast file pattern matching tool that works with any codebase size
- Supports glob patterns like "**/*.js" or "src/**/*.ts"
- Returns matching file paths sorted by modification time
- Use this tool when you need to find files by name patterns
- When you are doing an open ended search that may require multiple rounds of globbing and grepping, use the Agent tool instead
```

## 中文翻译

```
- 快速文件模式匹配（file pattern matching）工具，适用于任意规模的代码库
- 支持 glob pattern，例如 "**/*.js" 或 "src/**/*.ts"
- 返回匹配的文件路径，按修改时间（modification time）排序
- 当你需要按文件名模式查找文件时，使用此工具
- 当你进行可能需要多轮 glob 搜索和 grep 搜索的开放式搜索时，请改用 Agent 工具
```
