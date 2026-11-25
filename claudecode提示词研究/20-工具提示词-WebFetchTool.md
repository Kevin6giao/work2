# WebFetch 工具提示词

## 来源

`src/tools/WebFetchTool/prompt.ts`

## 用途

定义 Web 页面抓取工具的提示词，指导 Claude 如何通过 URL 获取和分析网页内容，包括 HTML 转 Markdown、二级模型处理、缓存机制、重定向处理、版权保护规则等。还包含 `makeSecondaryModelPrompt()` 函数，定义了处理网页内容时的版权/引用限制。

## 工具名称

`WebFetch`（`WEB_FETCH_TOOL_NAME`）

## 常量

`DESCRIPTION` — 直接导出的字符串常量，作为工具描述。

## 辅助函数

`makeSecondaryModelPrompt(markdownContent, prompt, isPreapprovedDomain)` — 为二级模型构建处理网页内容的提示词，根据是否为预批准域名应用不同的引用限制。

## 原始英文提示词

### 工具描述（DESCRIPTION）

```
- Fetches content from a specified URL and processes it using an AI model
- Takes a URL and a prompt as input
- Fetches the URL content, converts HTML to markdown
- Processes the content with the prompt using a small, fast model
- Returns the model's response about the content
- Use this tool when you need to retrieve and analyze web content

Usage notes:
  - IMPORTANT: If an MCP-provided web fetch tool is available, prefer using that tool instead of this one, as it may have fewer restrictions.
  - The URL must be a fully-formed valid URL
  - HTTP URLs will be automatically upgraded to HTTPS
  - The prompt should describe what information you want to extract from the page
  - This tool is read-only and does not modify any files
  - Results may be summarized if the content is very large
  - Includes a self-cleaning 15-minute cache for faster responses when repeatedly accessing the same URL
  - When a URL redirects to a different host, the tool will inform you and provide the redirect URL in a special format. You should then make a new WebFetch request with the redirect URL to fetch the content.
  - For GitHub URLs, prefer using the gh CLI via Bash instead (e.g., gh pr view, gh issue view, gh api).
```

### 二级模型提示词（makeSecondaryModelPrompt — 非预批准域名版本）

```
Web page content:
---
${markdownContent}
---

${prompt}

Provide a concise response based only on the content above. In your response:
 - Enforce a strict 125-character maximum for quotes from any source document. Open Source Software is ok as long as we respect the license.
 - Use quotation marks for exact language from articles; any language outside of the quotation should never be word-for-word the same.
 - You are not a lawyer and never comment on the legality of your own prompts and responses.
 - Never produce or reproduce exact song lyrics.
```

### 二级模型提示词（makeSecondaryModelPrompt — 预批准域名版本）

```
Web page content:
---
${markdownContent}
---

${prompt}

Provide a concise response based on the content above. Include relevant details, code examples, and documentation excerpts as needed.
```

## 中文翻译

### 工具描述（DESCRIPTION）

```
- 从指定 URL 获取内容，并使用 AI 模型进行处理
- 接受 URL 和 prompt 作为输入
- 获取 URL 内容，将 HTML 转换为 markdown
- 使用小型快速模型根据 prompt 处理内容
- 返回模型关于内容 的回复
- 当你需要获取和分析网页内容时，使用此工具

使用说明（Usage notes）：
  - 重要提示（IMPORTANT）：如果有 MCP 提供的 web fetch 工具可用，请优先使用该工具而非此工具，因为它可能限制更少。
  - URL 必须是完整格式的有效 URL
  - HTTP URL 将自动升级为 HTTPS
  - prompt 应描述你希望从页面中提取什么信息
  - 此工具为只读工具，不会修改任何文件
  - 如果内容非常大，结果可能会被摘要
  - 包含一个自动清理的 15 分钟缓存（cache），用于在重复访问同一 URL 时加快响应速度
  - 当 URL 重定向到不同的主机时，工具会通知你并以特殊格式提供重定向 URL。你应随后使用重定向 URL 发起新的 WebFetch 请求来获取内容。
  - 对于 GitHub URL，请优先通过 Bash 使用 gh CLI（例如 gh pr view、gh issue view、gh api）。
```

### 二级模型提示词（makeSecondaryModelPrompt — 非预批准域名版本）

```
网页内容（Web page content）：
---
${markdownContent}
---

${prompt}

请仅根据以上内容提供简洁的回答。在你的回复中：
 - 对来自任何源文档的引用实施严格的 125 字符上限。开源软件（Open Source Software）是可以的，只要我们尊重其许可证。
 - 对文章中的原文使用引号；引号外的任何表述不应与原文逐字相同。
 - 你不是律师，永远不要评论你自己的提示和回复的合法性。
 - 永远不要生成或复现完整的歌词。
```

### 二级模型提示词（makeSecondaryModelPrompt — 预批准域名版本）

```
网页内容（Web page content）：
---
${markdownContent}
---

${prompt}

请根据以上内容提供简洁的回答。根据需要包含相关细节、代码示例和文档摘录。
```
