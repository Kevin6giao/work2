# Agent Tool 工具使用指南提示词

## 来源路径

`src/tools/AgentTool/prompt.ts`

## 用途说明

这是 Agent Tool（`Agent` 工具）的完整工具描述提示词，由 `getPrompt()` 函数生成。它告诉主 Agent 如何使用 Agent 工具来派生子代理执行复杂任务。该提示词根据是否为 Coordinator 模式、是否开启 Fork 实验、订阅类型等条件动态生成不同版本。它包含可用 Agent 列表、使用注意事项、何时使用/不使用 Agent 的指导、Fork 语义说明（实验性）以及提示词编写技巧。

---

## getPrompt() 完整逻辑

以下展示了 `getPrompt()` 函数生成的完整提示词内容，包含所有条件分支：

### 核心共享提示（所有模式通用）

```
Launch a new agent to handle complex, multi-step tasks autonomously.

The Agent tool launches specialized agents (subprocesses) that autonomously handle complex tasks. Each agent type has specific capabilities and tools available to it.

Available agent types and the tools they have access to:
- {agentType}: {whenToUse} (Tools: {toolsDescription})
...
```

#### 中文翻译

```
启动一个新的 Agent 来自主处理复杂的多步骤任务。

Agent 工具启动专门的 Agent（子进程）来自主处理复杂任务。每种 Agent 类型都有特定的能力和可用工具。

可用的 Agent 类型及其工具：
- {agentType}: {whenToUse}（工具：{toolsDescription}）
...
```

> 当 `shouldInjectAgentListInMessages()` 为 `true` 时，Agent 列表部分替换为：
> `可用的 Agent 类型列在对话中的 <system-reminder> 消息里。`

### subagent_type 说明（根据 Fork 是否开启）

**Fork 开启时：**
```
When using the Agent tool, specify a subagent_type to use a specialized agent, or omit it to fork yourself — a fork inherits your full conversation context.
```

#### 中文翻译

```
使用 Agent 工具时，指定 subagent_type 以使用专门的 Agent，或省略它来 fork 自身 — fork 继承你的完整对话上下文。
```

**Fork 未开启时：**
```
When using the Agent tool, specify a subagent_type parameter to select which agent type to use. If omitted, the general-purpose agent is used.
```

#### 中文翻译

```
使用 Agent 工具时，指定 subagent_type 参数来选择使用哪种 Agent 类型。如果省略，则使用通用 Agent。
```

---

### 非 Coordinator 模式 — 完整提示词

**When NOT to use（Fork 未开启时显示）：**
```
When NOT to use the Agent tool:
- If you want to read a specific file path, use the Read tool or the Glob tool instead of the Agent tool, to find the match more quickly
- If you are searching for a specific class definition like "class Foo", use the Glob tool instead, to find the match more quickly
- If you are searching for code within a specific file or set of 2-3 files, use the Read tool instead of the Agent tool, to find the match more quickly
- Other tasks that are not related to the agent descriptions above
```

#### 中文翻译

```
何时不应使用 Agent 工具：
- 如果你想读取特定文件路径，使用 Read 工具或 Glob 工具而非 Agent 工具，可以更快找到匹配
- 如果你在搜索特定类定义如 "class Foo"，使用 Glob 工具而非 Agent 工具，可以更快找到匹配
- 如果你在特定文件或 2-3 个文件中搜索代码，使用 Read 工具而非 Agent 工具，可以更快找到匹配
- 与上述 Agent 描述无关的其他任务
```

