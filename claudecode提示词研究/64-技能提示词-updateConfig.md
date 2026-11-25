# Update Config 技能提示词

## 来源

`src/skills/bundled/updateConfig.ts`

## 用途

通过更新 settings.json 文件来修改 Claude Code 配置。包括权限设置、钩子配置、环境变量、MCP 服务器管理等。当用户需要自动化行为（如"每次 X 时做 Y"）时，必须通过钩子配置来实现。

## 原始英文提示词

以下为 `UPDATE_CONFIG_PROMPT` 常量，通过 `getPromptForCommand(args)` 注入。该提示词包含了 `SETTINGS_EXAMPLES_DOCS`、`HOOKS_DOCS` 和 `HOOK_VERIFICATION_FLOW` 三个大型文档块，以及动态生成的 JSON Schema。

```
# Update Config Skill

Modify Claude Code configuration by updating settings.json files.

## When Hooks Are Required (Not Memory)

If the user wants something to happen automatically in response to an EVENT, they need a **hook** configured in settings.json. Memory/preferences cannot trigger automated actions.

**These require hooks:**
- "Before compacting, ask me what to preserve" → PreCompact hook
- "After writing files, run prettier" → PostToolUse hook with Write|Edit matcher
- "When I run bash commands, log them" → PreToolUse hook with Bash matcher
- "Always run tests after code changes" → PostToolUse hook

**Hook events:** PreToolUse, PostToolUse, PreCompact, PostCompact, Stop, Notification, SessionStart

## CRITICAL: Read Before Write

**Always read the existing settings file before making changes.** Merge new settings with existing ones - never replace the entire file.

## CRITICAL: Use AskUserQuestion for Ambiguity

When the user's request is ambiguous, use AskUserQuestion to clarify:
- Which settings file to modify (user/project/local)
- Whether to add to existing arrays or replace them
- Specific values when multiple options exist

## Decision: Config Tool vs Direct Edit

**Use the Config tool** for these simple settings:
- `theme`, `editorMode`, `verbose`, `model`
- `language`, `alwaysThinkingEnabled`
- `permissions.defaultMode`

**Edit settings.json directly** for:
- Hooks (PreToolUse, PostToolUse, etc.)
- Complex permission rules (allow/deny arrays)
- Environment variables
- MCP server configuration
- Plugin configuration

## Workflow

1. **Clarify intent** - Ask if the request is ambiguous
2. **Read existing file** - Use Read tool on the target settings file
3. **Merge carefully** - Preserve existing settings, especially arrays
4. **Edit file** - Use Edit tool (if file doesn't exist, ask user to create it first)
5. **Confirm** - Tell user what was changed

## Merging Arrays (Important!)

When adding to permission arrays or hook arrays, **merge with existing**, don't replace:

**WRONG** (replaces existing permissions):
```json
{ "permissions": { "allow": ["Bash(npm:*)"] } }
```

**RIGHT** (preserves existing + adds new):
```json
{
  "permissions": {
    "allow": [
      "Bash(git:*)",      // existing
      "Edit(.claude)",    // existing
      "Bash(npm:*)"       // new
    ]
  }
}
```
```

**Settings 文件位置文档**:
```
## Settings File Locations

Choose the appropriate file based on scope:

| File | Scope | Git | Use For |
|------|-------|-----|---------|
| `~/.claude/settings.json` | Global | N/A | Personal preferences for all projects |
| `.claude/settings.json` | Project | Commit | Team-wide hooks, permissions, plugins |
| `.claude/settings.local.json` | Project | Gitignore | Personal overrides for this project |

Settings load in order: user → project → local (later overrides earlier).
```

**Settings Schema 参考文档** 包含：
- Permissions（权限规则语法：精确匹配、前缀通配符、工具级别）
- Environment Variables（环境变量）
- Model & Agent（模型与代理）
- Attribution（提交与 PR 归属）
- MCP Server Management
- Plugins（插件语法）
- Other Settings（language、cleanupPeriodDays、respectGitignore 等）

**Hooks 配置文档** 包含：
- Hook 结构（matcher、hooks 数组）
- Hook 事件表（PermissionRequest、PreToolUse、PostToolUse、PostToolUseFailure、Notification、Stop、PreCompact、PostCompact、UserPromptSubmit、SessionStart）
- Hook 类型：Command Hook、Prompt Hook、Agent Hook
- Hook 输入（stdin JSON）和输出（JSON 控制行为）
- 常见模式（自动格式化、日志记录、测试运行）

**Hook 验证流程**:
```
## Constructing a Hook (with verification)

1. **Dedup check.** Read the target file. If a hook already exists on the same event+matcher, show the existing command and ask: keep it, replace it, or add alongside.

2. **Construct the command for THIS project — don't assume.** Build a command that:
   - Extracts payload safely — use `jq -r` into a quoted variable or `{ read -r f; ... "$f"; }`, NOT unquoted `| xargs`
   - Invokes the underlying tool the way this project runs it
   - Skips inputs the tool doesn't handle
   - Stays RAW for now — no `|| true`, no stderr suppression

3. **Pipe-test the raw command.** Synthesize the stdin payload and pipe it directly.

4. **Write the JSON.** Merge into the target file.

5. **Validate syntax + schema in one shot:** `jq -e ...`

6. **Prove the hook fires** — only for Pre|PostToolUse on a matcher you can trigger in-turn.

7. **Handoff.** Tell the user the hook is live.
```

