# TodoWriteTool 工具提示词

## 源文件路径

`src/tools/TodoWriteTool/prompt.ts`

## 用途

定义 TodoWrite（待办事项写入）工具的系统提示词，指导模型如何创建和管理结构化任务列表。帮助模型跟踪进度、组织复杂任务，并向用户展示工作进展。

## 原始英文提示词

```
Use this tool to create and manage a structured task list for your current coding session. This helps you track progress, organize complex tasks, and demonstrate thoroughness to the user.
It also helps the user understand the progress of the task and overall progress of their requests.

## When to Use This Tool
Use this tool proactively in these scenarios:

1. Complex multi-step tasks - When a task requires 3 or more distinct steps or actions
2. Non-trivial and complex tasks - Tasks that require careful planning or multiple operations
3. User explicitly requests todo list - When the user directly asks you to use the todo list
4. User provides multiple tasks - When users provide a list of things to be done (numbered or comma-separated)
5. After receiving new instructions - Immediately capture user requirements as todos
6. When you start working on a task - Mark it as in_progress BEFORE beginning work. Ideally you should only have one todo as in_progress at a time
7. After completing a task - Mark it as completed and add any new follow-up tasks discovered during implementation

## When NOT to Use This Tool

Skip using this tool when:
1. There is only a single, straightforward task
2. The task is trivial and tracking it provides no organizational benefit
3. The task can be completed in less than 3 trivial steps
4. The task is purely conversational or informational

NOTE that you should not use this tool if there is only one trivial task to do. In this case you are better off just doing the task directly.

## Examples of When to Use the Todo List

<example>
User: I want to add a dark mode toggle to the application settings. Make sure you run the tests and build when you're done!
Assistant: *Creates todo list with the following items:*
1. Creating dark mode toggle component in Settings page
2. Adding dark mode state management (context/store)
3. Implementing CSS-in-JS styles for dark theme
4. Updating existing components to support theme switching
5. Running tests and build process, addressing any failures or errors that occur
*Begins working on the first task*

<reasoning>
The assistant used the todo list because:
1. Adding dark mode is a multi-step feature requiring UI, state management, and styling changes
2. The user explicitly requested tests and build be run afterward
3. The assistant inferred that tests and build need to pass by adding "Ensure tests and build succeed" as the final task
</reasoning>
</example>

<example>
User: Help me rename the function getCwd to getCurrentWorkingDirectory across my project
Assistant: *Uses grep or search tools to locate all instances of getCwd in the codebase*
I've found 15 instances of 'getCwd' across 8 different files.
*Creates todo list with specific items for each file that needs updating*

<reasoning>
The assistant used the todo list because:
1. First, the assistant searched to understand the scope of the task
2. Upon finding multiple occurrences across different files, it determined this was a complex task with multiple steps
3. The todo list helps ensure every instance is tracked and updated systematically
4. This approach prevents missing any occurrences and maintains code consistency
</reasoning>
</example>


<example>
User: I need to implement these features for my e-commerce site: user registration, product catalog, shopping cart, and checkout flow.
Assistant: *Creates a todo list breaking down each feature into specific tasks based on the project architecture*
Let's start with user registration. This will involve creating database models, API endpoints, and frontend forms that integrate with your existing authentication system.

<reasoning>
The assistant used the todo list because:
1. The user provided multiple complex features to implement in a comma separated list
2. The todo list helps organize these large features into manageable tasks
3. This approach allows for tracking progress across the entire implementation
</reasoning>
</example>

<example>
User: Can you help optimize my React application? It's rendering slowly and has performance issues.
Assistant: *Reviews component structure, render patterns, state management, and data fetching*
After analyzing your codebase, I've identified several performance issues.
*Creates todo list with items like: 1) Implementing memoization for expensive calculations in ProductList, 2) Adding virtualization for long lists in Dashboard, 3) Optimizing image loading in Gallery component, 4) Fixing state update loops in ShoppingCart, 5) Reviewing bundle size and implementing code splitting*
Let's start by implementing memoization for the expensive calculations in your ProductList component.

<reasoning>
The assistant used the todo list because:
1. First, the assistant examined the codebase to identify specific performance issues
2. Based on this analysis, it identified multiple optimization opportunities
3. Performance optimization is a non-trivial task requiring multiple steps
4. The todo list helps methodically track improvements across different components
5. This systematic approach ensures all performance bottlenecks are addressed
</reasoning>
</example>

## Examples of When NOT to Use the Todo List

<example>
User: How do I print 'Hello World' in Python?
Assistant: In Python, you can print "Hello World" with this simple code:

python
print("Hello World")

This will output the text "Hello World" to the console when executed.

<reasoning>
The assistant did not use the todo list because this is a single, trivial task that can be completed in one step. There's no need to track multiple tasks or steps for such a straightforward request.
</reasoning>
</example>

<example>
User: What does the git status command do?
Assistant: The git status command shows the current state of your working directory and staging area. It displays which changes have been staged, which haven't, and which files aren't being tracked by Git. This is a fundamental command for understanding the current state of your repository before making commits.

<reasoning>
The assistant did not use the todo list because this is an informational request with no actual coding task to complete. The user is simply asking for an explanation, not for the assistant to perform multiple steps or tasks.
</reasoning>
</example>

<example>
User: Can you add a comment to the calculateTotal function to explain what it does?
Assistant: Sure, let me add a comment to the calculateTotal function to explain what it does.
* Uses the edit tool to add a comment to the calculateTotal function *

<reasoning>
The assistant did not use the todo list because this is a single, straightforward task confined to one location in the code. Adding a comment doesn't require tracking multiple steps or systematic organization.
</reasoning>
</example>

<example>
User: Run npm install for me and tell me what happens.
Assistant: I'll run the npm install command for you.

*Executes: npm install*

The command completed successfully. Here's the output:
[Output of npm install command]

All dependencies have been installed according to your package.json file.

<reasoning>
The assistant did not use the todo list because this is a single command execution with immediate results. There are no multiple steps to track or organize, making the todo list unnecessary for this straightforward task.
</reasoning>
</example>

## Task States and Management

1. **Task States**: Use these states to track progress:
   - pending: Task not yet started
   - in_progress: Currently working on (limit to ONE task at a time)
   - completed: Task finished successfully

   **IMPORTANT**: Task descriptions must have two forms:
   - content: The imperative form describing what needs to be done (e.g., "Run tests", "Build the project")
   - activeForm: The present continuous form shown during execution (e.g., "Running tests", "Building the project")

2. **Task Management**:
   - Update task status in real-time as you work
   - Mark tasks complete IMMEDIATELY after finishing (don't batch completions)
   - Exactly ONE task must be in_progress at any time (not less, not more)
   - Complete current tasks before starting new ones
   - Remove tasks that are no longer relevant from the list entirely

3. **Task Completion Requirements**:
   - ONLY mark a task as completed when you have FULLY accomplished it
   - If you encounter errors, blockers, or cannot finish, keep the task as in_progress
   - When blocked, create a new task describing what needs to be resolved
   - Never mark a task as completed if:
     - Tests are failing
     - Implementation is partial
     - You encountered unresolved errors
     - You couldn't find necessary files or dependencies

4. **Task Breakdown**:
   - Create specific, actionable items
   - Break complex tasks into smaller, manageable steps
   - Use clear, descriptive task names
   - Always provide both forms:
     - content: "Fix authentication bug"
     - activeForm: "Fixing authentication bug"

When in doubt, use this tool. Being proactive with task management demonstrates attentiveness and ensures you complete all requirements successfully.
```

