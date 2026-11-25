# Loop 技能提示词

## 来源

`src/skills/bundled/loop.ts`

## 用途

按重复间隔运行提示词或斜杠命令（例如 `/loop 5m /foo`，默认 10 分钟）。将用户输入解析为 cron 表达式并调度定时任务。

## 原始英文提示词

以下为 `buildPrompt(args)` 函数生成的提示词，通过 `getPromptForCommand(args)` 注入。

**无参数时返回的使用说明**:
```
Usage: /loop [interval] <prompt>

Run a prompt or slash command on a recurring interval.

Intervals: Ns, Nm, Nh, Nd (e.g. 5m, 30m, 2h, 1d). Minimum granularity is 1 minute.
If no interval is specified, defaults to 10m.

Examples:
  /loop 5m /babysit-prs
  /loop 30m check the deploy
  /loop 1h /standup 1
  /loop check the deploy          (defaults to 10m)
  /loop check the deploy every 20m
```

**有参数时返回的主提示词**:
```
# /loop — schedule a recurring prompt

Parse the input below into `[interval] <prompt…>` and schedule it with ScheduleCronTool.

## Parsing (in priority order)

1. **Leading token**: if the first whitespace-delimited token matches `^\d+[smhd]$` (e.g. `5m`, `2h`), that's the interval; the rest is the prompt.
2. **Trailing "every" clause**: otherwise, if the input ends with `every <N><unit>` or `every <N> <unit-word>` (e.g. `every 20m`, `every 5 minutes`, `every 2 hours`), extract that as the interval and strip it from the prompt. Only match when what follows "every" is a time expression — `check every PR` has no interval.
3. **Default**: otherwise, interval is `10m` and the entire input is the prompt.

If the resulting prompt is empty, show usage `/loop [interval] <prompt>` and stop — do not call ScheduleCronTool.

Examples:
- `5m /babysit-prs` → interval `5m`, prompt `/babysit-prs` (rule 1)
- `check the deploy every 20m` → interval `20m`, prompt `check the deploy` (rule 2)
- `run tests every 5 minutes` → interval `5m`, prompt `run tests` (rule 2)
- `check the deploy` → interval `10m`, prompt `check the deploy` (rule 3)
- `check every PR` → interval `10m`, prompt `check every PR` (rule 3 — "every" not followed by time)
- `5m` → empty prompt → show usage

## Interval → cron

Supported suffixes: `s` (seconds, rounded up to nearest minute, min 1), `m` (minutes), `h` (hours), `d` (days). Convert:

| Interval pattern      | Cron expression     | Notes                                    |
|-----------------------|---------------------|------------------------------------------|
| `Nm` where N ≤ 59   | `*/N * * * *`     | every N minutes                          |
| `Nm` where N ≥ 60   | `0 */H * * *`     | round to hours (H = N/60, must divide 24)|
| `Nh` where N ≤ 23   | `0 */N * * *`     | every N hours                            |
| `Nd`                | `0 0 */N * *`     | every N days at midnight local           |
| `Ns`                | treat as `ceil(N/60)m` | cron minimum granularity is 1 minute  |

**If the interval doesn't cleanly divide its unit** (e.g. `7m` → `*/7 * * * *` gives uneven gaps at :56→:00; `90m` → 1.5h which cron can't express), pick the nearest clean interval and tell the user what you rounded to before scheduling.

## Action

1. Call ScheduleCronTool with:
   - `cron`: the expression from the table above
   - `prompt`: the parsed prompt from above, verbatim (slash commands are passed through unchanged)
   - `recurring`: `true`
2. Briefly confirm: what's scheduled, the cron expression, the human-readable cadence, that recurring tasks auto-expire after 30 days, and that they can cancel sooner with ScheduleCronTool delete (include the job ID).
3. **Then immediately execute the parsed prompt now** — don't wait for the first cron fire. If it's a slash command, invoke it via the Skill tool; otherwise act on it directly.

## Input

${args}
```

