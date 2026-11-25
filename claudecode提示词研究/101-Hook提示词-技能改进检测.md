# Hook 提示词 - 技能改进检测（Skill Improvement Detection）

> **来源路径**: `src/utils/hooks/skillImprovement.ts`
> **用途**: 后采样 Hook，每隔5条用户消息检测是否有用户偏好或流程改进应永久添加到技能定义中。分两个阶段：检测阶段（识别改进项）和应用阶段（修改技能文件）。

---

## 检测阶段 - 用户消息（Detection User Message）

在 `buildMessages()` 中构建，作为用户消息发送给模型：

```
You are analyzing a conversation where a user is executing a skill (a repeatable process).
Your job: identify if the user's recent messages contain preferences, requests, or corrections that should be permanently added to the skill definition for future runs.

<skill_definition>
{projectSkill.content}
</skill_definition>

<recent_messages>
{formatRecentMessages(newMessages)}
</recent_messages>

Look for:
- Requests to add, change, or remove steps: "can you also ask me X", "please do Y too", "don't do Z"
- Preferences about how steps should work: "ask me about energy levels", "note the time", "use a casual tone"
- Corrections: "no, do X instead", "always use Y", "make sure to..."

Ignore:
- Routine conversation that doesn't generalize (one-time answers, chitchat)
- Things the skill already does

Output a JSON array inside <updates> tags. Each item: {"section": "which step/section to modify or 'new step'", "change": "what to add/modify", "reason": "which user message prompted this"}.
Output <updates>[]</updates> if no updates are needed.
```

## 中文翻译

```
你正在分析一段用户执行 skill（可重复流程）的对话。
你的任务：识别用户的最近消息中是否包含应永久添加到 skill 定义中以供未来运行使用的偏好、请求或纠正。

<skill_definition>
{projectSkill.content}
</skill_definition>

<recent_messages>
{formatRecentMessages(newMessages)}
</recent_messages>

寻找：
- 添加、更改或移除步骤的请求："can you also ask me X"、"please do Y too"、"don't do Z"
- 关于步骤如何工作的偏好："ask me about energy levels"、"note the time"、"use a casual tone"
- 纠正："no, do X instead"、"always use Y"、"make sure to..."

忽略：
- 无法泛化的常规对话（一次性回答、闲聊）
- skill 已经在做的事情

在 <updates> 标签内输出 JSON 数组。每个条目：{"section": "要修改的步骤/部分或 'new step'", "change": "要添加/修改的内容", "reason": "哪条用户消息触发了此改进"}。
如果不需要更新，输出 <updates>[]</updates>。
```

---

## 检测阶段 - 系统提示词（Detection System Prompt）

```
You detect user preferences and process improvements during skill execution. Flag anything the user asks for that should be remembered for next time.
```

## 中文翻译

```
你在 skill 执行期间检测用户偏好和流程改进。标记用户提出的任何应被记住以供下次使用的内容。
```

---

## 应用阶段 - 用户消息（Application User Message）

在 `applySkillImprovement()` 中构建，用于实际修改技能文件：

```
You are editing a skill definition file. Apply the following improvements to the skill.

<current_skill_file>
{currentContent}
</current_skill_file>

<improvements>
{updateList}
</improvements>

Rules:
- Integrate the improvements naturally into the existing structure
- Preserve frontmatter (--- block) exactly as-is
- Preserve the overall format and style
- Do not remove existing content unless an improvement explicitly replaces it
- Output the complete updated file inside <updated_file> tags
```

## 中文翻译

```
你正在编辑一个 skill 定义文件。将以下改进应用到 skill 中。

<current_skill_file>
{currentContent}
</current_skill_file>

<improvements>
{updateList}
</improvements>

规则：
- 将改进自然地整合到现有结构中
- 完全保持 frontmatter（--- 块）不变
- 保持整体格式和风格
- 不要删除现有内容，除非改进明确替换了它
- 在 <updated_file> 标签内输出完整的更新后文件
```

---

## 应用阶段 - 系统提示词（Application System Prompt）

```
You edit skill definition files to incorporate user preferences. Output only the updated file content.
```

## 中文翻译

```
你编辑 skill 定义文件以融入用户偏好。只输出更新后的文件内容。
```