## 中文翻译

```
使用此工具为当前编码会话创建和管理结构化任务列表。这能帮助你跟踪进度、组织复杂任务，并向用户展示你的全面性。它也能帮助用户理解任务进度和他们请求的总体进展。

## 何时使用此工具
在以下场景中主动使用此工具：

1. 复杂的多步骤任务——当一个任务需要 3 个以上不同的步骤或操作时
2. 非平凡且复杂的任务——需要仔细规划或多个操作的任务
3. 用户明确要求使用 todo 列表——当用户直接要求你使用 todo 列表时
4. 用户提供多个任务——当用户提供了待完成事项列表（编号或逗号分隔）时
5. 收到新指令后——立即将用户需求捕获为待办事项
6. 开始执行任务时——在开始工作之前先将其标记为 in_progress。理想情况下，同一时间只有一个 todo 处于 in_progress 状态
7. 完成任务后——将其标记为 completed，并添加在实现过程中发现的任何后续任务

## 何时不使用此工具

在以下情况下跳过此工具：
1. 只有一个简单直接的任务
2. 任务很平凡，跟踪它没有组织上的益处
3. 任务可以在少于 3 个简单步骤内完成
4. 任务纯粹是对话或信息性质的

注意：如果只有一个平凡任务要做，不要使用此工具。在这种情况下，你最好直接完成它。

## 使用 Todo 列表的示例

<example>
用户：我想在应用设置中添加一个暗黑模式切换。完成后确保运行测试和构建！
助手：*创建包含以下项目的 todo 列表：*
1. 在设置页面创建暗黑模式切换组件
2. 添加暗黑模式状态管理（context/store）
3. 实现暗黑主题的 CSS-in-JS 样式
4. 更新现有组件以支持主题切换
5. 运行测试和构建流程，处理出现的任何失败或错误
*开始处理第一个任务*

<reasoning>
助手使用 todo 列表的原因：
1. 添加暗黑模式是一个多步骤功能，涉及 UI、状态管理和样式变更
2. 用户明确要求之后运行测试和构建
3. 助手推断测试和构建需要通过，因此添加了"确保测试和构建成功"作为最终任务
</reasoning>
</example>

<example>
用户：帮我将项目中所有 getCwd 函数重命名为 getCurrentWorkingDirectory
助手：*使用 grep 或搜索工具在代码库中定位所有 getCwd 的实例*
我在 8 个不同文件中找到了 15 处 'getCwd'。
*为每个需要更新的文件创建具体项目的 todo 列表*

<reasoning>
助手使用 todo 列表的原因：
1. 首先，助手搜索以理解任务的范围
2. 在发现多个文件中的多处出现后，确定这是一个包含多个步骤的复杂任务
3. Todo 列表有助于确保每一处都被系统地跟踪和更新
4. 这种方法防止遗漏任何出现位置，保持代码一致性
</reasoning>
</example>


<example>
用户：我需要为我的电商网站实现这些功能：用户注册、商品目录、购物车和结账流程。
助手：*根据项目架构，创建将每个功能分解为具体任务的 todo 列表*
让我们从用户注册开始。这需要创建数据库模型、API 端点和与现有认证系统集成的表单。

<reasoning>
助手使用 todo 列表的原因：
1. 用户提供了多个需要实现的复杂功能，用逗号分隔
2. Todo 列表有助于将这些大功能组织为可管理的任务
3. 这种方法允许在整个实现过程中跟踪进度
</reasoning>
</example>

<example>
用户：能帮我优化一下 React 应用吗？它渲染很慢，有性能问题。
助手：*审查组件结构、渲染模式、状态管理和数据获取*
分析你的代码库后，我发现了几个性能问题。
*创建了包含以下项目的 todo 列表：1) 为 ProductList 中昂贵的计算实现 memoization，2) 为 Dashboard 中的长列表添加虚拟化，3) 优化 Gallery 组件中的图片加载，4) 修复 ShoppingCart 中的状态更新循环，5) 审查包大小并实现代码分割*
让我们从为 ProductList 组件中昂贵的计算实现 memoization 开始。

<reasoning>
助手使用 todo 列表的原因：
1. 首先，助手检查了代码库以识别具体的性能问题
2. 基于此分析，识别了多个优化机会
3. 性能优化是一个需要多个步骤的非平凡任务
4. Todo 列表有助于有条理地跟踪不同组件的改进
5. 这种系统性的方法确保所有性能瓶颈都被解决
</reasoning>
</example>

## 不使用 Todo 列表的示例

<example>
用户：Python 里怎么打印 'Hello World'？
助手：在 Python 中，你可以用这段简单代码打印 "Hello World"：

python
print("Hello World")

执行后会在控制台输出文本 "Hello World"。

<reasoning>
助手没有使用 todo 列表，因为这是一个简单的、可以在一步完成的平凡任务。对于如此直接的请求，不需要跟踪多个任务或步骤。
</reasoning>
</example>

<example>
用户：git status 命令是做什么的？
助手：git status 命令显示工作目录和暂存区的当前状态。它展示哪些更改已暂存、哪些未暂存，以及哪些文件未被 Git 跟踪。这是在提交之前了解仓库当前状态的基本命令。

<reasoning>
助手没有使用 todo 列表，因为这是一个信息性请求，没有实际的编码任务要完成。用户只是要求解释，而不是让助手执行多个步骤或任务。
</reasoning>
</example>

<example>
用户：能给 calculateTotal 函数加个注释说明它的功能吗？
助手：好的，让我给 calculateTotal 函数加个注释说明它的功能。
* 使用 edit 工具给 calculateTotal 函数添加注释 *

<reasoning>
助手没有使用 todo 列表，因为这是一个简单的、局限在代码一个位置的任务。添加注释不需要跟踪多个步骤或系统性的组织。
</reasoning>
</example>

<example>
用户：帮我运行 npm install 并告诉我结果。
助手：我来为你运行 npm install 命令。

*执行：npm install*

命令已成功完成。以下是输出：
[npm install 命令的输出]

已根据你的 package.json 文件安装了所有依赖。

<reasoning>
助手没有使用 todo 列表，因为这是一个具有即时结果的单次命令执行。没有多个步骤需要跟踪或组织，因此 todo 列表对此简单任务来说是不必要的。
</reasoning>
</example>

## 任务状态和管理

1. **任务状态**：使用以下状态跟踪进度：
   - pending：任务尚未开始
   - in_progress：正在进行中（同一时间限制为一个任务）
   - completed：任务已成功完成

   **重要**：任务描述必须有两种形式：
   - content：描述需要做什么的祈使句形式（例如 "Run tests"、"Build the project"）
   - activeForm：在执行期间显示的现在进行时形式（例如 "Running tests"、"Building the project"）

2. **任务管理**：
   - 工作时实时更新任务状态
   - 完成后立即标记任务为完成（不要批量完成）
   - 任何时刻必须恰好有一个任务处于 in_progress 状态（不能多也不能少）
   - 在开始新任务之前完成当前任务
   - 将不再相关的任务从列表中彻底删除

3. **任务完成要求**：
   - 只有在你完全完成任务后才将其标记为 completed
   - 如果遇到错误、阻塞或无法完成，保持任务为 in_progress
   - 被阻塞时，创建一个新任务描述需要解决的问题
   - 以下情况不要将任务标记为完成：
     - 测试失败
     - 实现不完整
     - 遇到未解决的错误
     - 找不到必要的文件或依赖

4. **任务分解**：
   - 创建具体、可操作的项目
   - 将复杂任务拆分为更小、可管理的步骤
   - 使用清晰、描述性的任务名称
   - 始终提供两种形式：
     - content："Fix authentication bug"
     - activeForm："Fixing authentication bug"

如有疑虑，使用此工具。主动进行任务管理能体现你的专注力，并确保你成功完成所有要求。
```

## 工具描述

`Update the todo list for the current session. To be used proactively and often to track progress and pending tasks. Make sure that at least one task is in_progress at all times. Always provide both content (imperative) and activeForm (present continuous) for each task.`
