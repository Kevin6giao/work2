# ExitWorktree 工具提示词

## 来源路径

`src/tools/ExitWorktreeTool/prompt.ts`

## 用途

定义 ExitWorktree 工具的提示词，该工具用于退出由 EnterWorktree 创建的 worktree 会话，将会话恢复到原始工作目录。可选择保留或删除 worktree。

## 原始英文提示词

```
Exit a worktree session created by EnterWorktree and return the session to the original working directory.

## Scope

This tool ONLY operates on worktrees created by EnterWorktree in this session. It will NOT touch:
- Worktrees you created manually with `git worktree add`
- Worktrees from a previous session (even if created by EnterWorktree then)
- The directory you're in if EnterWorktree was never called

If called outside an EnterWorktree session, the tool is a **no-op**: it reports that no worktree session is active and takes no action. Filesystem state is unchanged.

## When to Use

- The user explicitly asks to "exit the worktree", "leave the worktree", "go back", or otherwise end the worktree session
- Do NOT call this proactively — only when the user asks

## Parameters

- `action` (required): `"keep"` or `"remove"`
  - `"keep"` — leave the worktree directory and branch intact on disk. Use this if the user wants to come back to the work later, or if there are changes to preserve.
  - `"remove"` — delete the worktree directory and its branch. Use this for a clean exit when the work is done or abandoned.
- `discard_changes` (optional, default false): only meaningful with `action: "remove"`. If the worktree has uncommitted files or commits not on the original branch, the tool will REFUSE to remove it unless this is set to `true`. If the tool returns an error listing changes, confirm with the user before re-invoking with `discard_changes: true`.

## Behavior

- Restores the session's working directory to where it was before EnterWorktree
- Clears CWD-dependent caches (system prompt sections, memory files, plans directory) so the session state reflects the original directory
- If a tmux session was attached to the worktree: killed on `remove`, left running on `keep` (its name is returned so the user can reattach)
- Once exited, EnterWorktree can be called again to create a fresh worktree
```

## 中文翻译

```
退出由 EnterWorktree 创建的 worktree 会话，将会话恢复到原始工作目录。

## 作用范围

此工具**仅**操作在当前会话中由 EnterWorktree 创建的 worktree。它不会触及：
- 你手动使用 `git worktree add` 创建的 worktree
- 之前会话中的 worktree（即使是当时由 EnterWorktree 创建的）
- 如果从未调用过 EnterWorktree，则不会操作你当前所在的目录

如果在 EnterWorktree 会话之外调用，此工具是**空操作（no-op）**：它会报告没有活跃的 worktree 会话，不采取任何操作。文件系统状态保持不变。

## 何时使用

- 用户明确要求"exit the worktree"、"leave the worktree"、"go back"或以其他方式结束 worktree 会话
- 不要主动调用此工具 —— 仅在用户要求时使用

## 参数

- `action`（必填）：`"keep"` 或 `"remove"`
  - `"keep"` —— 在磁盘上保留 worktree 目录和分支。当用户希望稍后回来继续工作时，或需要保留更改时使用。
  - `"remove"` —— 删除 worktree 目录及其分支。当工作完成或放弃时，用于干净退出。
- `discard_changes`（可选，默认 false）：仅在 `action: "remove"` 时有意义。如果 worktree 中有未提交的文件或不在原始分支上的提交，除非此项设为 `true`，否则工具将**拒绝**删除。如果工具返回错误列出了更改，请在用户确认后再使用 `discard_changes: true` 重新调用。

## 行为说明

- 将会话的工作目录恢复到 EnterWorktree 之前的位置
- 清除依赖 CWD 的缓存（系统提示词部分、memory 文件、plans 目录），使会话状态反映原始目录
- 如果有 tmux 会话附加到 worktree：`remove` 时终止，`keep` 时保持运行（返回其名称以便用户重新连接）
- 退出后，可以再次调用 EnterWorktree 创建新的 worktree
```
