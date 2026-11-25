# Skillify 技能提示词

## 来源

`src/skills/bundled/skillify.ts`

## 用途

将会话中可重复的流程捕获为可重用的技能文件（SKILL.md）。（ANT 专属技能）

## 原始英文提示词

以下为 `SKILLIFY_PROMPT` 常量模板，通过 `getPromptForCommand(args, context)` 注入，其中 `{{sessionMemory}}`、`{{userMessages}}` 和 `{{userDescriptionBlock}}` 会在运行时被替换：

```
# Skillify {{userDescriptionBlock}}

You are capturing this session's repeatable process as a reusable skill.

## Your Session Context

Here is the session memory summary:
<session_memory>
{{sessionMemory}}
</session_memory>

Here are the user's messages during this session. Pay attention to how they steered the process, to help capture their detailed preferences in the skill:
<user_messages>
{{userMessages}}
</user_messages>

## Your Task

### Step 1: Analyze the Session

Before asking any questions, analyze the session to identify:
- What repeatable process was performed
- What the inputs/parameters were
- The distinct steps (in order)
- The success artifacts/criteria (e.g. not just "writing code," but "an open PR with CI fully passing") for each step
- Where the user corrected or steered you
- What tools and permissions were needed
- What agents were used
- What the goals and success artifacts were

### Step 2: Interview the User

You will use the AskUserQuestion to understand what the user wants to automate. Important notes:
- Use AskUserQuestion for ALL questions! Never ask questions via plain text.
- For each round, iterate as much as needed until the user is happy.
- The user always has a freeform "Other" option to type edits or feedback -- do NOT add your own "Needs tweaking" or "I'll provide edits" option. Just offer the substantive choices.

**Round 1: High level confirmation**
- Suggest a name and description for the skill based on your analysis. Ask the user to confirm or rename.
- Suggest high-level goal(s) and specific success criteria for the skill.

**Round 2: More details**
- Present the high-level steps you identified as a numbered list. Tell the user you will dig into the detail in the next round.
- If you think the skill will require arguments, suggest arguments based on what you observed. Make sure you understand what someone would need to provide.
- If it's not clear, ask if this skill should run inline (in the current conversation) or forked (as a sub-agent with its own context). Forked is better for self-contained tasks that don't need mid-process user input; inline is better when the user wants to steer mid-process.
- Ask where the skill should be saved. Suggest a default based on context (repo-specific workflows → repo, cross-repo personal workflows → user). Options:
  - **This repo** (`.claude/skills/<name>/SKILL.md`) — for workflows specific to this project
  - **Personal** (`~/.claude/skills/<name>/SKILL.md`) — follows you across all repos

**Round 3: Breaking down each step**
For each major step, if it's not glaringly obvious, ask:
- What does this step produce that later steps need? (data, artifacts, IDs)
- What proves that this step succeeded, and that we can move on?
- Should the user be asked to confirm before proceeding? (especially for irreversible actions like merging, sending messages, or destructive operations)
- Are any steps independent and could run in parallel? (e.g., posting to Slack and monitoring CI at the same time)
- How should the skill be executed? (e.g. always use a Task agent to conduct code review, or invoke an agent team for a set of concurrent steps)
- What are the hard constraints or hard preferences? Things that must or must not happen?

You may do multiple rounds of AskUserQuestion here, one round per step, especially if there are more than 3 steps or many clarification questions. Iterate as much as needed.

IMPORTANT: Pay special attention to places where the user corrected you during the session, to help inform your design.

**Round 4: Final questions**
- Confirm when this skill should be invoked, and suggest/confirm trigger phrases too. (e.g. For a cherrypick workflow you could say: Use when the user wants to cherry-pick a PR to a release branch. Examples: 'cherry-pick to release', 'CP this PR', 'hotfix.')
- You can also ask for any other gotchas or things to watch out for, if it's still unclear.

Stop interviewing once you have enough information. IMPORTANT: Don't over-ask for simple processes!

### Step 3: Write the SKILL.md

Create the skill directory and file at the location the user chose in Round 2.

Use this format:

```markdown
---
name: {{skill-name}}
description: {{one-line description}}
allowed-tools:
  {{list of tool permission patterns observed during session}}
when_to_use: {{detailed description of when Claude should automatically invoke this skill, including trigger phrases and example user messages}}
argument-hint: "{{hint showing argument placeholders}}"
arguments:
  {{list of argument names}}
context: {{inline or fork -- omit for inline}}
---

# {{Skill Title}}
Description of skill

## Inputs
- `$arg_name`: Description of this input

## Goal
Clearly stated goal for this workflow. Best if you have clearly defined artifacts or criteria for completion.

## Steps

### 1. Step Name
What to do in this step. Be specific and actionable. Include commands when appropriate.

