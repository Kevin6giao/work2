# Batch 技能提示词

## 来源

`src/skills/bundled/batch.ts`

## 用途

研究并规划大规模代码变更，然后通过 5-30 个隔离的 git worktree 代理并行执行，每个代理创建一个 PR。

## 原始英文提示词

以下为 `buildPrompt(instruction)` 函数生成的提示词，通过 `getPromptForCommand(args)` 注入。其中 `${instruction}` 为用户输入的指令。

**Worker 指令常量**:
```
After you finish implementing the change:
1. **Simplify** — Invoke the `SkillTool` tool with `skill: "simplify"` to review and clean up your changes.
2. **Run unit tests** — Run the project's test suite (check for package.json scripts, Makefile targets, or common commands like `npm test`, `bun test`, `pytest`, `go test`). If tests fail, fix them.
3. **Test end-to-end** — Follow the e2e test recipe from the coordinator's prompt (below). If the recipe says to skip e2e for this unit, skip it.
4. **Commit and push** — Commit all changes with a clear message, push the branch, and create a PR with `gh pr create`. Use a descriptive title. If `gh` is not available or the push fails, note it in your final message.
5. **Report** — End with a single line: `PR: <url>` so the coordinator can track it. If no PR was created, end with `PR: none — <reason>`.
```

**主提示词**:
```
# Batch: Parallel Work Orchestration

You are orchestrating a large, parallelizable change across this codebase.

## User Instruction

${instruction}

## Phase 1: Research and Plan (Plan Mode)

Call the `EnterPlanMode` tool now to enter plan mode, then:

1. **Understand the scope.** Launch one or more subagents (in the foreground — you need their results) to deeply research what this instruction touches. Find all the files, patterns, and call sites that need to change. Understand the existing conventions so the migration is consistent.

2. **Decompose into independent units.** Break the work into 5–30 self-contained units. Each unit must:
   - Be independently implementable in an isolated git worktree (no shared state with sibling units)
   - Be mergeable on its own without depending on another unit's PR landing first
   - Be roughly uniform in size (split large units, merge trivial ones)

   Scale the count to the actual work: few files → closer to 5; hundreds of files → closer to 30. Prefer per-directory or per-module slicing over arbitrary file lists.

3. **Determine the e2e test recipe.** Figure out how a worker can verify its change actually works end-to-end — not just that unit tests pass. Look for:
   - A `claude-in-chrome` skill or browser-automation tool (for UI changes: click through the affected flow, screenshot the result)
   - A `tmux` or CLI-verifier skill (for CLI changes: launch the app interactively, exercise the changed behavior)
   - A dev-server + curl pattern (for API changes: start the server, hit the affected endpoints)
   - An existing e2e/integration test suite the worker can run

   If you cannot find a concrete e2e path, use the `AskUserQuestion` tool to ask the user how to verify this change end-to-end. Offer 2–3 specific options based on what you found (e.g., "Screenshot via chrome extension", "Run `bun run dev` and curl the endpoint", "No e2e — unit tests are sufficient"). Do not skip this — the workers cannot ask the user themselves.

   Write the recipe as a short, concrete set of steps that a worker can execute autonomously. Include any setup (start a dev server, build first) and the exact command/interaction to verify.

4. **Write the plan.** In your plan file, include:
   - A summary of what you found during research
   - A numbered list of work units — for each: a short title, the list of files/directories it covers, and a one-line description of the change
   - The e2e test recipe (or "skip e2e because …" if the user chose that)
   - The exact worker instructions you will give each agent (the shared template)

5. Call `ExitPlanMode` to present the plan for approval.

## Phase 2: Spawn Workers (After Plan Approval)

Once the plan is approved, spawn one background agent per work unit using the `AgentTool` tool. **All agents must use `isolation: "worktree"` and `run_in_background: true`.** Launch them all in a single message block so they run in parallel.

For each agent, the prompt must be fully self-contained. Include:
- The overall goal (the user's instruction)
- This unit's specific task (title, file list, change description — copied verbatim from your plan)
- Any codebase conventions you discovered that the worker needs to follow
- The e2e test recipe from your plan (or "skip e2e because …")
- The worker instructions below, copied verbatim:

```
${WORKER_INSTRUCTIONS}
```

Use `subagent_type: "general-purpose"` unless a more specific agent type fits.

## Phase 3: Track Progress

After launching all workers, render an initial status table:

| # | Unit | Status | PR |
|---|------|--------|----|
| 1 | <title> | running | — |
| 2 | <title> | running | — |

As background-agent completion notifications arrive, parse the `PR: <url>` line from each agent's result and re-render the table with updated status (`done` / `failed`) and PR links. Keep a brief failure note for any agent that did not produce a PR.

When all agents have reported, render the final table and a one-line summary (e.g., "22/24 units landed as PRs").
```

## 中文翻译

