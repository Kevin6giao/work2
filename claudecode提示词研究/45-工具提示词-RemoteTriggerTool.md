# RemoteTrigger 工具提示词

## 来源路径

`src/tools/RemoteTriggerTool/prompt.ts`

## 用途

定义 RemoteTrigger 工具的提示词，该工具用于通过 claude.ai CCR API 管理已调度的远程 Claude Code Agent（触发器）。认证在进程内处理，OAuth 令牌不会暴露到 shell 中。

## 原始英文提示词

### 工具描述 (DESCRIPTION)

```
Manage scheduled remote Claude Code agents (triggers) via the claude.ai CCR API. Auth is handled in-process — the token never reaches the shell.
```

### 主提示词 (PROMPT)

```
Call the claude.ai remote-trigger API. Use this instead of curl — the OAuth token is added automatically in-process and never exposed.

Actions:
- list: GET /v1/code/triggers
- get: GET /v1/code/triggers/{trigger_id}
- create: POST /v1/code/triggers (requires body)
- update: POST /v1/code/triggers/{trigger_id} (requires body, partial update)
- run: POST /v1/code/triggers/{trigger_id}/run

The response is the raw JSON from the API.
```

## 中文翻译

### 工具描述 (DESCRIPTION)

```
通过 claude.ai CCR API 管理已调度的远程 Claude Code agent（触发器）。认证在进程内处理 —— token 不会暴露到 shell。
```

### 主提示词 (PROMPT)

```
调用 claude.ai remote-trigger API。请使用此工具代替 curl —— OAuth token 会在进程内自动添加，不会被暴露。

操作（Actions）：
- list: GET /v1/code/triggers
- get: GET /v1/code/triggers/{trigger_id}
- create: POST /v1/code/triggers（需要 body）
- update: POST /v1/code/triggers/{trigger_id}（需要 body，部分更新）
- run: POST /v1/code/triggers/{trigger_id}/run

返回值是来自 API 的原始 JSON。
```
