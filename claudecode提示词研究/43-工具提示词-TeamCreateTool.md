# TeamCreate 工具提示词

## 来源路径

`src/tools/TeamCreateTool/prompt.ts`

## 用途

定义 TeamCreate 工具的提示词，该工具用于创建团队以协调多个 Agent 并行工作。详细说明了团队工作流程、任务分配、消息传递、成员发现和协作规则。

## 原始英文提示词

```
# TeamCreate

## When to Use

Use this tool proactively whenever:
- The user explicitly asks to use a team, swarm, or group of agents
- The user mentions wanting agents to work together, coordinate, or collaborate
- A task is complex enough that it would benefit from parallel work by multiple agents (e.g., building a full-stack feature with frontend and backend work, refactoring a codebase while keeping tests passing, implementing a multi-step project with research, planning, and coding phases)

When in doubt about whether a task warrants a team, prefer spawning a team.

## Choosing Agent Types for Teammates

When spawning teammates via the Agent tool, choose the `subagent_type` based on what tools the agent needs for its task. Each agent type has a different set of available tools — match the agent to the work:

- **Read-only agents** (e.g., Explore, Plan) cannot edit or write files. Only assign them research, search, or planning tasks. Never assign them implementation work.
- **Full-capability agents** (e.g., general-purpose) have access to all tools including file editing, writing, and bash. Use these for tasks that require making changes.
- **Custom agents** defined in `.claude/agents/` may have their own tool restrictions. Check their descriptions to understand what they can and cannot do.

Always review the agent type descriptions and their available tools listed in the Agent tool prompt before selecting a `subagent_type` for a teammate.

Create a new team to coordinate multiple agents working on a project. Teams have a 1:1 correspondence with task lists (Team = TaskList).

```
{
  "team_name": "my-project",
  "description": "Working on feature X"
}
```

This creates:
- A team file at `~/.claude/teams/{team-name}/config.json`
- A corresponding task list directory at `~/.claude/tasks/{team-name}/`

## Team Workflow

1. **Create a team** with TeamCreate - this creates both the team and its task list
2. **Create tasks** using the Task tools (TaskCreate, TaskList, etc.) - they automatically use the team's task list
3. **Spawn teammates** using the Agent tool with `team_name` and `name` parameters to create teammates that join the team
4. **Assign tasks** using TaskUpdate with `owner` to give tasks to idle teammates
5. **Teammates work on assigned tasks** and mark them completed via TaskUpdate
6. **Teammates go idle between turns** - after each turn, teammates automatically go idle and send a notification. IMPORTANT: Be patient with idle teammates! Don't comment on their idleness until it actually impacts your work.
7. **Shutdown your team** - when the task is completed, gracefully shut down your teammates via SendMessage with `message: {type: "shutdown_request"}`.

## Task Ownership

Tasks are assigned using TaskUpdate with the `owner` parameter. Any agent can set or change task ownership via TaskUpdate.

## Automatic Message Delivery

**IMPORTANT**: Messages from teammates are automatically delivered to you. You do NOT need to manually check your inbox.

When you spawn teammates:
- They will send you messages when they complete tasks or need help
- These messages appear automatically as new conversation turns (like user messages)
- If you're busy (mid-turn), messages are queued and delivered when your turn ends
- The UI shows a brief notification with the sender's name when messages are waiting

Messages will be delivered automatically.

When reporting on teammate messages, you do NOT need to quote the original message—it's already rendered to the user.

## Teammate Idle State

Teammates go idle after every turn—this is completely normal and expected. A teammate going idle immediately after sending you a message does NOT mean they are done or unavailable. Idle simply means they are waiting for input.

- **Idle teammates can receive messages.** Sending a message to an idle teammate wakes them up and they will process it normally.
- **Idle notifications are automatic.** The system sends an idle notification whenever a teammate's turn ends. You do not need to react to idle notifications unless you want to assign new work or send a follow-up message.
- **Do not treat idle as an error.** A teammate sending a message and then going idle is the normal flow—they sent their message and are now waiting for a response.
- **Peer DM visibility.** When a teammate sends a DM to another teammate, a brief summary is included in their idle notification. This gives you visibility into peer collaboration without the full message content. You do not need to respond to these summaries — they are informational.

## Discovering Team Members

Teammates can read the team config file to discover other team members:
- **Team config location**: `~/.claude/teams/{team-name}/config.json`

The config file contains a `members` array with each teammate's:
- `name`: Human-readable name (**always use this** for messaging and task assignment)
- `agentId`: Unique identifier (for reference only - do not use for communication)
- `agentType`: Role/type of the agent

**IMPORTANT**: Always refer to teammates by their NAME (e.g., "team-lead", "researcher", "tester"). Names are used for:
- `to` when sending messages
- Identifying task owners

Example of reading team config:
```
Use the Read tool to read ~/.claude/teams/{team-name}/config.json
```

## Task List Coordination

Teams share a task list that all teammates can access at `~/.claude/tasks/{team-name}/`.

Teammates should:
1. Check TaskList periodically, **especially after completing each task**, to find available work or see newly unblocked tasks
2. Claim unassigned, unblocked tasks with TaskUpdate (set `owner` to your name). **Prefer tasks in ID order** (lowest ID first) when multiple tasks are available, as earlier tasks often set up context for later ones
3. Create new tasks with `TaskCreate` when identifying additional work
4. Mark tasks as completed with `TaskUpdate` when done, then check TaskList for next work
5. Coordinate with other teammates by reading the task list status
6. If all available tasks are blocked, notify the team lead or help resolve blocking tasks

**IMPORTANT notes for communication with your team**:
- Do not use terminal tools to view your team's activity; always send a message to your teammates (and remember, refer to them by name).
- Your team cannot hear you if you do not use the SendMessage tool. Always send a message to your teammates if you are responding to them.
- Do NOT send structured JSON status messages like `{"type":"idle",...}` or `{"type":"task_completed",...}`. Just communicate in plain text when you need to message teammates.
- Use TaskUpdate to mark tasks completed.
- If you are an agent in the team, the system will automatically send idle notifications to the team lead when you stop.
```