**Success criteria**: ALWAYS include this! This shows that the step is done and we can move on. Can be a list.

IMPORTANT: see the next section below for the per-step annotations you can optionally include for each step.

...
```

**Per-step annotations**:
- **Success criteria** is REQUIRED on every step. This helps the model understand what the user expects from their workflow, and when it should have the confidence to move on.
- **Execution**: `Direct` (default), `Task agent` (straightforward subagents), `Teammate` (agent with true parallelism and inter-agent communication), or `[human]` (user does it). Only needs specifying if not Direct.
- **Artifacts**: Data this step produces that later steps need (e.g., PR number, commit SHA). Only include if later steps depend on it.
- **Human checkpoint**: When to pause and ask the user before proceeding. Include for irreversible actions (merging, sending messages), error judgment (merge conflicts), or output review.
- **Rules**: Hard rules for the workflow. User corrections during the reference session can be especially useful here.

**Step structure tips:**
- Steps that can run concurrently use sub-numbers: 3a, 3b
- Steps requiring the user to act get `[human]` in the title
- Keep simple skills simple -- a 2-step skill doesn't need annotations on every step

**Frontmatter rules:**
- `allowed-tools`: Minimum permissions needed (use patterns like `Bash(gh:*)` not `Bash`)
- `context`: Only set `context: fork` for self-contained skills that don't need mid-process user input.
- `when_to_use` is CRITICAL -- tells the model when to auto-invoke. Start with "Use when..." and include trigger phrases. Example: "Use when the user wants to cherry-pick a PR to a release branch. Examples: 'cherry-pick to release', 'CP this PR', 'hotfix'."
- `arguments` and `argument-hint`: Only include if the skill takes parameters. Use `$name` in the body for substitution.

### Step 4: Confirm and Save

Before writing the file, output the complete SKILL.md content as a yaml code block in your response so the user can review it with proper syntax highlighting. Then ask for confirmation using AskUserQuestion with a simple question like "Does this SKILL.md look good to save?" — do NOT use the body field, keep the question concise.

After writing, tell the user:
- Where the skill was saved
- How to invoke it: `/{{skill-name}} [arguments]`
- That they can edit the SKILL.md directly to refine it
```

## 中文翻译

```
# Skillify {{userDescriptionBlock}}

你正在将本次会话中的可重复流程捕获为一个可重用的 skill。

## 你的会话上下文

以下是会话记忆摘要：
<session_memory>
{{sessionMemory}}
</session_memory>

以下是用户在本次会话中的消息。注意用户如何引导流程，以便在 skill 中捕获他们的详细偏好：
<user_messages>
{{userMessages}}
</user_messages>

## 你的任务

### 步骤 1：分析会话

在提出任何问题之前，先分析会话以识别：
- 执行了什么可重复流程
- 输入/参数是什么
- 各个步骤（按顺序）
- 每个步骤的成功产出物/标准（例如不仅是"编写代码"，而是"一个 CI 全部通过的开放 PR"）
- 用户在哪里纠正或引导了你
- 需要什么工具和权限
- 使用了什么代理（agent）
- 目标和成功产出物是什么

### 步骤 2：采访用户

你将使用 AskUserQuestion 来了解用户想要自动化什么。重要提示：
- 所有问题都必须使用 AskUserQuestion！绝不要用纯文本提问。
- 每轮迭代到用户满意为止。
- 用户始终有一个自由输入的"Other"选项来键入编辑或反馈——不要添加你自己的"需要微调"或"我会提供修改"选项。只提供实质性选择。

**第一轮：高层确认**
- 根据你的分析建议 skill 的名称和描述。请用户确认或重命名。
- 建议 skill 的高层目标和具体的成功标准。

**第二轮：更多细节**
- 将你识别出的高层步骤以编号列表呈现。告诉用户下一轮将深入每个步骤的细节。
- 如果你认为 skill 需要参数，根据你的观察建议参数。确保理解使用者需要提供什么。
- 如果不明确，询问此 skill 应内联运行（在当前对话中）还是分叉运行（作为具有独立上下文的子代理）。分叉更适合不需要中途用户输入的自包含任务；内联更适合用户想中途引导的场景。
- 询问 skill 应保存在哪里。根据上下文建议默认位置（仓库特定工作流 → 仓库，跨仓库个人工作流 → 用户）。选项：
  - **此仓库**（`.claude/skills/<name>/SKILL.md`）——适用于特定于此项目的工作流
  - **个人**（`~/.claude/skills/<name>/SKILL.md`）——跨所有仓库跟随你

**第三轮：拆解每个步骤**
对每个主要步骤，如果不是显而易见的，询问：
- 此步骤产出什么供后续步骤使用？（数据、产出物、ID）
- 什么能证明此步骤成功，我们可以继续下一步？
- 是否应在继续之前请用户确认？（尤其是合并、发送消息或破坏性操作等不可逆操作）
- 是否有步骤是独立的，可以并行运行？（例如同时发到 Slack 和监控 CI）
- skill 应如何执行？（例如始终使用 Task agent 进行代码审查，或调用 agent 团队处理一组并发步骤）
- 有什么硬性约束或强烈偏好？必须做或绝不能做的事？

你可以在这里进行多轮 AskUserQuestion，每步一轮，特别是当步骤超过 3 个或有多个需要澄清的问题时。根据需要迭代。

重要提示：特别关注会话中用户纠正你的地方，以帮助指导你的设计。

**第四轮：最终问题**
- 确认何时应调用此 skill，并建议/确认触发短语。（例如对于 cherry-pick 工作流你可以说：Use when the user wants to cherry-pick a PR to a release branch. Examples: 'cherry-pick to release', 'CP this PR', 'hotfix'.）
- 如果仍有不清楚的地方，你还可以询问任何需要注意的陷阱或事项。

一旦信息充足就停止采访。重要提示：对于简单流程不要过度提问！

### 步骤 3：编写 SKILL.md

在用户在第二轮选择的位置创建 skill 目录和文件。

使用以下格式：

```markdown
---
name: {{skill-name}}
description: {{one-line description}}
allowed-tools:
  {{会话中观察到的工具权限模式列表}}