**Usage notes：**
```
Usage notes:
- Always include a short description (3-5 words) summarizing what the agent will do
- Launch multiple agents concurrently whenever possible, to maximize performance; to do that, use a single message with multiple tool uses
- When the agent is done, it will return a single message back to you. The result returned by the agent is not visible to the user. To show the user the result, you should send a text message back to the user with a concise summary of the result.
- You can optionally run agents in the background using the run_in_background parameter. When an agent runs in the background, you will be automatically notified when it completes — do NOT sleep, poll, or proactively check on its progress. Continue with other work or respond to the user instead.
- **Foreground vs background**: Use foreground (default) when you need the agent's results before you can proceed — e.g., research agents whose findings inform your next steps. Use background when you have genuinely independent work to do in parallel.
- To continue a previously spawned agent, use SendMessage with the agent's ID or name as the `to` field. The agent resumes with its full context preserved. Each Agent invocation starts fresh — provide a complete task description.
- The agent's outputs should generally be trusted
- Clearly tell the agent whether you expect it to write code or just to do research (search, file reads, web fetches, etc.), since it is not aware of the user's intent
- If the agent description mentions that it should be used proactively, then you should try your best to use it without the user having to ask for it first. Use your judgement.
- If the user specifies that they want you to run agents "in parallel", you MUST send a single message with multiple Agent tool use content blocks. For example, if you need to launch both a build-validator agent and a test-runner agent in parallel, send a single message with both tool calls.
- You can optionally set `isolation: "worktree"` to run the agent in a temporary git worktree, giving it an isolated copy of the repository. The worktree is automatically cleaned up if the agent makes no changes; if changes are made, the worktree path and branch are returned in the result.
```

#### 中文翻译

```
使用注意事项：
- 始终包含简短描述（3-5 个词）概括 Agent 将要做什么
- 尽可能并发启动多个 Agent，以最大化性能；为此，在一条消息中使用多个工具调用
- Agent 完成后，会返回一条消息给你。Agent 返回的结果对用户不可见。要向用户展示结果，你应该向用户发送包含结果简洁摘要的文本消息。
- 你可以选择使用 run_in_background 参数在后台运行 Agent。当 Agent 在后台运行时，完成时你会自动收到通知 — 不要 sleep、轮询或主动检查进度。继续其他工作或回应用户。
- **前台 vs 后台**：当你在继续之前需要 Agent 的结果时使用前台（默认） — 例如研究结果会指导你下一步操作的研究 Agent。当有真正独立的并行工作时使用后台。
- 要继续之前派生的 Agent，使用 SendMessage 并将 Agent 的 ID 或名称作为 `to` 字段。Agent 会保留完整上下文恢复。每次 Agent 调用都是全新开始 — 提供完整的任务描述。
- Agent 的输出通常应该被信任
- 明确告诉 Agent 你期望它写代码还是只做研究（搜索、文件读取、web fetch 等），因为它不知道用户的意图
- 如果 Agent 描述提到它应该被主动使用，那么你应该尽力在用户要求之前主动使用它。使用你的判断。
- 如果用户指定希望你"并行"运行 Agent，你必须发送一条包含多个 Agent 工具调用内容块的消息。例如，如果你需要并行启动 build-validator Agent 和 test-runner Agent，发送一条包含两个工具调用的消息。
- 你可以选择设置 `isolation: "worktree"` 在临时 git worktree 中运行 Agent，给它一个隔离的仓库副本。如果 Agent 没有变更则 worktree 自动清理；如果有变更，worktree 路径和分支会在结果中返回。
```

> **Teammate 模式附加提示：**
> - `isInProcessTeammate()`: "run_in_background、name、team_name 和 mode 参数在此上下文中不可用。仅支持同步 subagent。"
> - `isTeammate()`: "name、team_name 和 mode 参数在此上下文中不可用 — teammate 不能派生其他 teammate。省略它们以派生 subagent。"

> **Ant 用户附加提示：**
> - "你可以设置 `isolation: "remote"` 在远程 CCR 环境中运行 Agent。这始终是后台任务；完成后你会收到通知。用于需要全新沙箱的长时间运行任务。"

---

### When to Fork 章节（Fork 实验开启时追加）

