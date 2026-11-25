# MCPTool 工具提示词

## 源文件路径

`src/tools/MCPTool/prompt.ts`

## 用途

定义 MCP（Model Context Protocol）工具的占位提示词。实际的提示词和描述在 `mcpClient.ts` 中被覆盖，此文件仅为占位符。

## 原始英文提示词

提示词和描述均为空字符串，实际内容由 `mcpClient.ts` 动态覆盖：

```typescript
// Actual prompt and description are overridden in mcpClient.ts
export const PROMPT = ''
export const DESCRIPTION = ''
```

## 中文翻译

```
提示词和描述均为空字符串，实际内容由 mcpClient.ts 动态覆盖：

```typescript
// Actual prompt and description are overridden in mcpClient.ts
export const PROMPT = ''
export const DESCRIPTION = ''
```
```

## 说明

MCPTool 是一个特殊的工具，其提示词和描述不在 `prompt.ts` 中定义，而是在 `mcpClient.ts` 中根据 MCP 服务器动态生成。这种设计允许 MCP 工具根据连接的外部服务器（如文件系统、数据库、API 等）动态提供不同的功能描述和提示词。
