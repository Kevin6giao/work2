# ListMcpResources 工具提示词

## 来源路径

`src/tools/ListMcpResourcesTool/prompt.ts`

## 用途

定义 ListMcpResources 工具的提示词，该工具用于列出已配置的 MCP 服务器上的可用资源。每个返回的资源都包含所属服务器的信息。

## 原始英文提示词

### 工具描述 (DESCRIPTION)

```
Lists available resources from configured MCP servers.
Each resource object includes a 'server' field indicating which server it's from.

Usage examples:
- List all resources from all servers: `listMcpResources`
- List resources from a specific server: `listMcpResources({ server: "myserver" })`
```

### 主提示词 (PROMPT)

```
List available resources from configured MCP servers.
Each returned resource will include all standard MCP resource fields plus a 'server' field 
indicating which server the resource belongs to.

Parameters:
- server (optional): The name of a specific MCP server to get resources from. If not provided,
  resources from all servers will be returned.
```

## 中文翻译

### 工具描述 (DESCRIPTION)

```
列出已配置的 MCP 服务器上的可用资源。
每个资源对象包含一个 'server' 字段，指示其所属服务器。

使用示例：
- 列出所有服务器的全部资源：`listMcpResources`
- 列出特定服务器的资源：`listMcpResources({ server: "myserver" })`
```

### 主提示词 (PROMPT)

```
列出已配置的 MCP 服务器上的可用资源。
每个返回的资源将包含所有标准 MCP resource 字段，外加一个 'server' 字段，指示该资源属于哪个服务器。

参数：
- server（可选）：要获取资源的特定 MCP 服务器名称。如果未提供，将返回所有服务器的资源。
```