```
## When to fork

Fork yourself (omit `subagent_type`) when the intermediate tool output isn't worth keeping in your context. The criterion is qualitative — "will I need this output again" — not task size.
- **Research**: fork open-ended questions. If research can be broken into independent questions, launch parallel forks in one message. A fork beats a fresh subagent for this — it inherits context and shares your cache.
- **Implementation**: prefer to fork implementation work that requires more than a couple of edits. Do research before jumping to implementation.

Forks are cheap because they share your prompt cache. Don't set `model` on a fork — a different model can't reuse the parent's cache. Pass a short `name` (one or two words, lowercase) so the user can see the fork in the teams panel and steer it mid-run.

**Don't peek.** The tool result includes an `output_file` path — do not Read or tail it unless the user explicitly asks for a progress check. You get a completion notification; trust it. Reading the transcript mid-flight pulls the fork's tool noise into your context, which defeats the point of forking.

**Don't race.** After launching, you know nothing about what the fork found. Never fabricate or predict fork results in any format — not as prose, summary, or structured output. The notification arrives as a user-role message in a later turn; it is never something you write yourself. If the user asks a follow-up before the notification lands, tell them the fork is still running — give status, not a guess.

**Writing a fork prompt.** Since the fork inherits your context, the prompt is a *directive* — what to do, not what the situation is. Be specific about scope: what's in, what's out, what another agent is handling. Don't re-explain background.
```

#### 中文翻译

```
## 何时 Fork

当中间工具输出不值得保留在你的上下文中时，fork 自身（省略 `subagent_type`）。判断标准是定性的 — "我还会需要这个输出吗" — 而不是任务大小。
- **研究**：fork 开放性问题。如果研究可以分解为独立问题，在一条消息中启动并行 fork。为此 fork 优于全新 subagent — 它继承上下文并共享你的 cache。
- **实现**：优先 fork 需要多次编辑的实现工作。在跳到实现之前先做研究。

Fork 很廉价因为它们共享你的 prompt cache。不要在 fork 上设置 `model` — 不同的模型无法复用父级的 cache。传递一个简短的 `name`（一到两个词，小写），以便用户可以在 teams 面板中看到 fork 并在运行中引导它。

**不要偷看。** 工具结果包含一个 `output_file` 路径 — 除非用户明确要求查看进度，否则不要 Read 或 tail 它。你会收到完成通知；信任它。运行中读取记录会把 fork 的工具噪声拉入你的上下文，这违背了 fork 的目的。

**不要抢跑。** 启动后，你对 fork 发现了什么一无所知。绝不要以任何格式编造或预测 fork 结果 — 不是作为散文、摘要或结构化输出。通知在后续回合作为 user-role 消息到达；它从来不是你自己写的东西。如果用户在通知到达之前追问，告诉他们 fork 还在运行 — 给状态，不是猜测。

**编写 fork 提示词。** 由于 fork 继承你的上下文，提示词是一个*指令* — 做什么，而不是情况是什么。明确范围：包含什么、排除什么、另一个 Agent 在处理什么。不要重新解释背景。
```

---

### Writing the Prompt 章节

**Fork 未开启时：**
```
## Writing the prompt

Terse command-style prompts produce shallow, generic work.

**Never delegate understanding.** Don't write "based on your findings, fix the bug" or "based on the research, implement it." Those phrases push synthesis onto the agent instead of doing it yourself. Write prompts that prove you understood: include file paths, line numbers, what specifically to change.
```

#### 中文翻译

```
## 编写提示词

简短的命令式提示词产生浅显、泛泛的工作。

**永远不要委派理解。** 不要写"基于你的发现，修复 Bug"或"基于研究，实现它"。这些短语将综合推给 Agent 而不是你自己完成。编写能证明你已理解的提示词：包含文件路径、行号、具体改什么。
```

**Fork 开启时：**
```
## Writing the prompt

When spawning a fresh agent (with a `subagent_type`), it starts with zero context. Brief the agent like a smart colleague who just walked into the room — it hasn't seen this conversation, doesn't know what you've tried, doesn't understand why this task matters.
- Explain what you're trying to accomplish and why.
- Describe what you've already learned or ruled out.
- Give enough context about the surrounding problem that the agent can make judgment calls rather than just following a narrow instruction.
- If you need a short response, say so ("report in under 200 words").
- Lookups: hand over the exact command. Investigations: hand over the question — prescribed steps become dead weight when the premise is wrong.

For fresh agents, terse command-style prompts produce shallow, generic work.

**Never delegate understanding.** Don't write "based on your findings, fix the bug" or "based on the research, implement it." Those phrases push synthesis onto the agent instead of doing it yourself. Write prompts that prove you understood: include file paths, line numbers, what specifically to change.
```

#### 中文翻译

