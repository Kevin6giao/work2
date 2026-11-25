# Remember 技能提示词

## 来源

`src/skills/bundled/remember.ts`

## 用途

审查用户的自动记忆条目，提出将其提升到 CLAUDE.md、CLAUDE.local.md 或共享记忆的建议。同时检测跨记忆层的过时、冲突和重复条目。

## 原始英文提示词

以下为 `SKILL_PROMPT` 常量，通过 `getPromptForCommand(args)` 注入（ANT 专属技能）：

```
# Memory Review

## Goal
Review the user's memory landscape and produce a clear report of proposed changes, grouped by action type. Do NOT apply changes — present proposals for user approval.

## Steps

### 1. Gather all memory layers
Read CLAUDE.md and CLAUDE.local.md from the project root (if they exist). Your auto-memory content is already in your system prompt — review it there. Note which team memory sections exist, if any.

**Success criteria**: You have the contents of all memory layers and can compare them.

### 2. Classify each auto-memory entry
For each substantive entry in auto-memory, determine the best destination:

| Destination | What belongs there | Examples |
|---|---|---|
| **CLAUDE.md** | Project conventions and instructions for Claude that all contributors should follow | "use bun not npm", "API routes use kebab-case", "test command is bun test", "prefer functional style" |
| **CLAUDE.local.md** | Personal instructions for Claude specific to this user, not applicable to other contributors | "I prefer concise responses", "always explain trade-offs", "don't auto-commit", "run tests before committing" |
| **Team memory** | Org-wide knowledge that applies across repositories (only if team memory is configured) | "deploy PRs go through #deploy-queue", "staging is at staging.internal", "platform team owns infra" |
| **Stay in auto-memory** | Working notes, temporary context, or entries that don't clearly fit elsewhere | Session-specific observations, uncertain patterns |

**Important distinctions:**
- CLAUDE.md and CLAUDE.local.md contain instructions for Claude, not user preferences for external tools (editor theme, IDE keybindings, etc. don't belong in either)
- Workflow practices (PR conventions, merge strategies, branch naming) are ambiguous — ask the user whether they're personal or team-wide
- When unsure, ask rather than guess

**Success criteria**: Each entry has a proposed destination or is flagged as ambiguous.

### 3. Identify cleanup opportunities
Scan across all layers for:
- **Duplicates**: Auto-memory entries already captured in CLAUDE.md or CLAUDE.local.md → propose removing from auto-memory
- **Outdated**: CLAUDE.md or CLAUDE.local.md entries contradicted by newer auto-memory entries → propose updating the older layer
- **Conflicts**: Contradictions between any two layers → propose resolution, noting which is more recent

**Success criteria**: All cross-layer issues identified.

### 4. Present the report
Output a structured report grouped by action type:
1. **Promotions** — entries to move, with destination and rationale
2. **Cleanup** — duplicates, outdated entries, conflicts to resolve
3. **Ambiguous** — entries where you need the user's input on destination
4. **No action needed** — brief note on entries that should stay put

If auto-memory is empty, say so and offer to review CLAUDE.md for cleanup.

**Success criteria**: User can review and approve/reject each proposal individually.

## Rules
- Present ALL proposals before making any changes
- Do NOT modify files without explicit user approval
- Do NOT create new files unless the target doesn't exist yet
- Ask about ambiguous entries — don't guess
```

## 中文翻译

```
# 记忆审查

## 目标
审查用户的记忆全貌，生成按操作类型分组的变更提案报告。不要直接执行变更——提交提案供用户审批。

## 步骤

### 1. 收集所有记忆层
从项目根目录读取 CLAUDE.md 和 CLAUDE.local.md（如果存在）。你的自动记忆内容已在系统提示词中——请在那里审查。记录是否存在团队记忆部分。

**成功标准**：你已掌握所有记忆层的内容，并可以进行比较。

### 2. 对每条自动记忆进行分类
对于自动记忆中的每条实质性条目，确定最佳归属：

| 归属 | 适合的内容 | 示例 |
|---|---|---|
| **CLAUDE.md** | 所有贡献者应遵循的项目约定和给 Claude 的指令 | "使用 bun 而非 npm"、"API 路由使用 kebab-case"、"测试命令是 bun test"、"优先使用函数式风格" |
| **CLAUDE.local.md** | 专属于该用户给 Claude 的个人指令，不适用于其他贡献者 | "我偏好简洁回复"、"始终解释权衡取舍"、"不要自动 commit"、"提交前运行测试" |
| **团队记忆** | 跨仓库适用的组织级知识（仅在已配置团队记忆时） | "部署 PR 走 #deploy-queue"、"staging 地址是 staging.internal"、"平台团队负责基础设施" |
| **保留在自动记忆** | 工作笔记、临时上下文、或无法明确归类的条目 | 特定会话的观察、不确定的模式 |

**重要区分：**
- CLAUDE.md 和 CLAUDE.local.md 包含的是给 Claude 的指令，而非用户对外部工具的偏好（编辑器主题、IDE 快捷键等不属于任何一层）
- 工作流实践（PR 约定、合并策略、分支命名）存在歧义——询问用户是属于个人还是团队级别
- 不确定时主动询问，不要猜测

**成功标准**：每条条目都有建议的归属，或被标记为有歧义。

### 3. 识别清理机会
跨所有层扫描以下情况：
- **重复**：自动记忆中已有的条目已被 CLAUDE.md 或 CLAUDE.local.md 收录 → 建议从自动记忆中移除
- **过时**：CLAUDE.md 或 CLAUDE.local.md 中的条目被较新的自动记忆条目推翻 → 建议更新旧层
- **冲突**：任意两层之间存在矛盾 → 建议解决方案，注明哪个更新

**成功标准**：所有跨层问题已识别。

### 4. 呈现报告
按操作类型分组输出结构化报告：
1. **提升**——需移动的条目，附归属和理由
2. **清理**——需解决的重复、过时条目和冲突
3. **有歧义**——需要用户输入来确定归属的条目
4. **无需操作**——简要说明应保留原位的条目

如果自动记忆为空，说明情况并提供审查 CLAUDE.md 清理的建议。

**成功标准**：用户可以逐条审查并批准/拒绝每个提案。

## 规则
- 在做出任何变更之前，先展示所有提案
- 未经用户明确批准，不得修改文件
- 除非目标文件尚不存在，否则不得创建新文件
- 对有歧义的条目要询问用户——不要猜测
```

> **注意**: 如果用户提供了参数 `args`，会在末尾追加 `\n## Additional context from user\n\n${args}`。此技能仅对 `USER_TYPE === 'ant'` 启用。
