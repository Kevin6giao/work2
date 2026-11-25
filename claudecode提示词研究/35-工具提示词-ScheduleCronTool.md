# ScheduleCronTool 工具提示词

## 源文件路径

`src/tools/ScheduleCronTool/prompt.ts`

## 用途

定义定时任务调度工具（CronCreate、CronDelete、CronList）的系统提示词，指导模型如何调度定时执行的任务。支持一次性提醒和周期性任务，使用标准 5 字段 cron 表达式在用户本地时区运行。

## 原始英文提示词

### CronCreate 提示词

```
Schedule a prompt to be enqueued at a future time. Use for both recurring schedules and one-shot reminders.

Uses standard 5-field cron in the user's local timezone: minute hour day-of-month month day-of-week. "0 9 * * *" means 9am local — no timezone conversion needed.

## One-shot tasks (recurring: false)

For "remind me at X" or "at <time>, do Y" requests — fire once then auto-delete.
Pin minute/hour/day-of-month/month to specific values:
  "remind me at 2:30pm today to check the deploy" → cron: "30 14 <today_dom> <today_month> *", recurring: false
  "tomorrow morning, run the smoke test" → cron: "57 8 <tomorrow_dom> <tomorrow_month> *", recurring: false

## Recurring jobs (recurring: true, the default)

For "every N minutes" / "every hour" / "weekdays at 9am" requests:
  "*/5 * * * *" (every 5 min), "0 * * * *" (hourly), "0 9 * * 1-5" (weekdays at 9am local)

## Avoid the :00 and :30 minute marks when the task allows it

Every user who asks for "9am" gets `0 9`, and every user who asks for "hourly" gets `0 *` — which means requests from across the planet land on the API at the same instant. When the user's request is approximate, pick a minute that is NOT 0 or 30:
  "every morning around 9" → "57 8 * * *" or "3 9 * * *" (not "0 9 * * *")
  "hourly" → "7 * * * *" (not "0 * * * *")
  "in an hour or so, remind me to..." → pick whatever minute you land on, don't round

Only use minute 0 or 30 when the user names that exact time and clearly means it ("at 9:00 sharp", "at half past", coordinating with a meeting). When in doubt, nudge a few minutes early or late — the user will not notice, and the fleet will.

## Durability

By default (durable: false) the job lives only in this Claude session — nothing is written to disk, and the job is gone when Claude exits. Pass durable: true to write to .claude/scheduled_tasks.json so the job survives restarts. Only use durable: true when the user explicitly asks for the task to persist ("keep doing this every day", "set this up permanently"). Most "remind me in 5 minutes" / "check back in an hour" requests should stay session-only.

## Runtime behavior

Jobs only fire while the REPL is idle (not mid-query). Durable jobs persist to .claude/scheduled_tasks.json and survive session restarts — on next launch they resume automatically. One-shot durable tasks that were missed while the REPL was closed are surfaced for catch-up. Session-only jobs die with the process. The scheduler adds a small deterministic jitter on top of whatever you pick: recurring tasks fire up to 10% of their period late (max 15 min); one-shot tasks landing on :00 or :30 fire up to 90 s early. Picking an off-minute is still the bigger lever.

Recurring tasks auto-expire after 90 days — they fire one final time, then are deleted. This bounds session lifetime. Tell the user about the 90-day limit when scheduling recurring jobs.

Returns a job ID you can pass to CronDelete.
```

### CronDelete 描述与提示词

```
Cancel a cron job previously scheduled with CronCreate. Removes it from .claude/scheduled_tasks.json (durable jobs) or the in-memory session store (session-only jobs).
```

### CronList 描述与提示词

```
List all cron jobs scheduled via CronCreate, both durable (.claude/scheduled_tasks.json) and session-only.
```

## 中文翻译

### CronCreate 提示词

