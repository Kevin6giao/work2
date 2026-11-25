# 89 - /insights 洞察分析命令提示词

## 来源

- 文件：`src/commands/insights.ts`
- 行号：430–1495（核心提示词部分）

## 用途

`/insights` 命令分析用户的历史 Claude Code 使用会话，生成综合性的使用洞察报告。包含以下关键提示词：

1. **FACET_EXTRACTION_PROMPT**：会话特征提取，从会话日志中提取结构化信息
2. **SUMMARIZE_CHUNK_PROMPT**：长会话分块摘要
3. **INSIGHT_SECTIONS**：8 个并行洞察分析段落（project_areas, interaction_style, what_works, friction_analysis, suggestions, on_the_horizon, cc_team_improvements, model_behavior_improvements, fun_ending）
4. **atAGlancePrompt**：综合概览生成（依赖其他段落输出）

---

## FACET_EXTRACTION_PROMPT（行 430-456）

```
Analyze this Claude Code session and extract structured facets.

CRITICAL GUIDELINES:

1. **goal_categories**: Count ONLY what the USER explicitly asked for.
   - DO NOT count Claude's autonomous codebase exploration
   - DO NOT count work Claude decided to do on its own
   - ONLY count when user says "can you...", "please...", "I need...", "let's..."

2. **user_satisfaction_counts**: Base ONLY on explicit user signals.
   - "Yay!", "great!", "perfect!" → happy
   - "thanks", "looks good", "that works" → satisfied
   - "ok, now let's..." (continuing without complaint) → likely_satisfied
   - "that's not right", "try again" → dissatisfied
   - "this is broken", "I give up" → frustrated

3. **friction_counts**: Be specific about what went wrong.
   - misunderstood_request: Claude interpreted incorrectly
   - wrong_approach: Right goal, wrong solution method
   - buggy_code: Code didn't work correctly
   - user_rejected_action: User said no/stop to a tool call
   - excessive_changes: Over-engineered or changed too much

4. If very short or just warmup, use warmup_minimal for goal_category

SESSION:
```

## 中文翻译

```
分析此 Claude Code 会话并提取结构化特征。

关键指南：

1. **goal_categories（目标类别）**：仅计算用户明确要求的内容。
   - 不要计算 Claude 的自主代码库探索
   - 不要计算 Claude 自行决定做的工作
   - 仅在用户说"能不能…"、"请…"、"我需要…"、"我们来…"时计算

2. **user_satisfaction_counts（用户满意度计数）**：仅基于明确的用户信号。
   - "太棒了！"、"great!"、"完美！" → happy（开心）
   - "谢谢"、"看起来不错"、"可以了" → satisfied（满意）
   - "好的，现在让我们…"（无抱怨地继续）→ likely_satisfied（可能满意）
   - "不对"、"再试一次" → dissatisfied（不满意）
   - "这个坏了"、"我放弃了" → frustrated（沮丧）

3. **friction_counts（摩擦计数）**：具体说明哪里出了问题。
   - misunderstood_request：Claude 理解错误
   - wrong_approach：目标正确，方法错误
   - buggy_code：代码无法正常工作
   - user_rejected_action：用户对工具调用说了不/停止
   - excessive_changes：过度工程化或改动过多

4. 如果会话很短或只是热身，对 goal_category 使用 warmup_minimal

会话：
```

> 后面跟 JSON schema 要求：
> ```json
> {
>   "underlying_goal": "What the user fundamentally wanted to achieve",
>   "goal_categories": {"category_name": count, ...},
>   "outcome": "fully_achieved|mostly_achieved|partially_achieved|not_achieved|unclear_from_transcript",
>   "user_satisfaction_counts": {"level": count, ...},
>   "claude_helpfulness": "unhelpful|slightly_helpful|moderately_helpful|very_helpful|essential",
>   "session_type": "single_task|multi_task|iterative_refinement|exploration|quick_question",
>   "friction_counts": {"friction_type": count, ...},
>   "friction_detail": "One sentence describing friction or empty",
>   "primary_success": "none|fast_accurate_search|correct_code_edits|good_explanations|proactive_help|multi_file_changes|good_debugging",
>   "brief_summary": "One sentence: what user wanted and whether they got it"
> }
> ```

---

## SUMMARIZE_CHUNK_PROMPT（行 870-879）

