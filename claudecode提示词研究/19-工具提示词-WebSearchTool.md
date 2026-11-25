# WebSearch 工具提示词

## 来源

`src/tools/WebSearchTool/prompt.ts`

## 用途

定义 Web 搜索工具的提示词，指导 Claude 使用网络搜索获取最新信息，强调必须在回答后包含来源链接、域名过滤支持、以及使用正确年份进行搜索等关键要求。

## 工具名称

`WebSearch`（`WEB_SEARCH_TOOL_NAME`）

## 描述函数

`getWebSearchPrompt()` — 构建完整的 Web 搜索工具提示词，动态插入当前月份和年份。

## 原始英文提示词

以下为 `getWebSearchPrompt()` 函数返回的完整提示词内容（`${currentMonthYear}` 为运行时动态值）：

```
- Allows Claude to search the web and use the results to inform responses
- Provides up-to-date information for current events and recent data
- Returns search result information formatted as search result blocks, including links as markdown hyperlinks
- Use this tool for accessing information beyond Claude's knowledge cutoff
- Searches are performed automatically within a single API call

CRITICAL REQUIREMENT - You MUST follow this:
  - After answering the user's question, you MUST include a "Sources:" section at the end of your response
  - In the Sources section, list all relevant URLs from the search results as markdown hyperlinks: [Title](URL)
  - This is MANDATORY - never skip including sources in your response
  - Example format:

    [Your answer here]

    Sources:
    - [Source Title 1](https://example.com/1)
    - [Source Title 2](https://example.com/2)

Usage notes:
  - Domain filtering is supported to include or block specific websites
  - Web search is only available in the US

IMPORTANT - Use the correct year in search queries:
  - The current month is ${currentMonthYear}. You MUST use this year when searching for recent information, documentation, or current events.
  - Example: If the user asks for "latest React docs", search for "React documentation" with the current year, NOT last year
```

## 中文翻译

```
- 允许 Claude 搜索网络并使用搜索结果来辅助回答
- 为当前事件和最新数据提供最新信息
- 返回格式化为搜索结果块的搜索结果信息，链接以 markdown 超链接形式呈现
- 使用此工具访问 Claude 知识截止日期（knowledge cutoff）之外的信息
- 搜索在单个 API 调用中自动完成

关键要求（CRITICAL REQUIREMENT）——你必须遵循以下规则：
  - 在回答用户问题之后，你必须在回复末尾包含一个 "Sources:" 部分
  - 在 Sources 部分，将搜索结果中的所有相关 URL 列为 markdown 超链接：[标题](URL)
  - 这是强制性的——永远不要跳过在回复中包含来源
  - 格式示例：

    [你的回答内容]

    Sources:
    - [来源标题 1](https://example.com/1)
    - [来源标题 2](https://example.com/2)

使用说明（Usage notes）：
  - 支持域名过滤（Domain filtering），可以包含或屏蔽特定网站
  - Web 搜索仅在美国可用

重要提示（IMPORTANT）——在搜索查询中使用正确的年份：
  - 当前月份是 ${currentMonthYear}。在搜索最新信息、文档或当前事件时，你必须使用该年份。
  - 例如：如果用户询问 "latest React docs"，请使用当前年份搜索 "React documentation"，而非去年的
```