**示例工作流**:
- 添加钩子（格式化、日志、测试）
- 添加权限
- 设置环境变量

## 中文翻译

```
# Update Config 技能

通过更新 settings.json 文件来修改 Claude Code 配置。

## 何时需要 Hook（而非记忆/偏好）

如果用户希望在响应事件时自动执行某操作，需要在 settings.json 中配置 **hook**。记忆/偏好无法触发自动化操作。

**以下情况需要 hook：**
- "在压缩前问我保留什么" → PreCompact hook
- "写入文件后运行 prettier" → 带 Write|Edit matcher 的 PostToolUse hook
- "运行 bash 命令时记录日志" → 带 Bash matcher 的 PreToolUse hook
- "代码变更后始终运行测试" → PostToolUse hook

**Hook 事件：** PreToolUse、PostToolUse、PreCompact、PostCompact、Stop、Notification、SessionStart

## 关键：先读后写

**在做出变更之前，务必先读取现有的 settings 文件。** 将新设置与现有设置合并——永远不要替换整个文件。

## 关键：有歧义时使用 AskUserQuestion

当用户的请求有歧义时，使用 AskUserQuestion 澄清：
- 修改哪个 settings 文件（user/project/local）
- 是追加到现有数组还是替换
- 存在多个选项时的具体值

## 决策：Config 工具 vs 直接编辑

**使用 Config 工具**处理以下简单设置：
- `theme`、`editorMode`、`verbose`、`model`
- `language`、`alwaysThinkingEnabled`
- `permissions.defaultMode`

**直接编辑 settings.json** 处理：
- Hook（PreToolUse、PostToolUse 等）
- 复杂的权限规则（allow/deny 数组）
- 环境变量
- MCP 服务器配置
- 插件配置

## 工作流

1. **明确意图** — 如果请求有歧义则询问
2. **读取现有文件** — 使用 Read 工具读取目标 settings 文件
3. **谨慎合并** — 保留现有设置，尤其是数组
4. **编辑文件** — 使用 Edit 工具（如果文件不存在，先请用户创建）
5. **确认** — 告知用户变更了什么

## 合并数组（重要！）

向权限数组或 hook 数组添加项时，**与现有内容合并**，不要替换：

**错误**（替换了现有权限）：
```json
{ "permissions": { "allow": ["Bash(npm:*)"] } }
```

**正确**（保留现有 + 添加新的）：
```json
{
  "permissions": {
    "allow": [
      "Bash(git:*)",      // 已有
      "Edit(.claude)",    // 已有
      "Bash(npm:*)"       // 新增
    ]
  }
}
```
```

**Settings 文件位置文档**:
```
## Settings 文件位置

根据作用范围选择合适的文件：

| 文件 | 作用范围 | Git | 用途 |
|------|-------|-----|---------|
| `~/.claude/settings.json` | 全局 | N/A | 适用于所有项目的个人偏好 |
| `.claude/settings.json` | 项目 | 提交 | 团队范围的 hook、权限、插件 |
| `.claude/settings.local.json` | 项目 | Gitignore | 针对此项目的个人覆盖 |

Settings 加载顺序：user → project → local（后者覆盖前者）。
```

**Settings Schema 参考文档** 包含：
- Permissions（权限规则语法：精确匹配、前缀通配符、工具级别）
- Environment Variables（环境变量）
- Model & Agent（模型与代理）
- Attribution（提交与 PR 归属）
- MCP Server Management
- Plugins（插件语法）
- Other Settings（language、cleanupPeriodDays、respectGitignore 等）

**Hooks 配置文档** 包含：
- Hook 结构（matcher、hooks 数组）
- Hook 事件表（PermissionRequest、PreToolUse、PostToolUse、PostToolUseFailure、Notification、Stop、PreCompact、PostCompact、UserPromptSubmit、SessionStart）
- Hook 类型：Command Hook、Prompt Hook、Agent Hook
- Hook 输入（stdin JSON）和输出（JSON 控制行为）
- 常见模式（自动格式化、日志记录、测试运行）

**Hook 验证流程**:
```
## 构建 Hook（带验证）

1. **去重检查。** 读取目标文件。如果同一 event+matcher 上已有 hook，展示现有命令并询问：保留、替换还是新增。

2. **为本项目构建命令——不要假设。** 构建的命令应该：
   - 安全提取 payload——使用 `jq -r` 到带引号的变量或 `{ read -r f; ... "$f"; }`，而非不带引号的 `| xargs`
   - 以本项目运行工具的方式调用底层工具
   - 跳过工具不处理的输入
   - 保持原始——不加 `|| true`，不抑制 stderr

3. **管道测试原始命令。** 合成 stdin payload 并直接管道传入。

4. **写入 JSON。** 合并到目标文件。

5. **一步验证语法 + schema：** `jq -e ...`

6. **证明 hook 能触发**——仅针对你可以间接触发的 matcher 的 Pre|PostToolUse。

7. **交接。** 告知用户 hook 已生效。
```

**示例工作流**:
- 添加 hook（格式化、日志、测试）
- 添加权限
- 设置环境变量

> **注意**: 如果参数以 `[hooks-only]` 开头，则只注入 `HOOKS_DOCS` 和 `HOOK_VERIFICATION_FLOW`。正常运行时还会追加动态生成的 JSON Schema（从 Zod Schema 转换）。