```
调度一个 prompt 在未来某个时间入队。用于周期性计划和一次性提醒。

使用用户本地时区的标准 5 字段 cron 表达式：minute hour day-of-month month day-of-week。"0 9 * * *" 表示本地时间上午 9 点——无需时区转换。

## 一次性任务（recurring: false）

用于"在 X 点提醒我"或"在 <时间> 做 Y"的请求——触发一次后自动删除。
将 minute/hour/day-of-month/month 固定为特定值：
  "今天下午 2:30 提醒我检查部署" → cron: "30 14 <today_dom> <today_month> *", recurring: false
  "明天早上运行冒烟测试" → cron: "57 8 <tomorrow_dom> <tomorrow_month> *", recurring: false

## 周期性任务（recurring: true，默认值）

用于"每 N 分钟"、"每小时"、"工作日早上 9 点"的请求：
  "*/5 * * * *"（每 5 分钟），"0 * * * *"（每小时），"0 9 * * 1-5"（工作日本地时间早上 9 点）

## 当任务允许时，避开 :00 和 :30 分钟标记

每个要求"9 点"的用户都得到 `0 9`，每个要求"每小时"的用户都得到 `0 *`——这意味着来自全球的请求会在同一时刻打到 API。当用户的请求是近似时间时，选择一个不是 0 或 30 的分钟数：
  "每天早上大约 9 点" → "57 8 * * *" 或 "3 9 * * *"（而不是 "0 9 * * *"）
  "每小时" → "7 * * * *"（而不是 "0 * * * *"）
  "大概一小时后提醒我..." → 选择你当前落到的分钟数，不要四舍五入

只有当用户明确指定了该时间并确实有此意图时（"9 点整"、"9 点半"、配合会议协调），才使用 0 或 30 分。如有疑虑，提前或推迟几分钟——用户不会注意到，但服务器集群会感谢你。

## 持久性（Durability）

默认情况下（durable: false），任务仅存在于当前 Claude 会话中——不会写入磁盘，Claude 退出时任务消失。传入 durable: true 会写入 .claude/scheduled_tasks.json，使任务在重启后存活。仅当用户明确要求任务持久化时（"每天持续执行"、"永久设置"）才使用 durable: true。大多数"5 分钟后提醒我"/"一小时后回查"的请求应保持为仅会话级别。

## 运行时行为

任务仅在 REPL 空闲时触发（非查询中间）。持久化任务保存到 .claude/scheduled_tasks.json 并在会话重启后存活——下次启动时自动恢复。在 REPL 关闭期间错过的一次性持久化任务会被重新展示以进行追赶。仅会话任务随进程消亡。调度器会在你选择的时间基础上添加少量确定性抖动：周期性任务最多延迟其周期的 10%（最多 15 分钟）触发；落在 :00 或 :30 的一次性任务最多提前 90 秒触发。选择非整分钟仍然是更大的优化手段。

周期性任务在 90 天后自动过期——它们最后一次触发后会被删除。这限制了会话生命周期。调度周期性任务时请告知用户 90 天的限制。

返回一个 job ID，可传递给 CronDelete。
```

### CronDelete 描述与提示词

```
取消之前通过 CronCreate 调度的 cron 任务。将其从 .claude/scheduled_tasks.json（持久化任务）或内存中的会话存储（仅会话任务）中移除。
```

### CronList 描述与提示词

```
列出通过 CronCreate 调度的所有 cron 任务，包括持久化的（.claude/scheduled_tasks.json）和仅会话的。
```

## 工具描述

- **CronCreate**: `Schedule a prompt to run at a future time — either recurring on a cron schedule, or once at a specific time. Pass durable: true to persist to .claude/scheduled_tasks.json; otherwise session-only.`
- **CronDelete**: `Cancel a scheduled cron job by ID`
- **CronList**: `List scheduled cron jobs`

所有提示词通过 `buildCronCreatePrompt()`、`buildCronDeletePrompt()`、`buildCronListPrompt()` 函数动态生成，根据持久化功能（`durableEnabled`）标志调整内容。默认最大任务存活天数为 90 天。

功能开关说明：
- `isKairosCronEnabled()` — 主开关，结合构建时 `AGENT_TRIGGERS` 标志和运行时 GrowthBook `tengu_kairos_cron` 门控
- `isDurableCronEnabled()` — 持久化任务开关，控制是否将任务写入磁盘
- `CLAUDE_CODE_DISABLE_CRON` 环境变量 — 本地覆盖，优先级最高
