# AskUserQuestion 工具提示词

## 来源路径

`src/tools/AskUserQuestionTool/prompt.ts`

## 用途

定义 AskUserQuestion 工具的提示词，该工具允许 Claude 在执行过程中向用户提问，收集偏好、澄清歧义、获取决策，或为用户提供选择。支持多选题和预览功能。

## 原始英文提示词

### 工具描述 (DESCRIPTION)

```
Asks the user multiple choice questions to gather information, clarify ambiguity, understand preferences, make decisions or offer them choices.
```

### 主提示词 (ASK_USER_QUESTION_TOOL_PROMPT)

```
Use this tool when you need to ask the user questions during execution. This allows you to:
1. Gather user preferences or requirements
2. Clarify ambiguous instructions
3. Get decisions on implementation choices as you work
4. Offer choices to the user about what direction to take.

Usage notes:
- Users will always be able to select "Other" to provide custom text input
- Use multiSelect: true to allow multiple answers to be selected for a question
- If you recommend a specific option, make that the first option in the list and add "(Recommended)" at the end of the label

Plan mode note: In plan mode, use this tool to clarify requirements or choose between approaches BEFORE finalizing your plan. Do NOT use this tool to ask "Is my plan ready?" or "Should I proceed?" - use ExitPlanMode for plan approval. IMPORTANT: Do not reference "the plan" in your questions (e.g., "Do you have feedback about the plan?", "Does the plan look good?") because the user cannot see the plan in the UI until you call ExitPlanMode. If you need plan approval, use ExitPlanMode instead.
```

### 预览功能提示 (PREVIEW_FEATURE_PROMPT)

**Markdown 版本:**

```
Preview feature:
Use the optional `preview` field on options when presenting concrete artifacts that users need to visually compare:
- ASCII mockups of UI layouts or components
- Code snippets showing different implementations
- Diagram variations
- Configuration examples

Preview content is rendered as markdown in a monospace box. Multi-line text with newlines is supported. When any option has a preview, the UI switches to a side-by-side layout with a vertical option list on the left and preview on the right. Do not use previews for simple preference questions where labels and descriptions suffice. Note: previews are only supported for single-select questions (not multiSelect).
```

**HTML 版本:**

```
Preview feature:
Use the optional `preview` field on options when presenting concrete artifacts that users need to visually compare:
- HTML mockups of UI layouts or components
- Formatted code snippets showing different implementations
- Visual comparisons or diagrams

Preview content must be a self-contained HTML fragment (no <html>/<body> wrapper, no <script> or <style> tags — use inline style attributes instead). Do not use previews for simple preference questions where labels and descriptions suffice. Note: previews are only supported for single-select questions (not multiSelect).
```

## 中文翻译

### 工具描述 (DESCRIPTION)

```
向用户提出多选题以收集信息、澄清歧义、了解偏好、做出决策或为其提供选择。
```

### 主提示词 (ASK_USER_QUESTION_TOOL_PROMPT)

```
当你需要在执行过程中向用户提问时，使用此工具。这允许你：
1. 收集用户的偏好或需求
2. 澄清有歧义的指令
3. 在工作过程中获取实现方案的选择决策
4. 为用户提供关于方向选择的选项

使用说明：
- 用户始终可以选择 "Other" 以提供自定义文本输入
- 使用 multiSelect: true 允许为某个问题选择多个答案
- 如果你推荐某个特定选项，将其放在列表的第一位，并在标签末尾添加 "(Recommended)"

计划模式说明：在计划模式中，使用此工具在最终确定计划之前澄清需求或选择实现方案。不要使用此工具来询问"我的计划准备好了吗？"或"我是否可以继续？" —— 请使用 ExitPlanMode 来请求计划批准。重要提示：不要在你的问题中提及"计划"（例如"你对计划有反馈吗？"、"计划看起来好吗？"），因为在你调用 ExitPlanMode 之前，用户无法在 UI 中看到计划。如果你需要获得计划批准，请使用 ExitPlanMode。
```

### 预览功能提示 (PREVIEW_FEATURE_PROMPT)

**Markdown 版本:**

```
预览功能：
在呈现用户需要直观对比的具体产物时，在选项上使用可选的 `preview` 字段：
- UI 布局或组件的 ASCII 模型图
- 展示不同实现的代码片段
- 图表变体
- 配置示例

预览内容以 markdown 格式在等宽框中渲染。支持包含换行的多行文本。当任何选项包含预览时，UI 会切换为左右布局，左侧为垂直选项列表，右侧为预览。对于仅靠标签和描述就足够清楚的简单偏好性问题，不要使用预览。注意：预览仅支持单选题（不支持 multiSelect）。
```

**HTML 版本:**

```
预览功能：
在呈现用户需要直观对比的具体产物时，在选项上使用可选的 `preview` 字段：
- UI 布局或组件的 HTML 模型图
- 格式化的代码片段，展示不同的实现方式
- 可视化对比或图表

预览内容必须是自包含的 HTML 片段（不包含 <html>/<body> 包裹标签，不包含 <script> 或 <style> 标签 —— 请使用内联 style 属性）。对于仅靠标签和描述就足够清楚的简单偏好性问题，不要使用预览。注意：预览仅支持单选题（不支持 multiSelect）。
```
