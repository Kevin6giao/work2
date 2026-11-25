# Claude API 技能提示词

## 来源

`src/skills/bundled/claudeApi.ts` + `src/skills/bundled/claudeApiContent.js`

## 用途

使用 Claude API 或 Anthropic SDK 构建应用程序。根据项目语言自动检测，注入对应的 API 文档和代码示例（约 247KB 的 Markdown 文档）。

## 原始英文提示词

该技能的提示词高度动态化，由多个组件在运行时组装：

1. **主提示词**：来自 `claudeApiContent.js` 中的 `SKILL_PROMPT`（被截取到 "Reading Guide" 部分之前）
2. **内联阅读指南**（`INLINE_READING_GUIDE`）：

```
## Reference Documentation

The relevant documentation for your detected language is included below in `<doc>` tags. Each tag has a `path` attribute showing its original file path. Use this to find the right section:

### Quick Task Reference

**Single text classification/summarization/extraction/Q&A:**
→ Refer to `{lang}/claude-api/README.md`

**Chat UI or real-time response display:**
→ Refer to `{lang}/claude-api/README.md` + `{lang}/claude-api/streaming.md`

**Long-running conversations (may exceed context window):**
→ Refer to `{lang}/claude-api/README.md` — see Compaction section

**Prompt caching / optimize caching / "why is my cache hit rate low":**
→ Refer to `shared/prompt-caching.md` + `{lang}/claude-api/README.md` (Prompt Caching section)

**Function calling / tool use / agents:**
→ Refer to `{lang}/claude-api/README.md` + `shared/tool-use-concepts.md` + `{lang}/claude-api/tool-use.md`

**Batch processing (non-latency-sensitive):**
→ Refer to `{lang}/claude-api/README.md` + `{lang}/claude-api/batches.md`

**File uploads across multiple requests:**
→ Refer to `{lang}/claude-api/README.md` + `{lang}/claude-api/files-api.md`

**Agent with built-in tools (file/web/terminal) (Python & TypeScript only):**
→ Refer to `{lang}/agent-sdk/README.md` + `{lang}/agent-sdk/patterns.md`

**Error handling:**
→ Refer to `shared/error-codes.md`

**Latest docs via WebFetch:**
→ Refer to `shared/live-sources.md` for URLs
```

3. **语言检测逻辑**：自动检测项目使用的编程语言（python/typescript/java/go/ruby/csharp/php/curl），并注入对应的 API 文档

4. **组装逻辑**（`buildPrompt` 函数）：
   - 截取 `SKILL_PROMPT` 到 "Reading Guide" 部分之前
   - 如果检测到语言，注入对应语言的文档和阅读指南
   - 如果未检测到语言，注入所有文档并提示询问用户
   - 保留 "When to Use WebFetch" 和 "Common Pitfalls" 部分
   - 如果有用户参数，追加 `## User Request` 部分

## 中文翻译

该技能的提示词高度动态化，由多个组件在运行时组装：

1. **主提示词**：来自 `claudeApiContent.js` 中的 `SKILL_PROMPT`（被截取到 "Reading Guide" 部分之前）
2. **内联阅读指南**（`INLINE_READING_GUIDE`）：

```
## 参考文档

检测到的语言相关文档包含在下方 `<doc>` 标签中。每个标签有一个 `path` 属性显示原始文件路径。使用此属性找到正确的部分：

### 快速任务参考

**单次文本分类/摘要/提取/问答：**
→ 参考 `{lang}/claude-api/README.md`

**聊天 UI 或实时响应显示：**
→ 参考 `{lang}/claude-api/README.md` + `{lang}/claude-api/streaming.md`

**长时间对话（可能超出上下文窗口）：**
→ 参考 `{lang}/claude-api/README.md` — 见 Compaction 部分

**Prompt 缓存 / 优化缓存 / "为什么我的缓存命中率低"：**
→ 参考 `shared/prompt-caching.md` + `{lang}/claude-api/README.md`（Prompt Caching 部分）

**Function calling / 工具使用 / 代理：**
→ 参考 `{lang}/claude-api/README.md` + `shared/tool-use-concepts.md` + `{lang}/claude-api/tool-use.md`

**批处理（非延迟敏感型）：**
→ 参考 `{lang}/claude-api/README.md` + `{lang}/claude-api/batches.md`

**跨多次请求的文件上传：**
→ 参考 `{lang}/claude-api/README.md` + `{lang}/claude-api/files-api.md`

**内置工具的代理（file/web/terminal）（仅 Python 和 TypeScript）：**
→ 参考 `{lang}/agent-sdk/README.md` + `{lang}/agent-sdk/patterns.md`

**错误处理：**
→ 参考 `shared/error-codes.md`

**通过 WebFetch 获取最新文档：**
→ 参考 `shared/live-sources.md` 获取 URL
```

3. **语言检测逻辑**：自动检测项目使用的编程语言（python/typescript/java/go/ruby/csharp/php/curl），并注入对应的 API 文档

4. **组装逻辑**（`buildPrompt` 函数）：
   - 截取 `SKILL_PROMPT` 到 "Reading Guide" 部分之前
   - 如果检测到语言，注入对应语言的文档和阅读指南
   - 如果未检测到语言，注入所有文档并提示询问用户
   - 保留 "When to Use WebFetch" 和 "Common Pitfalls" 部分
   - 如果有用户参数，追加 `## User Request` 部分

> **注意**: `claudeApiContent.js` 在构建时打包了约 247KB 的 Markdown 字符串（包含 SKILL_PROMPT、SKILL_FILES、SKILL_MODEL_VARS），采用懒加载方式仅在 `/claude-api` 被调用时才加载。支持的语言：python、typescript、java、go、ruby、csharp、php、curl。
