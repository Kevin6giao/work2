# 服务提示词 - 离开摘要（Away Summary）

> **来源路径**: `src/services/awaySummary.ts`
> **用途**: 当用户离开一段时间后返回时，生成1-3句话的会话回顾摘要。作为用户消息注入到对话末尾，使用小模型快速生成"while you were away"卡片内容。

---

## buildAwaySummaryPrompt(memory)

```typescript
function buildAwaySummaryPrompt(memory: string | null): string {
  const memoryBlock = memory
    ? `Session memory (broader context):\n${memory}\n\n`
    : ''
  return `${memoryBlock}The user stepped away and is coming back. Write exactly 1-3 short sentences. Start by stating the high-level task — what they are building or debugging, not implementation details. Next: the concrete next step. Skip status reports and commit recaps.`
}
```

## 中文翻译

```typescript
function buildAwaySummaryPrompt(memory: string | null): string {
  const memoryBlock = memory
    ? `Session memory (broader context):\n${memory}\n\n`
    : ''
  return `${memoryBlock}用户暂时离开后回来了。写恰好 1-3 句简短的话。先陈述高层任务——他们在构建或调试什么，而非实现细节。然后：具体的下一步。跳过状态报告和 commit 回顾。`
}
```

无记忆上下文时的提示词全文：

```
The user stepped away and is coming back. Write exactly 1-3 short sentences. Start by stating the high-level task — what they are building or debugging, not implementation details. Next: the concrete next step. Skip status reports and commit recaps.
```

## 中文翻译

```
用户暂时离开后回来了。写恰好 1-3 句简短的话。先陈述高层任务——他们在构建或调试什么，而非实现细节。然后：具体的下一步。跳过状态报告和 commit 回顾。
```

有记忆上下文时的提示词全文：

```
Session memory (broader context):
{memory content}

The user stepped away and is coming back. Write exactly 1-3 short sentences. Start by stating the high-level task — what they are building or debugging, not implementation details. Next: the concrete next step. Skip status reports and commit recaps.
```

## 中文翻译

```
Session memory（会话记忆，更广泛的上下文）：
{memory content}

用户暂时离开后回来了。写恰好 1-3 句简短的话。先陈述高层任务——他们在构建或调试什么，而非实现细节。然后：具体的下一步。跳过状态报告和 commit 回顾。
```
