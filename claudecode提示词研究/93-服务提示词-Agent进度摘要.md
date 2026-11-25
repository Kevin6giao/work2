# 服务提示词 - Agent 进度摘要（Agent Summary）

> **来源路径**: `src/services/AgentSummary/agentSummary.ts`
> **用途**: Coordinator 模式下，定期（约每30秒）为子 Agent 生成简短的进度摘要（3-5词），用于在 UI 中展示当前子 Agent 正在做什么。摘要通过 fork 子 Agent 的对话上下文生成。

---

## buildSummaryPrompt(previousSummary)

```typescript
function buildSummaryPrompt(previousSummary: string | null): string {
  const prevLine = previousSummary
    ? `\nPrevious: "${previousSummary}" — say something NEW.\n`
    : ''

  return `Describe your most recent action in 3-5 words using present tense (-ing). Name the file or function, not the branch. Do not use tools.
${prevLine}
Good: "Reading runAgent.ts"
Good: "Fixing null check in validate.ts"
Good: "Running auth module tests"
Good: "Adding retry logic to fetchUser"

Bad (past tense): "Analyzed the branch diff"
Bad (too vague): "Investigating the issue"
Bad (too long): "Reviewing full branch diff and AgentTool.tsx integration"
Bad (branch name): "Analyzed adam/background-summary branch diff"`
}
```

## 中文翻译

```typescript
function buildSummaryPrompt(previousSummary: string | null): string {
  const prevLine = previousSummary
    ? `\nPrevious: "${previousSummary}" — say something NEW.\n`
    : ''

  return `用现在时 (-ing) 以 3-5 个词描述你最近的操作。说出文件名或函数名，而非分支名。不要使用工具。
${prevLine}
Good: "Reading runAgent.ts"
Good: "Fixing null check in validate.ts"
Good: "Running auth module tests"
Good: "Adding retry logic to fetchUser"

Bad（过去时）: "Analyzed the branch diff"
Bad（太模糊）: "Investigating the issue"
Bad（太长）: "Reviewing full branch diff and AgentTool.tsx integration"
Bad（分支名）: "Analyzed adam/background-summary branch diff"`
}
```

生成的提示词全文（`previousSummary` 为 `null` 时）：

```
Describe your most recent action in 3-5 words using present tense (-ing). Name the file or function, not the branch. Do not use tools.

Good: "Reading runAgent.ts"
Good: "Fixing null check in validate.ts"
Good: "Running auth module tests"
Good: "Adding retry logic to fetchUser"

Bad (past tense): "Analyzed the branch diff"
Bad (too vague): "Investigating the issue"
Bad (too long): "Reviewing full branch diff and AgentTool.tsx integration"
Bad (branch name): "Analyzed adam/background-summary branch diff"
```

## 中文翻译

```
用现在时 (-ing) 以 3-5 个词描述你最近的操作。说出文件名或函数名，而非分支名。不要使用工具。

Good: "Reading runAgent.ts"
Good: "Fixing null check in validate.ts"
Good: "Running auth module tests"
Good: "Adding retry logic to fetchUser"

Bad（过去时）: "Analyzed the branch diff"
Bad（太模糊）: "Investigating the issue"
Bad（太长）: "Reviewing full branch diff and AgentTool.tsx integration"
Bad（分支名）: "Analyzed adam/background-summary branch diff"
```
