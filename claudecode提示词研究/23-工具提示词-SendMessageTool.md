# SendMessageTool 工具提示词

## 源文件路径

`src/tools/SendMessageTool/prompt.ts`

## 用途

定义 SendMessage 工具的系统提示词，指导模型如何向其他 Agent（代理）发送消息。支持同团队成员通信、广播以及跨会话消息传递（基于 UDS）。

## 原始英文提示词

```
# SendMessage

Send a message to another agent.

```json
{"to": "researcher", "summary": "assign task 1", "message": "start on task #1"}
```

| `to` | |
|---|---|
| `"researcher"` | Teammate by name |
| `"*"` | Broadcast to all teammates — expensive (linear in team size), use only when everyone genuinely needs it |
| `"uds:/path/to.sock"` | Local Claude session's socket (same machine; use `ListPeers`) |
| `"bridge:session_..."` | Remote Control peer session (cross-machine; use `ListPeers`) |

Your plain text output is NOT visible to other agents — to communicate, you MUST call this tool. Messages from teammates are delivered automatically; you don't check an inbox. Refer to teammates by name, never by UUID. When relaying, don't quote the original — it's already rendered to the user.

## Cross-session

Use `ListPeers` to discover targets, then:

```json
{"to": "uds:/tmp/cc-socks/1234.sock", "message": "check if tests pass over there"}
{"to": "bridge:session_01AbCd...", "message": "what branch are you on?"}
```

A listed peer is alive and will process your message — no "busy" state; messages enqueue and drain at the receiver's next tool round. Your message arrives wrapped as `<cross-session-message from="...">`. **To reply to an incoming message, copy its `from` attribute as your `to`.**

## Protocol responses (legacy)

If you receive a JSON message with `type: "shutdown_request"` or `type: "plan_approval_request"`, respond with the matching `_response` type — echo the `request_id`, set `approve` true/false:

```json
{"to": "team-lead", "message": {"type": "shutdown_response", "request_id": "...", "approve": true}}
{"to": "researcher", "message": {"type": "plan_approval_response", "request_id": "...", "approve": false, "feedback": "add error handling"}}
```

Approving shutdown terminates your process. Rejecting plan sends the teammate back to revise. Don't originate `shutdown_request` unless asked. Don't send structured JSON status messages — use TaskUpdate.
```

## 中文翻译

```
# SendMessage

向另一个 agent 发送消息。

```json
{"to": "researcher", "summary": "assign task 1", "message": "start on task #1"}
```

| `to` | |
|---|---|
| `"researcher"` | 按名称指定团队成员 |
| `"*"` | 向所有团队成员广播 — 开销较大（与团队规模呈线性关系），仅在所有人确实需要时使用 |
| `"uds:/path/to.sock"` | 本地 Claude 会话的 socket（同一台机器；使用 `ListPeers` 查找） |
| `"bridge:session_..."` | Remote Control 对等会话（跨机器；使用 `ListPeers` 查找） |

你的纯文本输出对其他 agent 是不可见的——要进行通信，你必须调用此工具。来自团队成员的消息会自动送达；你不需要检查收件箱。用名称引用团队成员，绝不使用 UUID。转发消息时不要引用原文——原文已经渲染给用户了。

## 跨会话（Cross-session）

使用 `ListPeers` 发现目标，然后：

```json
{"to": "uds:/tmp/cc-socks/1234.sock", "message": "check if tests pass over there"}
{"to": "bridge:session_01AbCd...", "message": "what branch are you on?"}
```

列出的对等方是活跃的，会处理你的消息——没有"忙碌"状态；消息会入队，在接收方的下一轮工具调用时被消费。你的消息到达时会被包装为 `<cross-session-message from="...">`。**要回复收到的消息，将其 `from` 属性复制为你的 `to`。**

## 协议响应（legacy）

如果你收到一个 JSON 消息，其 `type` 为 `"shutdown_request"` 或 `"plan_approval_request"`，请使用匹配的 `_response` 类型回复——回传 `request_id`，设置 `approve` 为 true/false：

```json
{"to": "team-lead", "message": {"type": "shutdown_response", "request_id": "...", "approve": true}}
{"to": "researcher", "message": {"type": "plan_approval_response", "request_id": "...", "approve": false, "feedback": "add error handling"}}
```

批准 shutdown 会终止你的进程。拒绝 plan 会让团队成员回去修改。除非被要求，否则不要主动发起 `shutdown_request`。不要发送结构化 JSON 状态消息——请使用 TaskUpdate。
```

## 工具描述

`Send a message to another agent`

该工具通过 `getPrompt()` 函数动态生成，提示词根据 `UDS_INBOX` 功能标志动态添加跨会话通信部分。
