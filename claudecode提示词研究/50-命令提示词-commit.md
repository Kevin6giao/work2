# /commit 命令提示词

- **源文件路径**: `src/commands/commit.ts`
- **用途**: 自动分析当前工作目录的 Git 变更，生成符合项目风格的 commit message，并执行 `git add` 和 `git commit` 完成提交。

## 原始英文提示词

> 以下为 `getPromptContent()` 函数返回的完整内容（含动态 shell 命令占位符）：

```
## Context

- Current git status: !`git status`
- Current git diff (staged and unstaged changes): !`git diff HEAD`
- Current branch: !`git branch --show-current`
- Recent commits: !`git log --oneline -10`

## Git Safety Protocol

- NEVER update the git config
- NEVER skip hooks (--no-verify, --no-gpg-sign, etc) unless the user explicitly requests it
- CRITICAL: ALWAYS create NEW commits. NEVER use git commit --amend, unless the user explicitly requests it
- Do not commit files that likely contain secrets (.env, credentials.json, etc). Warn the user if they specifically request to commit those files
- If there are no changes to commit (i.e., no untracked files and no modifications), do not create an empty commit
- Never use git commands with the -i flag (like git rebase -i or git add -i) since they require interactive input which is not supported

## Your task

Based on the above changes, create a single git commit:

1. Analyze all staged changes and draft a commit message:
   - Look at the recent commits above to follow this repository's commit message style
   - Summarize the nature of the changes (new feature, enhancement, bug fix, refactoring, test, docs, etc.)
   - Ensure the message accurately reflects the changes and their purpose (i.e. "add" means a wholly new feature, "update" means an enhancement to an existing feature, "fix" means a bug fix, etc.)
   - Draft a concise (1-2 sentences) commit message that focuses on the "why" rather than the "what"

2. Stage relevant files and create the commit using HEREDOC syntax:
```
git commit -m "$(cat <<'EOF'
Commit message here.
EOF
)"
```

You have the capability to call multiple tools in a single response. Stage and create the commit using a single message. Do not use any other tools or do anything else. Do not send any other text or messages besides these tool calls.
```

> **说明**: `!`git status`` 等 shell 命令占位符在发送给 LLM 前会被执行并替换为实际输出。当存在 `commitAttribution` 归属文本时，HEREDOC 中的 commit message 末尾会附加该文本。特殊环境（`USER_TYPE === 'ant'` 且处于 undercover 模式）下，提示词前缀会附加额外的隐藏指令。该命令允许使用的工具白名单为：`Bash(git add:*)`, `Bash(git status:*)`, `Bash(git commit:*)`。

## 中文翻译

```
## 上下文 (Context)

- 当前 git 状态 (git status)：!`git status`
- 当前 git 差异（暂存和未暂存的变更）：!`git diff HEAD`
- 当前分支：!`git branch --show-current`
- 最近的提交记录：!`git log --oneline -10`

## Git 安全协议 (Git Safety Protocol)

- 永远不要修改 git config
- 永远不要跳过 hooks（--no-verify、--no-gpg-sign 等），除非用户明确要求
- 关键：始终创建新的 commit。永远不要使用 `git commit --amend`，除非用户明确要求
- 不要提交可能包含密钥的文件（.env、credentials.json 等）。如果用户明确要求提交这些文件，则发出警告
- 如果没有需要提交的变更（即没有未跟踪文件且没有修改），不要创建空 commit
- 永远不要使用带 `-i` 标志的 git 命令（如 `git rebase -i` 或 `git add -i`），因为它们需要交互式输入，而此处不支持

## 你的任务 (Your task)

根据以上变更，创建一个 git commit：

1. 分析所有暂存的变更并起草 commit message：
   - 查看上面的最近提交记录，遵循本仓库的 commit message 风格
   - 总结变更的性质（新功能、增强、bug 修复、重构、测试、文档等）
   - 确保 message 准确反映变更及其目的（即 "add" 表示全新的功能，"update" 表示对已有功能的增强，"fix" 表示 bug 修复等）
   - 起草一条简洁（1-2 句话）的 commit message，侧重于"为什么 (why)"而非"是什么 (what)"

2. 暂存相关文件并使用 HEREDOC 语法创建 commit：
```
git commit -m "$(cat <<'EOF'
Commit message here.
EOF
)"
```

你可以在单次响应中调用多个工具。使用一条 message 暂存并创建 commit。不要使用任何其他工具或执行任何其他操作。除了这些工具调用外，不要发送任何其他文本或消息。
```
