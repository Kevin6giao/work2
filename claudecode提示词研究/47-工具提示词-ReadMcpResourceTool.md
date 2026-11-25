# ReadMcpResource 工具提示词

## 来源路径

`src/tools/ReadMcpResourceTool/prompt.ts`

## 用途

定义 ReadMcpResource 工具的提示词，该工具用于通过服务器名称和资源 URI 从 MCP 服务器读取特定资源的内容。

## 原始英文提示词

### 工具描述 (DESCRIPTION)

```
Reads a specific resource from an MCP server.
- server: The name of the MCP server to read from
- uri: The URI of the resource to read

Usage examples:
- Read a resource from a server: `readMcpResource({ server: "myserver", uri: "my-resource-uri" })`
```

### 主提示词 (PROMPT)

```
Reads a specific resource from an MCP server, identified by server name and resource URI.

Parameters:
- server (required): The name of the MCP server from which to read the resource
- uri (required): The URI of the resource to read
```

## 中文翻译

### 工具描述 (DESCRIPTION)

```
从 MCP 服务器读取特定资源。
- server：要读取的 MCP 服务器名称
- uri：要读取的资源 URI

使用示例：
- 从服务器读取资源：`readMcpResource({ server: "myserver", uri: "my-resource-uri" })`
```

### 主提示词 (PROMPT)

```
通过服务器名称和资源 URI，从 MCP 服务器读取特定资源。

参数：
- server（必填）：要从中读取资源的 MCP 服务器名称
- uri（必填）：要读取的资源 URI
```
