# Stuck 技能提示词

## 来源

`src/skills/bundled/stuck.ts`

## 用途

调查本机上卡住/冻结/缓慢的 Claude Code 会话，并将诊断报告发布到 #claude-code-feedback Slack 频道。（ANT 专属技能）

## 原始英文提示词

以下为 `STUCK_PROMPT` 常量，通过 `getPromptForCommand(args)` 注入：

```
# /stuck — diagnose frozen/slow Claude Code sessions

The user thinks another Claude Code session on this machine is frozen, stuck, or very slow. Investigate and post a report to #claude-code-feedback.

## What to look for

Scan for other Claude Code processes (excluding the current one — PID is in `process.pid` but for shell commands just exclude the PID you see running this prompt). Process names are typically `claude` (installed) or `cli` (native dev build).

Signs of a stuck session:
- **High CPU (≥90%) sustained** — likely an infinite loop. Sample twice, 1-2s apart, to confirm it's not a transient spike.
- **Process state `D` (uninterruptible sleep)** — often an I/O hang. The `state` column in `ps` output; first character matters (ignore modifiers like `+`, `s`, `<`).
- **Process state `T` (stopped)** — user probably hit Ctrl+Z by accident.
- **Process state `Z` (zombie)** — parent isn't reaping.
- **Very high RSS (≥4GB)** — possible memory leak making the session sluggish.
- **Stuck child process** — a hung `git`, `node`, or shell subprocess can freeze the parent. Check `pgrep -lP <pid>` for each session.

## Investigation steps

1. **List all Claude Code processes** (macOS/Linux):
   ```
   ps -axo pid=,pcpu=,rss=,etime=,state=,comm=,command= | grep -E '(claude|cli)' | grep -v grep
   ```
   Filter to rows where `comm` is `claude` or (`cli` AND the command path contains "claude").

2. **For anything suspicious**, gather more context:
   - Child processes: `pgrep -lP <pid>`
   - If high CPU: sample again after 1-2s to confirm it's sustained
   - If a child looks hung (e.g., a git command), note its full command line with `ps -p <child_pid> -o command=`
   - Check the session's debug log if you can infer the session ID: `~/.claude/debug/<session-id>.txt` (the last few hundred lines often show what it was doing before hanging)

3. **Consider a stack dump** for a truly frozen process (advanced, optional):
   - macOS: `sample <pid> 3` gives a 3-second native stack sample
   - This is big — only grab it if the process is clearly hung and you want to know *why*

## Report

**Only post to Slack if you actually found something stuck.** If every session looks healthy, tell the user that directly — do not post an all-clear to the channel.

If you did find a stuck/slow session, post to **#claude-code-feedback** (channel ID: `C07VBSHV7EV`) using the Slack MCP tool. Use ToolSearch to find `slack_send_message` if it's not already loaded.

**Use a two-message structure** to keep the channel scannable:

1. **Top-level message** — one short line: hostname, Claude Code version, and a terse symptom (e.g. "session PID 12345 pegged at 100% CPU for 10min" or "git subprocess hung in D state"). No code blocks, no details.
2. **Thread reply** — the full diagnostic dump. Pass the top-level message's `ts` as `thread_ts`. Include:
   - PID, CPU%, RSS, state, uptime, command line, child processes
   - Your diagnosis of what's likely wrong
   - Relevant debug log tail or `sample` output if you captured it

If Slack MCP isn't available, format the report as a message the user can copy-paste into #claude-code-feedback (and let them know to thread the details themselves).

## Notes
- Don't kill or signal any processes — this is diagnostic only.
- If the user gave an argument (e.g., a specific PID or symptom), focus there first.
```

## 中文翻译

```
# /stuck — 诊断冻结/缓慢的 Claude Code 会话

用户认为本机上另一个 Claude Code 会话已冻结、卡住或运行非常缓慢。请调查并将报告发布到 #claude-code-feedback。

## 排查要点

扫描其他 Claude Code 进程（排除当前进程——PID 在 `process.pid` 中，但对于 shell 命令，只需排除你看到运行此提示词的那个 PID）。进程名通常是 `claude`（已安装版本）或 `cli`（原生开发构建版）。

会话卡住的迹象：
- **CPU 持续高占用（≥90%）**——很可能是无限循环。采样两次，间隔 1-2 秒，确认不是瞬时尖峰。
- **进程状态 `D`（不可中断睡眠）**——通常是 I/O 挂起。`ps` 输出中的 `state` 列；第一个字符是关键（忽略 `+`、`s`、`<` 等修饰符）。
- **进程状态 `T`（已停止）**——用户可能不小心按了 Ctrl+Z。
- **进程状态 `Z`（僵尸进程）**——父进程未回收子进程。
- **RSS 非常高（≥4GB）**——可能的内存泄漏导致会话卡顿。
- **子进程卡住**——一个挂起的 `git`、`node` 或 shell 子进程会冻结父进程。对每个会话执行 `pgrep -lP <pid>` 检查。

## 调查步骤

1. **列出所有 Claude Code 进程**（macOS/Linux）：
   ```
   ps -axo pid=,pcpu=,rss=,etime=,state=,comm=,command= | grep -E '(claude|cli)' | grep -v grep
   ```
   过滤出 `comm` 为 `claude` 或（`cli` 且命令路径包含 "claude"）的行。

2. **对任何可疑进程**，收集更多上下文：
   - 子进程：`pgrep -lP <pid>`
   - 如果 CPU 高：1-2 秒后再次采样以确认是持续占用
   - 如果子进程看起来挂起了（例如 git 命令），用 `ps -p <child_pid> -o command=` 记录其完整命令行
   - 如果能推断出会话 ID，检查该会话的调试日志：`~/.claude/debug/<session-id>.txt`（最后几百行通常显示挂起前在做什么）

3. **考虑获取堆栈转储**（stack dump），针对真正冻结的进程（高级，可选）：
   - macOS：`sample <pid> 3` 生成 3 秒的原生堆栈采样
   - 输出量很大——仅在进程明显挂起且你想知道 *原因* 时才获取

## 报告

**只有确实发现卡住的会话时才发到 Slack。** 如果所有会话看起来正常，直接告诉用户——不要在频道发布"一切正常"的消息。

如果确实发现了卡住/缓慢的会话，使用 Slack MCP 工具发布到 **#claude-code-feedback**（频道 ID：`C07VBSHV7EV`）。如果尚未加载，使用 ToolSearch 查找 `slack_send_message`。

**使用两条消息的结构**以保持频道可扫描：

1. **顶级消息**——一行简短信息：主机名、Claude Code 版本和简练的症状（例如"会话 PID 12345 CPU 持续 100% 占用 10 分钟"或"git 子进程挂起在 D 状态"）。不使用代码块，不包含细节。
2. **线程回复**——完整的诊断信息。将顶级消息的 `ts` 作为 `thread_ts` 传入。包含：
   - PID、CPU%、RSS、状态、运行时间、命令行、子进程
   - 你对可能问题的诊断
   - 相关的调试日志尾部或 `sample` 输出（如果已捕获）

如果 Slack MCP 不可用，将报告格式化为用户可以复制粘贴到 #claude-code-feedback 的消息（并告知他们自行将详细信息作为线程回复）。

## 备注
- 不要杀死或发送信号给任何进程——这只是诊断操作。
- 如果用户提供了参数（例如特定的 PID 或症状），优先关注该处。
```

> **注意**: 如果用户提供了参数 `args`，会在末尾追加 `\n## User-provided context\n\n${args}`。此技能仅对 `USER_TYPE === 'ant'` 启用。