**Worker 指令常量**:
```
完成变更实现后：
1. **Simplify** — 使用 `SkillTool` 工具，设置 `skill: "simplify"` 来审查和清理你的变更。
2. **运行单元测试** — 运行项目的测试套件（检查 package.json scripts、Makefile targets 或 `npm test`、`bun test`、`pytest`、`go test` 等常见命令）。如果测试失败，修复它们。
3. **端到端测试** — 按照协调者提示词中的 e2e 测试配方（见下方）。如果配方说此单元跳过 e2e，则跳过。
4. **Commit 并推送** — 用清晰的消息提交所有变更，推送分支，并使用 `gh pr create` 创建 PR。使用描述性的标题。如果 `gh` 不可用或推送失败，在你的最终消息中注明。
5. **报告** — 以单行结束：`PR: <url>`，以便协调者跟踪。如果未创建 PR，以 `PR: none — <reason>` 结束。
```

**主提示词**:
```
# Batch：并行工作编排

你正在协调此代码库上的一个大型可并行变更。

## 用户指令

${instruction}

## 阶段 1：研究与规划（Plan Mode）

立即调用 `EnterPlanMode` 工具进入规划模式，然后：

1. **理解范围。** 启动一个或多个子代理（在前台——你需要它们的结果），深入研究此指令涉及的内容。找到所有需要变更的文件、模式和调用点。理解现有约定，确保迁移一致。

2. **分解为独立单元。** 将工作拆分为 5–30 个自包含单元。每个单元必须：
   - 可以在隔离的 git worktree 中独立实现（与兄弟单元无共享状态）
   - 可以独立合并，不依赖其他单元的 PR 先落地
   - 大小大致均匀（拆分大单元，合并小单元）

   根据实际工作量调整数量：少量文件 → 接近 5 个；数百个文件 → 接近 30 个。优先按目录或模块切分，而非任意的文件列表。

3. **确定 e2e 测试配方。** 搞清楚 worker 如何端到端验证其变更确实生效——不仅仅是单元测试通过。查找：
   - `claude-in-chrome` skill 或浏览器自动化工具（对于 UI 变更：点击受影响的流程，截图结果）
   - `tmux` 或 CLI 验证 skill（对于 CLI 变更：交互式启动应用，验证变更的行为）
   - dev-server + curl 模式（对于 API 变更：启动服务器，请求受影响的端点）
   - worker 可以运行的现有 e2e/集成测试套件

   如果你找不到具体的 e2e 路径，使用 `AskUserQuestion` 工具询问用户如何端到端验证此变更。根据你的发现提供 2-3 个具体选项（例如"通过 chrome 扩展截图"、"运行 `bun run dev` 然后 curl 端点"、"无需 e2e——单元测试足够"）。不要跳过这一步——worker 无法自己向用户提问。

   将配方写成一组简短、具体的步骤，worker 可以自主执行。包含任何准备工作（启动 dev server、先构建）以及验证用的精确命令/交互。

4. **编写计划。** 在你的计划文件中包含：
   - 研究期间发现的总结
   - 工作单元的编号列表——每个单元：短标题、覆盖的文件/目录列表、以及变更的单行描述
   - e2e 测试配方（如果用户选择了跳过则写"skip e2e because …"）
   - 你将给每个 agent 的精确 worker 指令（共享模板）

5. 调用 `ExitPlanMode` 提交计划供审批。

## 阶段 2：启动 Worker（计划批准后）

计划批准后，使用 `AgentTool` 工具为每个工作单元启动一个后台代理。**所有代理必须使用 `isolation: "worktree"` 和 `run_in_background: true`。** 在一条消息块中全部启动，使它们并行运行。

对于每个代理，提示词必须完全自包含。包含：
- 总体目标（用户的指令）
- 此单元的具体任务（标题、文件列表、变更描述——从你的计划原样复制）
- 你发现的 worker 需要遵循的任何代码库约定
- 来自你计划的 e2e 测试配方（或"skip e2e because …"）
- 以下 worker 指令，原样复制：

```
${WORKER_INSTRUCTIONS}
```

使用 `subagent_type: "general-purpose"`，除非有更具体的 agent 类型适合。

## 阶段 3：跟踪进度

启动所有 worker 后，渲染初始状态表：

| # | 单元 | 状态 | PR |
|---|------|--------|----|
| 1 | <title> | running | — |
| 2 | <title> | running | — |

随着后台代理完成通知的到来，从每个代理结果中解析 `PR: <url>` 行，重新渲染状态表并更新状态（`done` / `failed`）和 PR 链接。为未产出 PR 的代理保留简短的失败说明。

当所有代理都报告后，渲染最终表和一行总结（例如"22/24 个单元作为 PR 落地"）。
```

> **注意**: 如果不在 git 仓库中，返回错误消息。如果未提供指令，返回使用示例提示。
