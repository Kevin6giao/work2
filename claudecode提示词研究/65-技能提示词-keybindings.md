# Keybindings 技能提示词

## 来源

`src/skills/bundled/keybindings.ts`

## 用途

创建或修改 `~/.claude/keybindings.json` 来自定义键盘快捷键。包括按键语法、解绑默认快捷键、组合键绑定以及行为验证。

## 原始英文提示词

以下为多个节段常量通过 `getPromptForCommand(args)` 组装注入。该技能还动态生成上下文表、操作表和保留快捷键列表。

```
# Keybindings Skill

Create or modify `~/.claude/keybindings.json` to customize keyboard shortcuts.

## CRITICAL: Read Before Write

**Always read `~/.claude/keybindings.json` first** (it may not exist yet). Merge changes with existing bindings — never replace the entire file.

- Use **Edit** tool for modifications to existing files
- Use **Write** tool only if the file does not exist yet
```

**文件格式**:
```
## File Format

```json
{
  "$schema": "https://www.schemastore.org/claude-code-keybindings.json",
  "$docs": "https://code.claude.com/docs/en/keybindings",
  "bindings": [
    {
      "context": "Chat",
      "bindings": {
        "ctrl+e": "chat:externalEditor"
      }
    }
  ]
}
```

Always include the `$schema` and `$docs` fields.
```

**按键语法**:
```
## Keystroke Syntax

**Modifiers** (combine with `+`):
- `ctrl` (alias: `control`)
- `alt` (aliases: `opt`, `option`) — note: `alt` and `meta` are identical in terminals
- `shift`
- `meta` (aliases: `cmd`, `command`)

**Special keys**: `escape`/`esc`, `enter`/`return`, `tab`, `space`, `backspace`, `delete`, `up`, `down`, `left`, `right`

**Chords**: Space-separated keystrokes, e.g. `ctrl+k ctrl+s` (1-second timeout between keystrokes)

**Examples**: `ctrl+shift+p`, `alt+enter`, `ctrl+k ctrl+n`
```

**解绑默认快捷键**:
```
## Unbinding Default Shortcuts

Set a key to `null` to remove its default binding:

```json
{
  "context": "Chat",
  "bindings": {
    "ctrl+s": null
  }
}
```
```

**用户绑定与默认值的交互**:
```
## How User Bindings Interact with Defaults

- User bindings are **additive** — they are appended after the default bindings
- To **move** a binding to a different key: unbind the old key (`null`) AND add the new binding
- A context only needs to appear in the user's file if they want to change something in that context
```

**常见模式**（重绑定按键、添加组合键绑定）:
```
## Common Patterns

### Rebind a key
To change the external editor shortcut from `ctrl+g` to `ctrl+e`:
```json
{
  "context": "Chat",
  "bindings": {
    "ctrl+g": null,
    "ctrl+e": "chat:externalEditor"
  }
}
```

### Add a chord binding
```json
{
  "context": "Global",
  "bindings": {
    "ctrl+k ctrl+t": "app:toggleTodos"
  }
}
```
```

**行为规则**:
```
## Behavioral Rules

1. Only include contexts the user wants to change (minimal overrides)
2. Validate that actions and contexts are from the known lists below
3. Warn the user proactively if they choose a key that conflicts with reserved shortcuts or common tools like tmux (`ctrl+b`) and screen (`ctrl+a`)
4. When adding a new binding for an existing action, the new binding is additive (existing default still works unless explicitly unbound)
5. To fully replace a default binding, unbind the old key AND add the new one
```

**验证与 /doctor**:
```
## Validation with /doctor

The `/doctor` command includes a "Keybinding Configuration Issues" section that validates `~/.claude/keybindings.json`.

### Common Issues and Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| `keybindings.json must have a "bindings" array` | Missing wrapper object | Wrap bindings in `{ "bindings": [...] }` |
| `"bindings" must be an array` | `bindings` is not an array | Set `"bindings"` to an array |
| `Unknown context "X"` | Typo or invalid context name | Use exact context names from the Available Contexts table |
| `Duplicate key "X" in Y bindings` | Same key defined twice in one context | Remove the duplicate |
| `"X" may not work: ...` | Key conflicts with terminal/OS reserved shortcut | Choose a different key |
| `Could not parse keystroke "X"` | Invalid key syntax | Check syntax: use `+` between modifiers, valid key names |
| `Invalid action for "X"` | Action value is not a string or null | Actions must be strings like `"app:help"` or `null` |

**Errors** prevent bindings from working and must be fixed. **Warnings** indicate potential conflicts but the binding may still work.
```

**动态生成部分**:
- **Reserved Shortcuts** — 不可重新绑定的按键、终端保留按键、macOS 保留按键
- **Available Contexts** — 所有可用上下文及其描述（动态生成的表格）
- **Available Actions** — 所有可用操作、默认按键和上下文（动态生成的表格）

## 中文翻译