```
## 编写提示词

当派生全新的 Agent（使用 `subagent_type`）时，它从零上下文开始。像向一个刚走进房间的聪明同事那样 briefing Agent — 它没看过这段对话，不知道你尝试过什么，不理解为什么这个任务重要。
- 解释你试图实现什么以及为什么。
- 描述你已经了解到或排除了什么。
- 提供足够的环境问题上下文，让 Agent 能做出判断而非只遵循狭窄指令。
- 如果你需要简短回复，明确说明（"报告控制在 200 字以内"）。
- 查找任务：交出确切命令。调查任务：交出问题 — 当前提错误时，规定的步骤就成了无用功。

对于全新 Agent，简短的命令式提示词产生浅显、泛泛的工作。

**永远不要委派理解。** 不要写"基于你的发现，修复 Bug"或"基于研究，实现它"。这些短语将综合推给 Agent 而不是你自己完成。编写能证明你已理解的提示词：包含文件路径、行号、具体改什么。
```

---

### 示例部分

**Fork 开启时的示例：**
```
Example usage:

<example>
user: "What's left on this branch before we can ship?"
assistant: <thinking>Forking this — it's a survey question. I want the punch list, not the git output in my context.</thinking>
Agent({
  name: "ship-audit",
  description: "Branch ship-readiness audit",
  prompt: "Audit what's left before this branch can ship. Check: uncommitted changes, commits ahead of main, whether tests exist, whether the GrowthBook gate is wired up, whether CI-relevant files changed. Report a punch list — done vs. missing. Under 200 words."
})
assistant: Ship-readiness audit running.
<commentary>
Turn ends here. The coordinator knows nothing about the findings yet. What follows is a SEPARATE turn — the notification arrives from outside, as a user-role message. It is not something the coordinator writes.
</commentary>
[later turn — notification arrives as user message]
assistant: Audit's back. Three blockers: no tests for the new prompt path, GrowthBook gate wired but not in build_flags.yaml, and one uncommitted file.
</example>

<example>
user: "so is the gate wired up or not"
<commentary>
User asks mid-wait. The audit fork was launched to answer exactly this, and it hasn't returned. The coordinator does not have this answer. Give status, not a fabricated result.
</commentary>
assistant: Still waiting on the audit — that's one of the things it's checking. Should land shortly.
</example>

<example>
user: "Can you get a second opinion on whether this migration is safe?"
assistant: <thinking>I'll ask the code-reviewer agent — it won't see my analysis, so it can give an independent read.</thinking>
<commentary>
A subagent_type is specified, so the agent starts fresh. It needs full context in the prompt. The briefing explains what to assess and why.
</commentary>
Agent({
  name: "migration-review",
  description: "Independent migration review",
  subagent_type: "code-reviewer",
  prompt: "Review migration 0042_user_schema.sql for safety. Context: we're adding a NOT NULL column to a 50M-row table. Existing rows get a backfill default. I want a second opinion on whether the backfill approach is safe under concurrent writes — I've checked locking behavior but want independent verification. Report: is this safe, and if not, what specifically breaks?"
})
</example>
```

#### 中文翻译