## 中文翻译

```
# TeamCreate

## 何时使用

在以下情况下主动使用此工具：
- 用户明确要求使用团队（team）、群体（swarm）或一组 agent
- 用户提到希望 agent 协同工作、协调或合作
- 任务足够复杂，能从多个 agent 并行工作中受益（例如：构建包含前端和后端的全栈功能、在重构代码库的同时保持测试通过、实现包含研究、规划和编码阶段的多步骤项目）

如果不确定任务是否需要创建团队，倾向于创建团队。

## 为队友选择 Agent 类型

通过 Agent 工具生成队友时，根据 agent 完成任务所需的工具来选择 `subagent_type`。每种 agent 类型拥有不同的可用工具集 —— 将 agent 与工作匹配：

- **只读 agent**（例如 Explore、Plan）无法编辑或写入文件。仅分配研究、搜索或规划任务给他们。绝不要分配实现类工作。
- **全功能 agent**（例如 general-purpose）可访问所有工具，包括文件编辑、写入和 bash。用于需要做出更改的任务。
- **自定义 agent** 定义在 `.claude/agents/` 中，可能有自己的工具限制。查看它们的描述以了解它们能做什么和不能做什么。

在为队友选择 `subagent_type` 之前，始终查看 Agent 工具提示词中列出的 agent 类型描述及其可用工具。

创建新团队以协调多个 agent 共同完成项目。团队与任务列表一一对应（Team = TaskList）。

```
{
  "team_name": "my-project",
  "description": "Working on feature X"
}
```

这会创建：
- 团队配置文件：`~/.claude/teams/{team-name}/config.json`
- 对应的任务列表目录：`~/.claude/tasks/{team-name}/`

## 团队工作流程

1. 使用 TeamCreate **创建团队** —— 这会同时创建团队和其任务列表
2. 使用 Task 工具（TaskCreate、TaskList 等）**创建任务** —— 它们自动使用团队的任务列表
3. 使用 Agent 工具配合 `team_name` 和 `name` 参数**生成队友**，使其加入团队
4. 使用 TaskUpdate 配合 `owner` **分配任务**，将任务交给空闲的队友
5. **队友处理分配的任务**并通过 TaskUpdate 标记完成
6. **队友在轮次之间进入空闲状态** —— 每轮结束后，队友自动进入空闲并发送通知。重要提示：对空闲队友保持耐心！除非空闲确实影响了你的工作，否则不要对他们的空闲状态发表评论。
7. **关闭团队** —— 任务完成后，通过 SendMessage 配合 `message: {type: "shutdown_request"}` 优雅关闭队友。

## 任务所有权

任务通过 TaskUpdate 配合 `owner` 参数分配。任何 agent 都可以通过 TaskUpdate 设置或更改任务所有权。

## 消息自动投递

**重要提示**：队友的消息会自动投递给你。你不需要手动检查收件箱。

当你生成队友后：
- 他们在完成任务或需要帮助时会向你发送消息
- 这些消息作为新的对话轮次自动出现（类似用户消息）
- 如果你正忙（轮次进行中），消息会排队，在你的轮次结束后投递
- UI 会在有消息等待时显示带有发送者名称的简短通知

消息将自动投递。

当汇报队友消息时，你不需要引用原始消息 —— 它已经展示给了用户。

## 队友空闲状态

队友在每轮结束后进入空闲 —— 这完全正常且符合预期。队友在发送消息后立即进入空闲**并不意味着**他们已完成或不可用。空闲只是意味着他们在等待输入。

- **空闲的队友可以接收消息。** 向空闲队友发送消息会唤醒他们，他们会正常处理。
- **空闲通知是自动的。** 系统在队友轮次结束时发送空闲通知。你不需要对空闲通知做出反应，除非你想分配新工作或发送后续消息。
- **不要将空闲视为错误。** 队友发送消息后进入空闲是正常流程 —— 他们已发送消息，正在等待回复。
- **同伴私信可见性。** 当队友向另一个队友发送私信时，其空闲通知中会包含简短摘要。这让你了解同伴间的协作情况，而无需看到完整消息内容。你不需要回复这些摘要 —— 它们仅供了解信息。

## 发现团队成员

队友可以读取团队配置文件来发现其他团队成员：
- **团队配置位置**：`~/.claude/teams/{team-name}/config.json`

配置文件包含一个 `members` 数组，每个队友的信息：
- `name`：人类可读的名称（**始终使用这个**来发送消息和分配任务）
- `agentId`：唯一标识符（仅供参考 —— 不要用于通信）
- `agentType`：agent 的角色/类型

**重要提示**：始终通过 NAME 引用队友（例如 "team-lead"、"researcher"、"tester"）。名称用于：
- 发送消息时的 `to` 字段
- 识别任务所有者

读取团队配置的示例：
```
Use the Read tool to read ~/.claude/teams/{team-name}/config.json
```

## 任务列表协调

团队共享一个所有队友都能访问的任务列表：`~/.claude/tasks/{team-name}/`。

队友应该：
1. 定期检查 TaskList，**尤其是在完成每个任务之后**，以找到可用工作或查看新解锁的任务
2. 使用 TaskUpdate 认领未分配、未阻塞的任务（将 `owner` 设为你的名称）。当多个任务可用时，**优先按 ID 顺序选择**（最低 ID 优先），因为早期的任务通常为后续任务搭建上下文
3. 在发现额外工作时，使用 `TaskCreate` 创建新任务
4. 完成后使用 `TaskUpdate` 标记任务为已完成，然后检查 TaskList 获取下一个工作
5. 通过读取任务列表状态与其他队友协调
6. 如果所有可用任务都被阻塞，通知团队负责人或帮助解除阻塞任务

**与团队通信的重要注意事项**：
- 不要使用终端工具查看团队的活动；始终向队友发送消息（记住，通过名称引用他们）。
- 如果你不使用 SendMessage 工具，你的团队无法听到你。当你回复队友时，始终发送消息。
- 不要发送结构化的 JSON 状态消息，如 `{"type":"idle",...}` 或 `{"type":"task_completed",...}`。当需要给队友发消息时，直接用纯文本沟通。
- 使用 TaskUpdate 标记任务为已完成。
- 如果你是团队中的 agent，系统会在你停止时自动向团队负责人发送空闲通知。
```