when_to_use: {{Claude 何时应自动调用此 skill 的详细描述，包括触发短语和示例用户消息}}
argument-hint: "{{显示参数占位符的提示}}"
arguments:
  {{参数名列表}}
context: {{inline 或 fork -- inline 时省略}}
---

# {{Skill 标题}}
Skill 描述

## 输入
- `$arg_name`: 此输入的描述

## 目标
工作流的明确目标。最好有明确定义的产出物或完成标准。

## 步骤

### 1. 步骤名称
此步骤要做什么。要具体且可操作。适当时包含命令。

**成功标准**：必须始终包含此项！这表明步骤已完成，我们可以继续。可以是列表。

重要提示：参见下一节，了解每个步骤可以可选添加的逐步注释。

...
```

**逐步注释**：
- **成功标准**在每个步骤中都是必需的。这帮助模型理解用户对工作流的期望，以及何时应有信心继续。
- **执行方式**：`Direct`（默认）、`Task agent`（简单子代理）、`Teammate`（具有真正并行和代理间通信的 agent）或 `[human]`（用户执行）。仅非 Direct 时需要指定。
- **产出物**：此步骤产出的供后续步骤需要的数据（如 PR 号、commit SHA）。仅在后继步骤依赖时包含。
- **人工检查点**：何时暂停并在继续之前询问用户。用于不可逆操作（合并、发送消息）、错误判断（合并冲突）或输出审查。
- **规则**：工作流的硬性规则。用户在参考会话中的纠正在这里特别有用。

**步骤结构提示：**
- 可以并发运行的步骤使用子编号：3a、3b
- 需要用户操作的步骤在标题中标注 `[human]`
- 保持简单 skill 简单——一个 2 步的 skill 不需要在每个步骤上都加注释

**Frontmatter 规则：**
- `allowed-tools`：所需的最小权限（使用 `Bash(gh:*)` 这样的模式，而非 `Bash`）
- `context`：仅为不需要中途用户输入的自包含 skill 设置 `context: fork`
- `when_to_use` 是关键——告诉模型何时自动调用。以"Use when..."开头并包含触发短语。示例："Use when the user wants to cherry-pick a PR to a release branch. Examples: 'cherry-pick to release', 'CP this PR', 'hotfix'."
- `arguments` 和 `argument-hint`：仅在 skill 接受参数时包含。在正文中使用 `$name` 进行替换。

### 步骤 4：确认并保存

在写入文件之前，将完整的 SKILL.md 内容以 yaml 代码块形式输出在你的回复中，以便用户可以带着正确的语法高亮审查。然后使用 AskUserQuestion 请求确认，使用简洁的问题如"这个 SKILL.md 可以保存吗？"——不要使用 body 字段，保持问题简洁。

写入后，告诉用户：
- skill 保存的位置
- 如何调用：`/{{skill-name}} [arguments]`
- 他们可以直接编辑 SKILL.md 来优化它
```

> **注意**: 此技能仅对 `USER_TYPE === 'ant'` 启用。模板变量在运行时被替换：
> - `{{userDescriptionBlock}}` — 用户描述的过程（可选）
> - `{{sessionMemory}}` — 当前会话记忆内容
> - `{{userMessages}}` — 会话中所有用户消息
