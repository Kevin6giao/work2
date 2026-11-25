# /commit-push-pr 命令提示词

- **源文件路径**: `src/commands/commit-push-pr.ts`
- **用途**: 一站式完成创建分支、提交代码、推送到远端并创建/更新 Pull Request 的完整工作流。分析所有将被包含在 PR 中的提交变更，生成符合项目风格的 commit message 和 PR 描述。

## 原始英文提示词

> 以下为 `getPromptContent(defaultBranch, prAttribution)` 函数返回的完整内容（含动态 shell 命令占位符和变量替换）：

```
## Context

- `SAFEUSER`: ${safeUser}
- `whoami`: ${username}
- `git status`: !`git status`
- `git diff HEAD`: !`git diff HEAD`
- `git branch --show-current`: !`git branch --show-current`
- `git diff ${defaultBranch}...HEAD`: !`git diff ${defaultBranch}...HEAD`
- `gh pr view --json number 2>/dev/null || true`: !`gh pr view --json number 2>/dev/null || true`

## Git Safety Protocol

- NEVER update the git config
- NEVER run destructive/irreversible git commands (like push --force, hard reset, etc) unless the user explicitly requests them
- NEVER skip hooks (--no-verify, --no-gpg-sign, etc) unless the user explicitly requests it
- NEVER run force push to main/master, warn the user if they request it
- Do not commit files that likely contain secrets (.env, credentials.json, etc)
- Never use git commands with the -i flag (like git rebase -i or git add -i) since they require interactive input which is not supported

## Your task

Analyze all changes that will be included in the pull request, making sure to look at all relevant commits (NOT just the latest commit, but ALL commits that will be included in the pull request from the git diff ${defaultBranch}...HEAD output above).

Based on the above changes:
1. Create a new branch if on ${defaultBranch} (use SAFEUSER from context above for the branch name prefix, falling back to whoami if SAFEUSER is empty, e.g., `username/feature-name`)
2. Create a single commit with an appropriate message using heredoc syntax:
```
git commit -m "$(cat <<'EOF'
Commit message here.
EOF
)"
```
3. Push the branch to origin
4. If a PR already exists for this branch (check the gh pr view output above), update the PR title and body using `gh pr edit` to reflect the current diff. Otherwise, create a pull request using `gh pr create` with heredoc syntax for the body.
   - IMPORTANT: Keep PR titles short (under 70 characters). Use the body for details.
```
gh pr create --title "Short, descriptive title" --body "$(cat <<'EOF'
## Summary
<1-3 bullet points>

## Test plan
[Bulleted markdown checklist of TODOs for testing the pull request...]
EOF
)"
```

You have the capability to call multiple tools in a single response. You MUST do all of the above in a single message.

Return the PR URL when you're done, so the user can see it.
```

> **补充说明**：
> - `${safeUser}` 和 `${username}` 分别取自环境变量 `SAFEUSER` 和 `USER`。
> - `${defaultBranch}` 在运行时通过 `getDefaultBranch()` 获取（通常为 `main`）。
> - 当存在 `commitAttribution` 时，commit message 末尾会附加归属文本。
> - 当存在 `effectivePrAttribution` 时，PR body 末尾会附加归属文本。
> - 当用户通过 args 提供额外指令时，提示词末尾会追加 `## Additional instructions from user` 部分。
> - 默认情况下，创建 PR 时会自动添加 `--reviewer anthropics/claude-code` 参数；更新 PR 时会添加 `--add-reviewer anthropics/claude-code`。此外还会检查 CLAUDE.md 中是否配置了 Slack 通知，并在用户确认后发送 PR URL 到相关 Slack 频道。
> - 在特殊环境（`USER_TYPE === 'ant'` 且 undercover 模式）下，reviewer 参数、Changelog 部分和 Slack 步骤都会被移除。
> - 该命令允许使用的工具白名单为：`Bash(git checkout --branch:*)`, `Bash(git checkout -b:*)`, `Bash(git add:*)`, `Bash(git status:*)`, `Bash(git push:*)`, `Bash(git commit:*)`, `Bash(gh pr create:*)`, `Bash(gh pr edit:*)`, `Bash(gh pr view:*)`, `Bash(gh pr merge:*)`, `ToolSearch`, `mcp__slack__send_message`, `mcp__claude_ai_Slack__slack_send_message`。

## 中文翻译

```
## 上下文 (Context)

- `SAFEUSER`：${safeUser}
- `whoami`：${username}
- `git status`：!`git status`
- `git diff HEAD`：!`git diff HEAD`
- `git branch --show-current`：!`git branch --show-current`
- `git diff ${defaultBranch}...HEAD`：!`git diff ${defaultBranch}...HEAD`
- `gh pr view --json number 2>/dev/null || true`：!`gh pr view --json number 2>/dev/null || true`

## Git 安全协议 (Git Safety Protocol)

- 永远不要修改 git config
- 永远不要运行破坏性/不可逆的 git 命令（如 push --force、hard reset 等），除非用户明确要求
- 永远不要跳过 hooks（--no-verify、--no-gpg-sign 等），除非用户明确要求
- 永远不要对 main/master 分支执行 force push，如果用户请求则发出警告
- 不要提交可能包含密钥的文件（.env、credentials.json 等）
- 永远不要使用带 `-i` 标志的 git 命令（如 `git rebase -i` 或 `git add -i`），因为它们需要交互式输入，而此处不支持

## 你的任务 (Your task)

分析所有将包含在 Pull Request 中的变更，确保查看所有相关的 commit（不仅仅是最新的 commit，而是从上面的 `git diff ${defaultBranch}...HEAD` 输出中将包含在 PR 中的所有 commit）。

根据以上变更：
1. 如果当前在 ${defaultBranch} 分支上，创建一个新分支（使用上面上下文中的 SAFEUSER 作为分支名前缀，如果 SAFEUSER 为空则回退到 whoami，例如 `username/feature-name`）
2. 使用 HEREDOC 语法创建一个 commit，附带适当的消息：
```
git commit -m "$(cat <<'EOF'
Commit message here.
EOF
)"
```
3. 将分支推送到 origin
4. 如果该分支已有 PR（检查上面的 `gh pr view` 输出），使用 `gh pr edit` 更新 PR 标题和正文以反映当前的差异。否则，使用 `gh pr create` 并以 HEREDOC 语法编写正文来创建 Pull Request。
   - 重要：PR 标题保持简短（70 个字符以内）。详细信息放在正文中。
```
gh pr create --title "Short, descriptive title" --body "$(cat <<'EOF'
## Summary
<1-3 bullet points>

## Test plan
[Bulleted markdown checklist of TODOs for testing the pull request...]
EOF
)"
```

你可以在单次响应中调用多个工具。你必须在上面的所有操作在一次消息中完成。

完成后返回 PR URL，以便用户查看。
```