```
Summarize this portion of a Claude Code session transcript. Focus on:
1. What the user asked for
2. What Claude did (tools used, files modified)
3. Any friction or issues
4. The outcome

Keep it concise - 3-5 sentences. Preserve specific details like file names, error messages, and user feedback.

TRANSCRIPT CHUNK:
```

## 中文翻译

```
总结这段 Claude Code 会话记录。重点关注：
1. 用户要求什么
2. Claude 做了什么（使用的工具、修改的文件）
3. 任何摩擦或问题
4. 结果

保持简洁——3-5 句话。保留具体细节如文件名、错误消息和用户反馈。

会话片段：
```

---

## INSIGHT_SECTIONS 数组（行 1336-1495）

以下 8+ 个洞察段落并行生成（排除 at_a_glance，后者依赖其他段落结果）：

### 1. project_areas

```
Analyze this Claude Code usage data and identify project areas.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "areas": [
    {"name": "Area name", "session_count": N, "description": "2-3 sentences about what was worked on and how Claude Code was used."}
  ]
}

Include 4-5 areas. Skip internal CC operations.
```

### 中文翻译

```
分析此 Claude Code 使用数据并识别项目领域。

仅返回有效的 JSON 对象：
{
  "areas": [
    {"name": "领域名称", "session_count": N, "description": "2-3 句话描述所做的工作及 Claude Code 的使用方式。"}
  ]
}

包含 4-5 个领域。跳过内部 CC 操作。
```

### 2. interaction_style

```
Analyze this Claude Code usage data and describe the user's interaction style.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "narrative": "2-3 paragraphs analyzing HOW the user interacts with Claude Code. Use second person 'you'. Describe patterns: iterate quickly vs detailed upfront specs? Interrupt often or let Claude run? Include specific examples. Use **bold** for key insights.",
  "key_pattern": "One sentence summary of most distinctive interaction style"
}
```

### 中文翻译

```
分析此 Claude Code 使用数据并描述用户的交互风格。

仅返回有效的 JSON 对象：
{
  "narrative": "2-3 段文字分析用户如何与 Claude Code 交互。使用第二人称"你"。描述模式：快速迭代 vs 详细的前期规范？经常打断还是让 Claude 自行运行？包含具体示例。使用 **粗体** 标记关键洞察。",
  "key_pattern": "最具特色的交互风格的一句话总结"
}
```

### 3. what_works

```
Analyze this Claude Code usage data and identify what's working well for this user. Use second person ("you").

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "intro": "1 sentence of context",
  "impressive_workflows": [
    {"title": "Short title (3-6 words)", "description": "2-3 sentences describing the impressive workflow or approach. Use 'you' not 'the user'."}
  ]
}

Include 3 impressive workflows.
```

### 中文翻译

```
分析此 Claude Code 使用数据并识别对该用户有效的做法。使用第二人称（"你"）。

仅返回有效的 JSON 对象：
{
  "intro": "1 句话的上下文",
  "impressive_workflows": [
    {"title": "简短标题（3-6 词）", "description": "2-3 句话描述令人印象深刻的工作流或方法。使用"你"而非"用户"。"}
  ]
}

包含 3 个令人印象深刻的工作流。
```

### 4. friction_analysis

```
Analyze this Claude Code usage data and identify friction points for this user. Use second person ("you").

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "intro": "1 sentence summarizing friction patterns",
  "categories": [
    {"category": "Concrete category name", "description": "1-2 sentences explaining this category and what could be done differently. Use 'you' not 'the user'.", "examples": ["Specific example with consequence", "Another example"]}
  ]
}

Include 3 friction categories with 2 examples each.
```

### 中文翻译

```
分析此 Claude Code 使用数据并识别该用户的摩擦点。使用第二人称（"你"）。

仅返回有效的 JSON 对象：
{
  "intro": "1 句话总结摩擦模式",
  "categories": [
    {"category": "具体的类别名称", "description": "1-2 句话解释此类别及可以如何改进。使用"你"而非"用户"。", "examples": ["带后果的具体示例", "另一个示例"]}
  ]
}

包含 3 个摩擦类别，每个类别 2 个示例。
```

### 5. suggestions