```
# Keybindings 技能

创建或修改 `~/.claude/keybindings.json` 来自定义键盘快捷键。

## 关键：先读后写

**务必先读取 `~/.claude/keybindings.json`**（文件可能尚不存在）。将变更与现有绑定合并——永远不要替换整个文件。

- 修改已有文件时使用 **Edit** 工具
- 仅在文件不存在时使用 **Write** 工具
```

**文件格式**:
```
## 文件格式

```json
{
  "$schema": "https://www.schemastore.org/claude-code-keybindings.json",
  "$docs": "https://code.claude.com/docs/en/keybindings",
  "bindings": [
    {
      "context": "Chat",
      "bindings": {
        "ctrl+e": "chat:externalEditor"
      }
    }
  ]
}
```

始终包含 `$schema` 和 `$docs` 字段。
```

**按键语法**:
```
## 按键语法

**修饰键**（用 `+` 组合）：
- `ctrl`（别名：`control`）
- `alt`（别名：`opt`、`option`）——注意：`alt` 和 `meta` 在终端中完全相同
- `shift`
- `meta`（别名：`cmd`、`command`）

**特殊键**：`escape`/`esc`、`enter`/`return`、`tab`、`space`、`backspace`、`delete`、`up`、`down`、`left`、`right`

**组合键（chord）**：空格分隔的按键序列，例如 `ctrl+k ctrl+s`（两次按键之间有 1 秒超时）

**示例**：`ctrl+shift+p`、`alt+enter`、`ctrl+k ctrl+n`
```

**解绑默认快捷键**:
```
## 解绑默认快捷键

将按键设为 `null` 即可移除其默认绑定：

```json
{
  "context": "Chat",
  "bindings": {
    "ctrl+s": null
  }
}
```
```

**用户绑定与默认值的交互**:
```
## 用户绑定与默认值的关系

- 用户绑定是**累加的**——它们被追加在默认绑定之后
- 要**移动**绑定到另一个按键：解绑旧按键（设为 `null`）并添加新绑定
- 仅当用户想修改某个上下文时，该上下文才需要出现在用户文件中
```

**常见模式**（重绑定按键、添加组合键绑定）:
```
## 常见模式

### 重新绑定按键
将外部编辑器快捷键从 `ctrl+g` 改为 `ctrl+e`：
```json
{
  "context": "Chat",
  "bindings": {
    "ctrl+g": null,
    "ctrl+e": "chat:externalEditor"
  }
}
```

### 添加组合键绑定
```json
{
  "context": "Global",
  "bindings": {
    "ctrl+k ctrl+t": "app:toggleTodos"
  }
}
```
```

**行为规则**:
```
## 行为规则

1. 只包含用户想要修改的上下文（最小覆盖）
2. 验证操作和上下文来自下方的已知列表
3. 如果用户选择的按键与保留快捷键或常用工具（如 tmux 的 `ctrl+b`、screen 的 `ctrl+a`）冲突，主动警告
4. 为已有操作添加新绑定时，新绑定是累加的（除非显式解绑，现有默认绑定仍然有效）
5. 要完全替换默认绑定，需解绑旧按键并添加新按键
```

**验证与 /doctor**:
```
## 使用 /doctor 验证

`/doctor` 命令包含"Keybinding 配置问题"部分，用于验证 `~/.claude/keybindings.json`。

### 常见问题与修复

| 问题 | 原因 | 修复方法 |
|-------|-------|-----|
| `keybindings.json must have a "bindings" array` | 缺少外层包装对象 | 将绑定包装在 `{ "bindings": [...] }` 中 |
| `"bindings" must be an array` | `bindings` 不是数组 | 将 `"bindings"` 设为数组 |
| `Unknown context "X"` | 拼写错误或无效的上下文名称 | 使用 Available Contexts 表中的精确上下文名称 |
| `Duplicate key "X" in Y bindings` | 同一个上下文中定义了两次相同的按键 | 移除重复项 |
| `"X" may not work: ...` | 按键与终端/操作系统保留快捷键冲突 | 选择其他按键 |
| `Could not parse keystroke "X"` | 无效的按键语法 | 检查语法：修饰键之间用 `+`，使用有效的键名 |
| `Invalid action for "X"` | 操作值不是字符串或 null | 操作必须是诸如 `"app:help"` 的字符串或 `null` |

**错误**会导致绑定无法工作，必须修复。**警告**表示潜在冲突，但绑定可能仍然有效。
```

**动态生成部分**:
- **Reserved Shortcuts** — 不可重新绑定的按键、终端保留按键、macOS 保留按键
- **Available Contexts** — 所有可用上下文及其描述（动态生成的表格）
- **Available Actions** — 所有可用操作、默认按键和上下文（动态生成的表格）

> **注意**: 此技能不可由用户直接调用（`userInvocable: false`），但通过 `isKeybindingCustomizationEnabled` 判断是否启用。上下文表、操作表和保留快捷键列表均从源码中的常量数组动态生成。