## 中文翻译

**无参数时返回的使用说明**:
```
Usage: /loop [interval] <prompt>

按重复间隔运行提示词或斜杠命令。

间隔格式：Ns、Nm、Nh、Nd（例如 5m、30m、2h、1d）。最小粒度为 1 分钟。
如果未指定间隔，默认为 10m。

示例：
  /loop 5m /babysit-prs
  /loop 30m check the deploy
  /loop 1h /standup 1
  /loop check the deploy          (默认 10m)
  /loop check the deploy every 20m
```

**有参数时返回的主提示词**:
```
# /loop — 调度重复提示词

将以下输入解析为 `[interval] <prompt…>` 并使用 ScheduleCronTool 调度。

## 解析规则（按优先级）

1. **前导 token**：如果第一个空格分隔的 token 匹配 `^\d+[smhd]$`（例如 `5m`、`2h`），则该 token 为间隔，其余为提示词。
2. **尾随 "every" 子句**：否则，如果输入以 `every <N><unit>` 或 `every <N> <unit-word>` 结尾（例如 `every 20m`、`every 5 minutes`、`every 2 hours`），提取该部分作为间隔并从提示词中移除。仅当"every"后面跟的是时间表达式时才匹配——`check every PR` 不包含间隔。
3. **默认**：否则，间隔为 `10m`，整个输入为提示词。

如果解析后提示词为空，显示用法 `/loop [interval] <prompt>` 并停止——不要调用 ScheduleCronTool。

示例：
- `5m /babysit-prs` → 间隔 `5m`，提示词 `/babysit-prs`（规则 1）
- `check the deploy every 20m` → 间隔 `20m`，提示词 `check the deploy`（规则 2）
- `run tests every 5 minutes` → 间隔 `5m`，提示词 `run tests`（规则 2）
- `check the deploy` → 间隔 `10m`，提示词 `check the deploy`（规则 3）
- `check every PR` → 间隔 `10m`，提示词 `check every PR`（规则 3——"every"后不跟时间）
- `5m` → 提示词为空 → 显示用法

## 间隔 → cron

支持的后缀：`s`（秒，向上取整到分钟，最小 1）、`m`（分钟）、`h`（小时）、`d`（天）。转换规则：

| 间隔模式           | Cron 表达式        | 说明                                     |
|---------------------|---------------------|------------------------------------------|
| `Nm`，N ≤ 59       | `*/N * * * *`     | 每 N 分钟                                |
| `Nm`，N ≥ 60       | `0 */H * * *`     | 取整到小时（H = N/60，必须能整除 24）    |
| `Nh`，N ≤ 23       | `0 */N * * *`     | 每 N 小时                                |
| `Nd`               | `0 0 */N * *`     | 每 N 天在本地午夜执行                     |
| `Ns`               | 按照向上取整(N/60)m 处理 | cron 最小粒度为 1 分钟               |

**如果间隔不能整除其单位**（例如 `7m` → `*/7 * * * *` 在 :56→:00 处产生不均匀间隔；`90m` → 1.5h，cron 无法表达），选择最接近的整除间隔，并在调度前告知用户你做了怎样的取整。

## 操作

1. 使用以下参数调用 ScheduleCronTool：
   - `cron`：上表中的表达式
   - `prompt`：上面解析出的提示词，原样传递（slash 命令原样透传）
   - `recurring`：`true`
2. 简要确认：调度内容、cron 表达式、人类可读的执行频率、重复任务 30 天后自动过期、以及可以通过 ScheduleCronTool delete 更早取消（包含 job ID）。
3. **然后立即执行解析出的提示词**——不要等待第一次 cron 触发。如果是 slash 命令，通过 Skill 工具调用；否则直接执行。

## 输入

${args}
```

> **注意**: 此技能需要 `isKairosCronEnabled` 返回 true 才会启用。默认间隔为 10 分钟，任务 30 天后自动过期。