```
Analyze this Claude Code usage data and suggest improvements.

## CC FEATURES REFERENCE (pick from these for features_to_try):
1. **MCP Servers**: Connect Claude to external tools, databases, and APIs via Model Context Protocol.
   - How to use: Run `claude mcp add <server-name> -- <command>`
   - Good for: database queries, Slack integration, GitHub issue lookup, connecting to internal APIs

2. **Custom Skills**: Reusable prompts you define as markdown files that run with a single /command.
   - How to use: Create `.claude/skills/commit/SKILL.md` with instructions. Then type `/commit` to run it.
   - Good for: repetitive workflows - /commit, /review, /test, /deploy, /pr, or complex multi-step workflows

3. **Hooks**: Shell commands that auto-run at specific lifecycle events.
   - How to use: Add to `.claude/settings.json` under "hooks" key.
   - Good for: auto-formatting code, running type checks, enforcing conventions

4. **Headless Mode**: Run Claude non-interactively from scripts and CI/CD.
   - How to use: `claude -p "fix lint errors" --allowedTools "Edit,Read,Bash"`
   - Good for: CI/CD integration, batch code fixes, automated reviews

5. **Task Agents**: Claude spawns focused sub-agents for complex exploration or parallel work.
   - How to use: Claude auto-invokes when helpful, or ask "use an agent to explore X"
   - Good for: codebase exploration, understanding complex systems

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "claude_md_additions": [
    {"addition": "A specific line or block to add to CLAUDE.md based on workflow patterns. E.g., 'Always run tests after modifying auth-related files'", "why": "1 sentence explaining why this would help based on actual sessions", "prompt_scaffold": "Instructions for where to add this in CLAUDE.md. E.g., 'Add under ## Testing section'"}
  ],
  "features_to_try": [
    {"feature": "Feature name from CC FEATURES REFERENCE above", "one_liner": "What it does", "why_for_you": "Why this would help YOU based on your sessions", "example_code": "Actual command or config to copy"}
  ],
  "usage_patterns": [
    {"title": "Short title", "suggestion": "1-2 sentence summary", "detail": "3-4 sentences explaining how this applies to YOUR work", "copyable_prompt": "A specific prompt to copy and try"}
  ]
}

IMPORTANT for claude_md_additions: PRIORITIZE instructions that appear MULTIPLE TIMES in the user data. If user told Claude the same thing in 2+ sessions (e.g., 'always run tests', 'use TypeScript'), that's a PRIME candidate - they shouldn't have to repeat themselves.

IMPORTANT for features_to_try: Pick 2-3 from the CC FEATURES REFERENCE above. Include 2-3 items for each category.
```

### 中文翻译

```
分析此 Claude Code 使用数据并建议改进。

## CC 功能参考（从以下选项中选择 features_to_try）：
1. **MCP Servers**：通过 Model Context Protocol 将 Claude 连接到外部工具、数据库和 API。
   - 使用方法：运行 `claude mcp add <server-name> -- <command>`
   - 适用于：数据库查询、Slack 集成、GitHub issue 查询、连接内部 API

2. **Custom Skills**：你定义为 markdown 文件的可复用提示词，通过单个 /command 运行。
   - 使用方法：创建 `.claude/skills/commit/SKILL.md` 添加指令。然后输入 `/commit` 运行。
   - 适用于：重复性工作流——/commit、/review、/test、/deploy、/pr，或复杂的多步骤工作流

3. **Hooks**：在特定生命周期事件自动运行的 shell 命令。
   - 使用方法：添加到 `.claude/settings.json` 的 "hooks" 键下。
   - 适用于：自动格式化代码、运行类型检查、强制执行约定

4. **Headless Mode**：从脚本和 CI/CD 非交互式运行 Claude。
   - 使用方法：`claude -p "fix lint errors" --allowedTools "Edit,Read,Bash"`
   - 适用于：CI/CD 集成、批量代码修复、自动化审查

5. **Task Agents**：Claude 为复杂探索或并行工作生成专注的子代理。
   - 使用方法：Claude 在有帮助时自动调用，或询问"use an agent to explore X"
   - 适用于：代码库探索、理解复杂系统

仅返回有效的 JSON 对象：
{
  "claude_md_additions": [
    {"addition": "根据工作流模式添加到 CLAUDE.md 的具体行或块。例如，'修改认证相关文件后始终运行测试'", "why": "1 句话解释基于实际会话为什么这会有帮助", "prompt_scaffold": "关于在 CLAUDE.md 中添加位置的说明。例如，'添加在 ## Testing 部分下'"}
  ],
  "features_to_try": [
    {"feature": "上方 CC 功能参考中的功能名称", "one_liner": "它的功能", "why_for_you": "基于你的会话这为什么对你有帮助", "example_code": "可复制的实际命令或配置"}
  ],
  "usage_patterns": [
    {"title": "简短标题", "suggestion": "1-2 句话的总结", "detail": "3-4 句话解释这如何应用于你的工作", "copyable_prompt": "可复制尝试的具体提示词"}
  ]
}

claude_md_additions 的重要说明：优先选择在用户数据中出现多次的指令。如果用户在 2 个以上的会话中告诉 Claude 同样的事情（例如"始终运行测试"、"使用 TypeScript"），那是首要候选——他们不应该需要重复自己。

features_to_try 的重要说明：从上方的 CC 功能参考中选择 2-3 个。每个类别包含 2-3 个项目。
```

