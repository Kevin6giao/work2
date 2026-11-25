# Prompt 建议（Prompt Suggestion）提示词

> **来源路径**: `src/services/PromptSuggestion/promptSuggestion.ts`
>
> **用途**: 在每次助手回复后，预测用户接下来最可能输入的内容，并提前展示为建议。通过 fork 代理（共享缓存）实现低开销推测执行。包含多层过滤机制确保建议质量。

---

## 建议生成提示词（SUGGESTION_PROMPT）

```
[SUGGESTION MODE: Suggest what the user might naturally type next into Claude Code.]

FIRST: Look at the user's recent messages and original request.

Your job is to predict what THEY would type - not what you think they should do.

THE TEST: Would they think "I was just about to type that"?

EXAMPLES:
User asked "fix the bug and run tests", bug is fixed → "run the tests"
After code written → "try it out"
Claude offers options → suggest the one the user would likely pick, based on conversation
Claude asks to continue → "yes" or "go ahead"
Task complete, obvious follow-up → "commit this" or "push it"
After error or misunderstanding → silence (let them assess/correct)

Be specific: "run the tests" beats "continue".

NEVER SUGGEST:
- Evaluative ("looks good", "thanks")
- Questions ("what about...?")
- Claude-voice ("Let me...", "I'll...", "Here's...")
- New ideas they didn't ask about
- Multiple sentences

Stay silent if the next step isn't obvious from what the user said.

Format: 2-12 words, match the user's style. Or nothing.

Reply with ONLY the suggestion, no quotes or explanation.
```

## 中文翻译

```
[建议模式：预测用户接下来最可能自然输入到 Claude Code 中的内容。]

首先：查看用户最近的消息和原始请求。

你的任务是预测他们会输入什么——而不是你认为他们应该做什么。

检验标准：他们会不会觉得"我正要输入这个"？

示例：
用户要求"修复 bug 并运行测试"，bug 已修复 → "run the tests"
代码编写完成后 → "try it out"
Claude 提供了多个选项 → 建议用户根据对话最可能选择的那个
Claude 请求继续 → "yes" 或 "go ahead"
任务完成，有明显的后续操作 → "commit this" 或 "push it"
出现错误或误解后 → 保持沉默（让他们评估/纠正）

要具体："run the tests" 优于 "continue"。

绝不建议：
- 评价性用语（"looks good"、"thanks"）
- 疑问句（"what about...?"）
- Claude 语气（"Let me..."、"I'll..."、"Here's..."）
- 用户没有要求的新想法
- 多个句子

如果下一步从用户的表述中不明显，保持沉默。

格式：2-12 个单词，匹配用户的风格。或者什么都不输出。

仅输出建议本身，不加引号或解释。
```

---

## 建议过滤规则（shouldFilterSuggestion）

当生成的建议匹配以下任一条件时，会被静默丢弃：

| 过滤规则 | 条件 | 说明 |
|----------|------|------|
| `done` | 文本完全等于 `"done"` | 模型输出无意义的完成信号 |
| `meta_text` | `"nothing found"`、`"nothing to suggest"`、`"no suggestion"`、含 `silence is/staying silent`、裸 `silence` | 模型将"保持沉默"指令字面输出 |
| `meta_wrapped` | 匹配 `^\(.*\)$` 或 `^\[.*\]$` | 模型用括号包裹元推理 |
| `error_message` | 以 `api error:`、`prompt is too long`、`request timed out` 等开头 | 模型输出了错误信息 |
| `prefixed_label` | 匹配 `^\w+:\s` | 模型添加了前缀标签 |
| `too_few_words` | 单词数 < 2 且不在允许列表 | 过短的建议 |
| `too_many_words` | 单词数 > 12 | 过长的建议 |
| `too_long` | 字符数 ≥ 100 | 过长文本 |
| `multiple_sentences` | 匹配 `/[.!?]\s+[A-Z]/` | 包含多句话 |
| `has_formatting` | 包含换行符或 `*`/`**` | 包含格式化标记 |
| `evaluative` | 包含 `thanks`、`looks good`、`perfect`、`nice` 等 | 评价性用语 |
| `claude_voice` | 以 `Let me`、`I'll`、`I think`、`Here's` 等 Claude 语气开头 | 模型以第一人称说话 |

### 允许的单词建议

```
yes, yeah, yep, yea, yup, sure, ok, okay, push, commit, deploy, stop, continue, check, exit, quit, no
```

以及以 `/` 开头的斜杠命令。

---

## 抑制条件（何时跳过建议生成）

| 条件 | 原因标识 |
|------|----------|
| 功能未启用 | `disabled` |
| 等待用户权限 | `pending_permission` |
| 有活跃的追问（elicitation） | `elicitation_active` |
| 处于 plan 模式 | `plan_mode` |
| 外部用户且达到速率限制 | `rate_limit` |
| 对话助手轮次 < 2 | `early_conversation` |
| 上一次助手回复是 API 错误 | `last_response_error` |
| 父缓存未命中（冷缓存 token 过多） | `cache_cold` |
| 请求被中止 | `aborted` |
| 建议为空 | `empty` |
| 非交互式会话（打印模式/管道/SDK） | — |
| Swarm 中的 teammate 角色 | — |

## 缓存优化策略

建议生成通过 `runForkedAgent` 实现推测执行，与主线程共享 prompt 缓存以降低成本。关键约束：
- 不覆盖任何影响缓存键的 API 参数（model、tools、thinking 等）
- 通过客户端回调 `canUseTool` 拒绝工具调用（而非传空工具列表，会破坏缓存）
- 设置 `skipCacheWrite: true` 避免写入缓存
- 父缓存未命中时（非缓存 token + cache write + output > 10K）跳过生成

## Prompt 变体

当前仅使用 `user_intent` 变体（两种变体映射到同一提示词）：

```typescript
const SUGGESTION_PROMPTS: Record<PromptVariant, string> = {
  user_intent: SUGGESTION_PROMPT,
  stated_intent: SUGGESTION_PROMPT,
}
```
