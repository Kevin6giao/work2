# LSPTool 工具提示词

## 源文件路径

`src/tools/LSPTool/prompt.ts`

## 用途

定义 LSP（Language Server Protocol）工具的系统提示词，指导模型如何与语言服务器交互以获取代码智能功能，如跳转定义、查找引用、获取悬停信息等。

## 原始英文提示词

```
Interact with Language Server Protocol (LSP) servers to get code intelligence features.

Supported operations:
- goToDefinition: Find where a symbol is defined
- findReferences: Find all references to a symbol
- hover: Get hover information (documentation, type info) for a symbol
- documentSymbol: Get all symbols (functions, classes, variables) in a document
- workspaceSymbol: Search for symbols across the entire workspace
- goToImplementation: Find implementations of an interface or abstract method
- prepareCallHierarchy: Get call hierarchy item at a position (functions/methods)
- incomingCalls: Find all functions/methods that call the function at a position
- outgoingCalls: Find all functions/methods called by the function at a position

All operations require:
- filePath: The file to operate on
- line: The line number (1-based, as shown in editors)
- character: The character offset (1-based, as shown in editors)

Note: LSP servers must be configured for the file type. If no server is available, an error will be returned.
```

## 中文翻译

```
与语言服务器协议（LSP）服务器交互以获取代码智能功能。

支持的操作：
- goToDefinition：查找符号的定义位置
- findReferences：查找符号的所有引用
- hover：获取符号的悬停信息（文档、类型信息）
- documentSymbol：获取文档中的所有符号（函数、类、变量）
- workspaceSymbol：在整个工作区中搜索符号
- goToImplementation：查找接口或抽象方法的实现
- prepareCallHierarchy：获取某个位置的调用层级项（函数/方法）
- incomingCalls：查找所有调用指定位置函数的函数/方法
- outgoingCalls：查找指定位置函数调用的所有函数/方法

所有操作需要：
- filePath：要操作的文件
- line：行号（从 1 开始，与编辑器中显示一致）
- character：字符偏移（从 1 开始，与编辑器中显示一致）

注意：必须为文件类型配置 LSP 服务器。如果没有可用的服务器，将返回错误。
```

## 工具描述

此提示词作为工具描述直接使用，列出了所有支持的 LSP 操作和必需的参数。工具内部名称为 `LSP`。