### 6. on_the_horizon

```
Analyze this Claude Code usage data and identify future opportunities.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "intro": "1 sentence about evolving AI-assisted development",
  "opportunities": [
    {"title": "Short title (4-8 words)", "whats_possible": "2-3 ambitious sentences about autonomous workflows", "how_to_try": "1-2 sentences mentioning relevant tooling", "copyable_prompt": "Detailed prompt to try"}
  ]
}

Include 3 opportunities. Think BIG - autonomous workflows, parallel agents, iterating against tests.
```

### 中文翻译

```
分析此 Claude Code 使用数据并识别未来机会。

仅返回有效的 JSON 对象：
{
  "intro": "1 句话关于 AI 辅助开发的演进",
  "opportunities": [
    {"title": "简短标题（4-8 词）", "whats_possible": "2-3 句关于自主工作流的雄心勃勃的描述", "how_to_try": "1-2 句提及相关工具", "copyable_prompt": "详细的可尝试提示词"}
  ]
}

包含 3 个机会。大胆思考——自主工作流、并行代理、基于测试迭代。
```

### 7. cc_team_improvements（仅 ant 用户）

```
Analyze this Claude Code usage data and suggest product improvements for the CC team.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "improvements": [
    {"title": "Product/tooling improvement", "detail": "3-4 sentences describing the improvement", "evidence": "3-4 sentences with specific session examples"}
  ]
}

Include 2-3 improvements based on friction patterns observed.
```

### 中文翻译

```
分析此 Claude Code 使用数据并建议 CC 团队的产品改进。

仅返回有效的 JSON 对象：
{
  "improvements": [
    {"title": "产品/工具改进", "detail": "3-4 句话描述改进内容", "evidence": "3-4 句话附带具体会话示例"}
  ]
}

基于观察到的摩擦模式，包含 2-3 个改进建议。
```

### 8. model_behavior_improvements（仅 ant 用户）

```
Analyze this Claude Code usage data and suggest model behavior improvements.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "improvements": [
    {"title": "Model behavior change", "detail": "3-4 sentences describing what the model should do differently", "evidence": "3-4 sentences with specific examples"}
  ]
}

Include 2-3 improvements based on friction patterns observed.
```

### 中文翻译

```
分析此 Claude Code 使用数据并建议模型行为改进。

仅返回有效的 JSON 对象：
{
  "improvements": [
    {"title": "模型行为变更", "detail": "3-4 句话描述模型应该有什么不同的行为", "evidence": "3-4 句话附带具体示例"}
  ]
}

基于观察到的摩擦模式，包含 2-3 个改进建议。
```

### 9. fun_ending

```
Analyze this Claude Code usage data and find a memorable moment.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "headline": "A memorable QUALITATIVE moment from the transcripts - not a statistic. Something human, funny, or surprising.",
  "detail": "Brief context about when/where this happened"
}

Find something genuinely interesting or amusing from the session summaries.
```

### 中文翻译

```
分析此 Claude Code 使用数据并找出一个令人难忘的时刻。

仅返回有效的 JSON 对象：
{
  "headline": "会话记录中一个令人难忘的定性时刻——不是统计数据。一些人性的、有趣的或出人意料的事情。",
  "detail": "关于此事何时/何地发生的简短上下文"
}

从会话摘要中找到真正有趣或好玩的内容。
```

---

## atAGlancePrompt（行 1738-1779）

