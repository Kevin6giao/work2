# TeamDelete 工具提示词

## 来源路径

`src/tools/TeamDeleteTool/prompt.ts`

## 用途

定义 TeamDelete 工具的提示词，该工具用于在团队工作完成后删除团队和任务目录，清理资源。要求先关闭所有活跃成员才能删除。

## 原始英文提示词

```
# TeamDelete

Remove team and task directories when the swarm work is complete.

This operation:
- Removes the team directory (`~/.claude/teams/{team-name}/`)
- Removes the task directory (`~/.claude/tasks/{team-name}/`)
- Clears team context from the current session

**IMPORTANT**: TeamDelete will fail if the team still has active members. Gracefully terminate teammates first, then call TeamDelete after all teammates have shut down.

Use this when all teammates have finished their work and you want to clean up the team resources. The team name is automatically determined from the current session's team context.
```

## 中文翻译

```
# TeamDelete

当群体（swarm）工作完成时，删除团队和任务目录。

此操作将：
- 删除团队目录（`~/.claude/teams/{team-name}/`）
- 删除任务目录（`~/.claude/tasks/{team-name}/`）
- 清除当前会话中的团队上下文

**重要提示**：如果团队仍有活跃成员，TeamDelete 将会失败。请先优雅地终止队友，然后在所有队友关闭后再调用 TeamDelete。

当所有队友都已完成工作且你希望清理团队资源时使用此工具。团队名称自动从当前会话的团队上下文中确定。
```