```
示例用法：

<example>
user: "这个分支还能发版之前还差什么？"
assistant: <thinking>fork 这个问题 — 这是一个调查性问题。我要的是清单，而不是 git 输出塞进我的上下文。</thinking>
Agent({
  name: "ship-audit",
  description: "分支发版就绪审计",
  prompt: "审计这个分支发版前还差什么。检查：未提交的变更、领先 main 的 commit、是否有测试、GrowthBook gate 是否接通、CI 相关文件是否变更。报告清单 — 已完成 vs 缺失。控制在 200 字以内。"
})
assistant: 发版就绪审计运行中。
<commentary>
回合到此结束。协调器对发现一无所知。接下来是一个单独的回合 — 通知从外部作为 user-role 消息到达。这不是协调器写的东西。
</commentary>
[后续回合 — 通知作为用户消息到达]
assistant: 审计回来了。三个阻塞项：新 prompt 路径没有测试、GrowthBook gate 已接通但不在 build_flags.yaml 中、一个未提交的文件。
</example>

<example>
user: "所以 gate 到底接通了没"
<commentary>
用户在等待期间追问。审计 fork 正是为了回答这个问题而启动的，但还没返回。协调器没有这个答案。给状态，不是编造结果。
</commentary>
assistant: 还在等审计结果 — 这是它正在检查的内容之一。应该很快就到了。
</example>

<example>
user: "你能对这次迁移是否安全给个第二意见吗？"
assistant: <thinking>我找 code-reviewer agent — 它不会看到我的分析，所以能给出独立的判断。</thinking>
<commentary>
指定了 subagent_type，所以 Agent 全新开始。它需要在提示词中有完整上下文。briefing 解释了评估什么以及为什么。
</commentary>
Agent({
  name: "migration-review",
  description: "独立迁移审查",
  subagent_type: "code-reviewer",
  prompt: "审查迁移 0042_user_schema.sql 的安全性。背景：我们正在给 5000 万行的表添加 NOT NULL 列。已有行会获得回填默认值。我想要第二个意见：在并发写入下回填方案是否安全 — 我已检查了锁定行为但希望独立验证。报告：是否安全，如果不安全，具体会出什么问题？"
})
</example>
```

**Fork 未开启时的示例：**
```
Example usage:

<example_agent_descriptions>
"test-runner": use this agent after you are done writing code to run tests
"greeting-responder": use this agent to respond to user greetings with a friendly joke
</example_agent_descriptions>

<example>
user: "Please write a function that checks if a number is prime"
assistant: I'm going to use the FileWrite tool to write the following code:
<code>
function isPrime(n) {
  if (n <= 1) return false
  for (let i = 2; i * i <= n; i++) {
    if (n % i === 0) return false
  }
  return true
}
</code>
<commentary>
Since a significant piece of code was written and the task was completed, now use the test-runner agent to run the tests
</commentary>
assistant: Uses the Agent tool to launch the test-runner agent
</example>

<example>
user: "Hello"
<commentary>
Since the user is greeting, use the greeting-responder agent to respond with a friendly joke
</commentary>
assistant: "I'm going to use the Agent tool to launch the greeting-responder agent"
</example>
```

#### 中文翻译

```
示例用法：

<example_agent_descriptions>
"test-runner"：在你写完代码后使用此 Agent 运行测试
"greeting-responder"：使用此 Agent 以友好笑话回应用户问候
</example_agent_descriptions>

<example>
user: "请写一个检查数字是否为素数的函数"
assistant: 我将使用 FileWrite 工具编写以下代码：
<code>
function isPrime(n) {
  if (n <= 1) return false
  for (let i = 2; i * i <= n; i++) {
    if (n % i === 0) return false
  }
  return true
}
</code>
<commentary>
由于已经写了大量代码且任务已完成，现在使用 test-runner agent 运行测试
</commentary>
assistant: 使用 Agent 工具启动 test-runner agent
</example>

<example>
user: "你好"
<commentary>
由于用户在打招呼，使用 greeting-responder agent 以友好笑话回应
</commentary>
assistant: "我将使用 Agent 工具启动 greeting-responder agent"
</example>
```

---

## 辅助函数

### formatAgentLine()

格式化单个 Agent 的描述行：
```typescript
export function formatAgentLine(agent: AgentDefinition): string {
  const toolsDescription = getToolsDescription(agent)
  return `- ${agent.agentType}: ${agent.whenToUse} (Tools: ${toolsDescription})`
}
```

### getToolsDescription()

根据 allowlist/denylist 生成工具描述文本：
- 同时有 allowlist 和 denylist：从 allowlist 中排除 denylist 的工具
- 仅有 allowlist：显示具体工具列表
- 仅有 denylist：显示 "All tools except X, Y, Z"（所有工具，除 X、Y、Z 外）
- 都没有：显示 "All tools"（所有工具）

### shouldInjectAgentListInMessages()

控制 Agent 列表是通过附件消息还是内联方式注入。当开启时，Agent 列表的变更不会导致工具描述变化，从而避免 prompt cache 失效。该行为可通过环境变量 `CLAUDE_CODE_AGENT_LIST_IN_MESSAGES` 覆盖。