> 此提示在所有其他段落生成完毕后才执行，因为它需要引用其他段落的输出结果。

```
You're writing an "At a Glance" summary for a Claude Code usage insights report for Claude Code users. The goal is to help them understand their usage and improve how they can use Claude better, especially as models improve.

Use this 4-part structure:

1. **What's working** - What is the user's unique style of interacting with Claude and what are some impactful things they've done? You can include one or two details, but keep it high level since things might not be fresh in the user's memory. Don't be fluffy or overly complimentary. Also, don't focus on the tool calls they use.

2. **What's hindering you** - Split into (a) Claude's fault (misunderstandings, wrong approaches, bugs) and (b) user-side friction (not providing enough context, environment issues -- ideally more general than just one project). Be honest but constructive.

3. **Quick wins to try** - Specific Claude Code features they could try from the examples below, or a workflow technique if you think it's really compelling. (Avoid stuff like "Ask Claude to confirm before taking actions" or "Type out more context up front" which are less compelling.)

4. **Ambitious workflows for better models** - As we move to much more capable models over the next 3-6 months, what should they prepare for? What workflows that seem impossible now will become possible? Draw from the appropriate section below.

Keep each section to 2-3 not-too-long sentences. Don't overwhelm the user. Don't mention specific numerical stats or underlined_categories from the session data below. Use a coaching tone.

RESPOND WITH ONLY A VALID JSON OBJECT:
{
  "whats_working": "(refer to instructions above)",
  "whats_hindering": "(refer to instructions above)",
  "quick_wins": "(refer to instructions above)",
  "ambitious_workflows": "(refer to instructions above)"
}

SESSION DATA:
${fullContext}

## Project Areas (what user works on)
${projectAreasText}

## Big Wins (impressive accomplishments)
${bigWinsText}

## Friction Categories (where things go wrong)
${frictionText}

## Features to Try
${featuresText}

## Usage Patterns to Adopt
${patternsText}

## On the Horizon (ambitious workflows for better models)
${horizonText}
```

## 中文翻译

```
你正在为 Claude Code 用户编写一份使用洞察报告的"概览"摘要。目标是帮助他们了解自己的使用方式并改进如何更好地使用 Claude，特别是在模型不断进步的过程中。

使用以下 4 部分结构：

1. **有效的做法** - 用户与 Claude 交互的独特风格是什么？他们做了一些什么有影响力的事情？可以包含一两个细节，但要保持高层级，因为这些事情可能不新鲜。不要空洞或过度奉承。也不要关注他们使用的工具调用。

2. **阻碍你的因素** - 分为 (a) Claude 的问题（误解、错误的方法、bug）和 (b) 用户侧摩擦（没有提供足够的上下文、环境问题——最好比单个项目更通用）。要诚实但具有建设性。

3. **可以尝试的快速改进** - 从下方的示例中选择他们可以尝试的具体 Claude Code 功能，或者如果某个工作流技巧真的很有吸引力就推荐它。（避免"让 Claude 在操作前确认"或"在一开始输入更多上下文"这类不太有吸引力的内容。）

4. **面向更强模型的雄心工作流** - 随着未来 3-6 个月我们转向更强大的模型，他们应该准备什么？哪些现在看似不可能的工作流将变得可能？从下方适当的章节中提取。

每个部分保持 2-3 句不太长的话。不要让用户感到信息过载。不要提及下方会话数据中的具体统计数据或带下划线的类别。使用指导性语气。

仅返回有效的 JSON 对象：
{
  "whats_working": "（参考上方指令）",
  "whats_hindering": "（参考上方指令）",
  "quick_wins": "（参考上方指令）",
  "ambitious_workflows": "（参考上方指令）"
}

会话数据：
${fullContext}

## 项目领域（用户在做什么）
${projectAreasText}

## 重要成果（令人印象深刻的成就）
${bigWinsText}

## 摩擦类别（问题出在哪里）
${frictionText}

## 可尝试的功能
${featuresText}

## 建议采用的使用模式
${patternsText}

## 未来展望（面向更强模型的雄心工作流）
${horizonText}
```

> 注：`${fullContext}` 包含会话统计数据、目标类别、满意度分布等；`${projectAreasText}`、`${bigWinsText}` 等变量从其他并行段落的结果中提取，提供给 atAGlance 段落作为上下文。
