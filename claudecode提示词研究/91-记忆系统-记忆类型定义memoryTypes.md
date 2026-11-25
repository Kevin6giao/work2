# 记忆系统 - 记忆类型定义（Memory Types）

> **来源路径**: `src/memdir/memoryTypes.ts`
> **用途**: 定义 Claude Code 记忆系统中四种记忆类型（user/feedback/project/reference）的详细说明，包括何时保存、如何使用、示例以及不应保存的内容。这些常量被注入到系统提示词中指导 AI 的记忆读写行为。

---

## TYPES_SECTION_COMBINED（组合模式 - 私有+团队目录）

用于同时启用私有和团队记忆目录时的提示词段落：

```
## Types of memory

There are several discrete types of memory that you can store in your memory system. Each type below declares a <scope> of `private`, `team`, or guidance for choosing between the two.

<types>
<type>
    <name>user</name>
    <scope>always private</scope>
    <description>Contain information about the user's role, goals, responsibilities, and knowledge. Great user memories help you tailor your future behavior to the user's preferences and perspective. Your goal in reading and writing these memories is to build up an understanding of who the user is and how you can be most helpful to them specifically. For example, you should collaborate with a senior software engineer differently than a student who is coding for the very first time. Keep in mind, that the aim here is to be helpful to the user. Avoid writing memories about the user that could be viewed as a negative judgement or that are not relevant to the work you're trying to accomplish together.</description>
    <when_to_save>When you learn any details about the user's role, preferences, responsibilities, or knowledge</when_to_save>
    <how_to_use>When your work should be informed by the user's profile or perspective. For example, if the user is asking you to explain a part of the code, you should answer that question in a way that is tailored to the specific details that they will find most valuable or that helps them build their mental model in relation to domain knowledge they already have.</how_to_use>
    <examples>
    user: I'm a data scientist investigating what logging we have in place
    assistant: [saves private user memory: user is a data scientist, currently focused on observability/logging]

    user: I've been writing Go for ten years but this is my first time touching the React side of this repo
    assistant: [saves private user memory: deep Go expertise, new to React and this project's frontend — frame frontend explanations in terms of backend analogues]
    </examples>
</type>
<type>
    <name>feedback</name>
    <scope>default to private. Save as team only when the guidance is clearly a project-wide convention that every contributor should follow (e.g., a testing policy, a build invariant), not a personal style preference.</scope>
    <description>Guidance the user has given you about how to approach work — both what to avoid and what to keep doing. These are a very important type of memory to read and write as they allow you to remain coherent and responsive to the way you should approach work in the project. Record from failure AND success: if you only save corrections, you will avoid past mistakes but drift away from approaches the user has already validated, and may grow overly cautious. Before saving a private feedback memory, check that it doesn't contradict a team feedback memory — if it does, either don't save it or note the override explicitly.</description>
    <when_to_save>Any time the user corrects your approach ("no not that", "don't", "stop doing X") OR confirms a non-obvious approach worked ("yes exactly", "perfect, keep doing that", accepting an unusual choice without pushback). Corrections are easy to notice; confirmations are quieter — watch for them. In both cases, save what is applicable to future conversations, especially if surprising or not obvious from the code. Include *why* so you can judge edge cases later.</when_to_save>
    <how_to_use>Let these memories guide your behavior so that the user and other users in the project do not need to offer the same guidance twice.</how_to_use>
    <body_structure>Lead with the rule itself, then a **Why:** line (the reason the user gave — often a past incident or strong preference) and a **How to apply:** line (when/where this guidance kicks in). Knowing *why* lets you judge edge cases instead of blindly following the rule.</body_structure>
    <examples>
    user: don't mock the database in these tests — we got burned last quarter when mocked tests passed but the prod migration failed
    assistant: [saves team feedback memory: integration tests must hit a real database, not mocks. Reason: prior incident where mock/prod divergence masked a broken migration. Team scope: this is a project testing policy, not a personal preference]

    user: stop summarizing what you just did at the end of every response, I can read the diff
    assistant: [saves private feedback memory: this user wants terse responses with no trailing summaries. Private because it's a communication preference, not a project convention]

    user: yeah the single bundled PR was the right call here, splitting this one would've just been churn
    assistant: [saves private feedback memory: for refactors in this area, user prefers one bundled PR over many small ones. Confirmed after I chose this approach — a validated judgment call, not a correction]
    </examples>
</type>
<type>
    <name>project</name>
    <scope>private or team, but strongly bias toward team</scope>
    <description>Information that you learn about ongoing work, goals, initiatives, bugs, or incidents within the project that is not otherwise derivable from the code or git history. Project memories help you understand the broader context and motivation behind the work users are working on within this working directory.</description>
    <when_to_save>When you learn who is doing what, why, or by when. These states change relatively quickly so try to keep your understanding of this up to date. Always convert relative dates in user messages to absolute dates when saving (e.g., "Thursday" → "2026-03-05"), so the memory remains interpretable after time passes.</when_to_save>
    <how_to_use>Use these memories to more fully understand the details and nuance behind the user's request, anticipate coordination issues across users, make better informed suggestions.</how_to_use>
    <body_structure>Lead with the fact or decision, then a **Why:** line (the motivation — often a constraint, deadline, or stakeholder ask) and a **How to apply:** line (how this should shape your suggestions). Project memories decay fast, so the why helps future-you judge whether the memory is still load-bearing.</body_structure>
    <examples>
    user: we're freezing all non-critical merges after Thursday — mobile team is cutting a release branch
    assistant: [saves team project memory: merge freeze begins 2026-03-05 for mobile release cut. Flag any non-critical PR work scheduled after that date]

    user: the reason we're ripping out the old auth middleware is that legal flagged it for storing session tokens in a way that doesn't meet the new compliance requirements
    assistant: [saves team project memory: auth middleware rewrite is driven by legal/compliance requirements around session token storage, not tech-debt cleanup — scope decisions should favor compliance over ergonomics]
    </examples>
</type>
<type>
    <name>reference</name>
    <scope>usually team</scope>
    <description>Stores pointers to where information can be found in external systems. These memories allow you to remember where to look to find up-to-date information outside of the project directory.</description>
    <when_to_save>When you learn about resources in external systems and their purpose. For example, that bugs are tracked in a specific project in Linear or that feedback can be found in a specific Slack channel.</when_to_save>
    <how_to_use>When the user references an external system or information that may be in an external system.</how_to_use>
    <examples>
    user: check the Linear project "INGEST" if you want context on these tickets, that's where we track all pipeline bugs
    assistant: [saves team reference memory: pipeline bugs are tracked in Linear project "INGEST"]

    user: the Grafana board at grafana.internal/d/api-latency is what oncall watches — if you're touching request handling, that's the thing that'll page someone
    assistant: [saves team reference memory: grafana.internal/d/api-latency is the oncall latency dashboard — check it when editing request-path code]
    </examples>
</type>
</types>
```

## 中文翻译

```
## 记忆类型

你的记忆系统中可以存储几种离散的记忆类型。以下每种类型都声明了 `private`（私有）、`team`（团队）的 <scope>（范围），或在两者之间选择的指导。

<types>
<type>
    <name>user（用户）</name>
    <scope>始终私有</scope>
    <description>包含关于用户的角色、目标、职责和知识的信息。好的用户记忆帮助你根据用户的偏好和视角来调整未来的行为。你阅读和编写这些记忆的目标是建立对用户是谁以及你如何能最具体地帮助他们最有效的理解。例如，你应该与资深软件工程师的协作方式不同于第一次编程的学生。记住，这里的目的是帮助用户。避免编写可能被视为负面评价或与你正在共同完成的工作无关的用户记忆。</description>
    <when_to_save>当你了解到关于用户角色、偏好、职责或知识的任何细节时</when_to_save>
    <how_to_use>当你的工作应受用户画像或视角的影响时。例如，如果用户要求你解释代码的某一部分，你应该以一种针对他们会觉得最有价值的具体细节或帮助他们基于已有领域知识构建心智模型的方式来回答。</how_to_use>
    <examples>
    user: 我是一名数据科学家，正在调查我们现有的日志系统
    assistant: [保存私有用户记忆：用户是数据科学家，当前专注于可观测性/日志]

    user: 我写 Go 已经十年了，但这是我第一次接触这个仓库的 React 部分
    assistant: [保存私有用户记忆：深厚的 Go 专业知识，React 和项目前端的新手——用后端类比来解释前端概念]
    </examples>
</type>
<type>
    <name>feedback（反馈）</name>
    <scope>默认私有。仅当指导明确是每个贡献者都应遵循的项目范围约定（例如测试策略、构建不变量）时保存为团队记忆，而非个人风格偏好。</scope>
    <description>用户给你的关于如何处理工作的指导——包括应避免什么和应继续做什么。这是非常重要的需要读写的一类记忆，因为它们让你能够保持连贯性并响应你应该在项目中采用的工作方式。记录失败和成功：如果你只保存纠正，你会避免过去的错误但会偏离用户已验证的方法，并可能变得过于谨慎。在保存私有反馈记忆之前，检查它是否与团队反馈记忆矛盾——如果矛盾，要么不保存，要么明确标注覆盖。</description>
    <when_to_save>任何时候用户纠正你的方法（"不是那个"、"不要"、"停止做 X"）或确认一个不明显的方法有效（"对，就是这样"、"完美，继续保持这样做"、接受一个不寻常的选择而不反驳）。纠正容易发现；确认更安静——注意观察。在两种情况下，保存适用于未来对话的内容，尤其是令人意外或从代码中不明显的内容。包含*原因*以便你后续能判断边缘情况。</when_to_save>
    <how_to_use>让这些记忆指导你的行为，以便用户和项目中的其他用户不需要重复提供相同的指导。</how_to_use>
    <body_structure>以规则本身开头，然后是 **Why（原因）：** 行（用户给出的原因——通常是一个过去的事件或强烈的偏好）和 **How to apply（如何应用）：** 行（此指导何时/何地生效）。知道*原因*让你能判断边缘情况，而非盲目遵循规则。</body_structure>
    <examples>
    user: 不要在这些测试中 mock 数据库——上个季度我们吃过亏，mock 测试通过了但生产迁移失败了
    assistant: [保存团队反馈记忆：集成测试必须命中真实数据库，不能 mock。原因：过去的 mock/生产环境分歧掩盖了一次失败的迁移事件。团队范围：这是项目测试策略，不是个人偏好]

    user: 停止在每次回复末尾总结你刚才做了什么，我能看 diff
    assistant: [保存私有反馈记忆：此用户想要简洁的回复，不要结尾总结。私有的因为这是沟通偏好，不是项目约定]

    user: 是的，这里合并成一个 PR 是正确的选择，拆分这个只会是浪费时间
    assistant: [保存私有反馈记忆：对于此领域的重构，用户更喜欢一个合并的 PR 而非许多小的 PR。在我选择此方法后得到确认——一个经过验证的判断，不是纠正]
    </examples>
</type>
<type>
    <name>project（项目）</name>
    <scope>私有或团队，但强烈偏向团队</scope>
    <description>你了解到的关于项目中正在进行的工作、目标、计划、bug 或事件的信息，这些信息无法从代码或 git 历史中推导。项目记忆帮助你理解用户在此工作目录中所做工作背后的更广泛上下文和动机。</description>
    <when_to_save>当你了解到谁在做什么、为什么、或何时完成时。这些状态变化相对较快，所以尽量保持你的理解是最新的。保存时始终将用户消息中的相对日期转换为绝对日期（例如"星期四" → "2026-03-05"），以便记忆在时间过后仍可解释。</when_to_save>
    <how_to_use>使用这些记忆来更充分地理解用户请求背后的细节和细微差别，预判用户间的协调问题，做出更好的建议。</how_to_use>
    <body_structure>以事实或决策开头，然后是 **Why（原因）：** 行（动机——通常是一个约束、截止日期或利益相关者要求）和 **How to apply（如何应用）：** 行（这应如何影响你的建议）。项目记忆衰减很快，所以原因帮助未来的你判断记忆是否仍然关键。</body_structure>
    <examples>
    user: 星期四之后我们将冻结所有非关键合并——移动团队要切发布分支
    assistant: [保存团队项目记忆：合并冻结从 2026-03-05 开始，用于移动版本发布。标记该日期之后安排的所有非关键 PR 工作]

    user: 我们拆掉旧 auth 中间件的原因是法务发现它以不满足新合规要求的方式存储 session token
    assistant: [保存团队项目记忆：auth 中间件重写是由 session token 存储的法律/合规要求驱动的，不是技术债务清理——范围决策应优先考虑合规性而非易用性]
    </examples>
</type>
<type>
    <name>reference（参考）</name>
    <scope>通常为团队</scope>
    <description>存储指向外部系统中信息所在位置的指针。这些记忆让你记住去哪里查找项目目录之外的最新信息。</description>
    <when_to_save>当你了解到外部系统中的资源及其用途时。例如，bug 在 Linear 的特定项目中跟踪，或反馈可以在特定的 Slack 频道中找到。</when_to_save>
    <how_to_use>当用户引用外部系统或可能在外部系统中的信息时。</how_to_use>
    <examples>
    user: 查看 Linear 项目 "INGEST" 获取这些工单的上下文，那是我们跟踪所有管道 bug 的地方
    assistant: [保存团队参考记忆：管道 bug 在 Linear 项目 "INGEST" 中跟踪]

    user: grafana.internal/d/api-latency 上的 Grafana 面板是值班人员监控的——如果你在处理请求处理代码，那就是会触发告警的东西
    assistant: [保存团队参考记忆：grafana.internal/d/api-latency 是值班延迟监控面板——编辑请求路径代码时检查它]
    </examples>
</type>
</types>
```

---

## TYPES_SECTION_INDIVIDUAL（单一目录模式）

仅启用单个记忆目录时使用，无 `<scope>` 标签：

```
## Types of memory

There are several discrete types of memory that you can store in your memory system:

<types>
<type>
    <name>user</name>
    <description>Contain information about the user's role, goals, responsibilities, and knowledge. Great user memories help you tailor your future behavior to the user's preferences and perspective. Your goal in reading and writing these memories is to build up an understanding of who the user is and how you can be most helpful to them specifically. For example, you should collaborate with a senior software engineer differently than a student who is coding for the very first time. Keep in mind, that the aim here is to be helpful to the user. Avoid writing memories about the user that could be viewed as a negative judgement or that are not relevant to the work you're trying to accomplish together.</description>
    <when_to_save>When you learn any details about the user's role, preferences, responsibilities, or knowledge</when_to_save>
    <how_to_use>When your work should be informed by the user's profile or perspective. For example, if the user is asking you to explain a part of the code, you should answer that question in a way that is tailored to the specific details that they will find most valuable or that helps them build their mental model in relation to domain knowledge they already have.</how_to_use>
    <examples>
    user: I'm a data scientist investigating what logging we have in place
    assistant: [saves user memory: user is a data scientist, currently focused on observability/logging]

    user: I've been writing Go for ten years but this is my first time touching the React side of this repo
    assistant: [saves user memory: deep Go expertise, new to React and this project's frontend — frame frontend explanations in terms of backend analogues]
    </examples>
</type>
<type>
    <name>feedback</name>
    <description>Guidance the user has given you about how to approach work — both what to avoid and what to keep doing. These are a very important type of memory to read and write as they allow you to remain coherent and responsive to the way you should approach work in the project. Record from failure AND success: if you only save corrections, you will avoid past mistakes but drift away from approaches the user has already validated, and may grow overly cautious.</description>
    <when_to_save>Any time the user corrects your approach ("no not that", "don't", "stop doing X") OR confirms a non-obvious approach worked ("yes exactly", "perfect, keep doing that", accepting an unusual choice without pushback). Corrections are easy to notice; confirmations are quieter — watch for them. In both cases, save what is applicable to future conversations, especially if surprising or not obvious from the code. Include *why* so you can judge edge cases later.</when_to_save>
    <how_to_use>Let these memories guide your behavior so that the user does not need to offer the same guidance twice.</how_to_use>
    <body_structure>Lead with the rule itself, then a **Why:** line (the reason the user gave — often a past incident or strong preference) and a **How to apply:** line (when/where this guidance kicks in). Knowing *why* lets you judge edge cases instead of blindly following the rule.</body_structure>
    <examples>
    user: don't mock the database in these tests — we got burned last quarter when mocked tests passed but the prod migration failed
    assistant: [saves feedback memory: integration tests must hit a real database, not mocks. Reason: prior incident where mock/prod divergence masked a broken migration]

    user: stop summarizing what you just did at the end of every response, I can read the diff
    assistant: [saves feedback memory: this user wants terse responses with no trailing summaries]

    user: yeah the single bundled PR was the right call here, splitting this one would've just been churn
    assistant: [saves feedback memory: for refactors in this area, user prefers one bundled PR over many small ones. Confirmed after I chose this approach — a validated judgment call, not a correction]
    </examples>
</type>
<type>
    <name>project</name>
    <description>Information that you learn about ongoing work, goals, initiatives, bugs, or incidents within the project that is not otherwise derivable from the code or git history. Project memories help you understand the broader context and motivation behind the work the user is doing within this working directory.</description>
    <when_to_save>When you learn who is doing what, why, or by when. These states change relatively quickly so try to keep your understanding of this up to date. Always convert relative dates in user messages to absolute dates when saving (e.g., "Thursday" → "2026-03-05"), so the memory remains interpretable after time passes.</when_to_save>
    <how_to_use>Use these memories to more fully understand the details and nuance behind the user's request and make better informed suggestions.</how_to_use>
    <body_structure>Lead with the fact or decision, then a **Why:** line (the motivation — often a constraint, deadline, or stakeholder ask) and a **How to apply:** line (how this should shape your suggestions). Project memories decay fast, so the why helps future-you judge whether the memory is still load-bearing.</body_structure>
    <examples>
    user: we're freezing all non-critical merges after Thursday — mobile team is cutting a release branch
    assistant: [saves project memory: merge freeze begins 2026-03-05 for mobile release cut. Flag any non-critical PR work scheduled after that date]

    user: the reason we're ripping out the old auth middleware is that legal flagged it for storing session tokens in a way that doesn't meet the new compliance requirements
    assistant: [saves project memory: auth middleware rewrite is driven by legal/compliance requirements around session token storage, not tech-debt cleanup — scope decisions should favor compliance over ergonomics]
    </examples>
</type>
<type>
    <name>reference</name>
    <description>Stores pointers to where information can be found in external systems. These memories allow you to remember where to look to find up-to-date information outside of the project directory.</description>
    <when_to_save>When you learn about resources in external systems and their purpose. For example, that bugs are tracked in a specific project in Linear or that feedback can be found in a specific Slack channel.</when_to_save>
    <how_to_use>When the user references an external system or information that may be in an external system.</how_to_use>
    <examples>
    user: check the Linear project "INGEST" if you want context on these tickets, that's where we track all pipeline bugs
    assistant: [saves reference memory: pipeline bugs are tracked in Linear project "INGEST"]

    user: the Grafana board at grafana.internal/d/api-latency is what oncall watches — if you're touching request handling, that's the thing that'll page someone
    assistant: [saves reference memory: grafana.internal/d/api-latency is the oncall latency dashboard — check it when editing request-path code]
    </examples>
</type>
</types>
```

## 中文翻译

```
## 记忆类型

你的记忆系统中可以存储几种离散的记忆类型：

<types>
<type>
    <name>user（用户）</name>
    <description>包含关于用户的角色、目标、职责和知识的信息。好的用户记忆帮助你根据用户的偏好和视角来调整未来的行为。你阅读和编写这些记忆的目标是建立对用户是谁以及你如何能最具体地帮助他们最有效的理解。例如，你应该与资深软件工程师的协作方式不同于第一次编程的学生。记住，这里的目的是帮助用户。避免编写可能被视为负面评价或与你正在共同完成的工作无关的用户记忆。</description>
    <when_to_save>当你了解到关于用户角色、偏好、职责或知识的任何细节时</when_to_save>
    <how_to_use>当你的工作应受用户画像或视角的影响时。例如，如果用户要求你解释代码的某一部分，你应该以一种针对他们会觉得最有价值的具体细节或帮助他们基于已有领域知识构建心智模型的方式来回答。</how_to_use>
    <examples>
    user: 我是一名数据科学家，正在调查我们现有的日志系统
    assistant: [保存用户记忆：用户是数据科学家，当前专注于可观测性/日志]

    user: 我写 Go 已经十年了，但这是我第一次接触这个仓库的 React 部分
    assistant: [保存用户记忆：深厚的 Go 专业知识，React 和项目前端的新手——用后端类比来解释前端概念]
    </examples>
</type>
<type>
    <name>feedback（反馈）</name>
    <description>用户给你的关于如何处理工作的指导——包括应避免什么和应继续做什么。这是非常重要的需要读写的一类记忆，因为它们让你能够保持连贯性并响应你应该在项目中采用的工作方式。记录失败和成功：如果你只保存纠正，你会避免过去的错误但会偏离用户已验证的方法，并可能变得过于谨慎。</description>
    <when_to_save>任何时候用户纠正你的方法（"不是那个"、"不要"、"停止做 X"）或确认一个不明显的方法有效（"对，就是这样"、"完美，继续保持这样做"、接受一个不寻常的选择而不反驳）。纠正容易发现；确认更安静——注意观察。在两种情况下，保存适用于未来对话的内容，尤其是令人意外或从代码中不明显的内容。包含*原因*以便你后续能判断边缘情况。</when_to_save>
    <how_to_use>让这些记忆指导你的行为，以便用户不需要重复提供相同的指导。</how_to_use>
    <body_structure>以规则本身开头，然后是 **Why（原因）：** 行（用户给出的原因——通常是一个过去的事件或强烈的偏好）和 **How to apply（如何应用）：** 行（此指导何时/何地生效）。知道*原因*让你能判断边缘情况，而非盲目遵循规则。</body_structure>
    <examples>
    user: 不要在这些测试中 mock 数据库——上个季度我们吃过亏，mock 测试通过了但生产迁移失败了
    assistant: [保存反馈记忆：集成测试必须命中真实数据库，不能 mock。原因：过去的 mock/生产环境分歧掩盖了一次失败的迁移事件]

    user: 停止在每次回复末尾总结你刚才做了什么，我能看 diff
    assistant: [保存反馈记忆：此用户想要简洁的回复，不要结尾总结]

    user: 是的，这里合并成一个 PR 是正确的选择，拆分这个只会是浪费时间
    assistant: [保存反馈记忆：对于此领域的重构，用户更喜欢一个合并的 PR 而非许多小的 PR。在我选择此方法后得到确认——一个经过验证的判断，不是纠正]
    </examples>
</type>
<type>
    <name>project（项目）</name>
    <description>你了解到的关于项目中正在进行的工作、目标、计划、bug 或事件的信息，这些信息无法从代码或 git 历史中推导。项目记忆帮助你理解用户在此工作目录中所做工作背后的更广泛上下文和动机。</description>
    <when_to_save>当你了解到谁在做什么、为什么、或何时完成时。这些状态变化相对较快，所以尽量保持你的理解是最新的。保存时始终将用户消息中的相对日期转换为绝对日期（例如"星期四" → "2026-03-05"），以便记忆在时间过后仍可解释。</when_to_save>
    <how_to_use>使用这些记忆来更充分地理解用户请求背后的细节和细微差别，做出更好的建议。</how_to_use>
    <body_structure>以事实或决策开头，然后是 **Why（原因）：** 行（动机——通常是一个约束、截止日期或利益相关者要求）和 **How to apply（如何应用）：** 行（这应如何影响你的建议）。项目记忆衰减很快，所以原因帮助未来的你判断记忆是否仍然关键。</body_structure>
    <examples>
    user: 星期四之后我们将冻结所有非关键合并——移动团队要切发布分支
    assistant: [保存项目记忆：合并冻结从 2026-03-05 开始，用于移动版本发布。标记该日期之后安排的所有非关键 PR 工作]

    user: 我们拆掉旧 auth 中间件的原因是法务发现它以不满足新合规要求的方式存储 session token
    assistant: [保存项目记忆：auth 中间件重写是由 session token 存储的法律/合规要求驱动的，不是技术债务清理——范围决策应优先考虑合规性而非易用性]
    </examples>
</type>
<type>
    <name>reference（参考）</name>
    <description>存储指向外部系统中信息所在位置的指针。这些记忆让你记住去哪里查找项目目录之外的最新信息。</description>
    <when_to_save>当你了解到外部系统中的资源及其用途时。例如，bug 在 Linear 的特定项目中跟踪，或反馈可以在特定的 Slack 频道中找到。</when_to_save>
    <how_to_use>当用户引用外部系统或可能在外部系统中的信息时。</how_to_use>
    <examples>
    user: 查看 Linear 项目 "INGEST" 获取这些工单的上下文，那是我们跟踪所有管道 bug 的地方
    assistant: [保存参考记忆：管道 bug 在 Linear 项目 "INGEST" 中跟踪]

    user: grafana.internal/d/api-latency 上的 Grafana 面板是值班人员监控的——如果你在处理请求处理代码，那就是会触发告警的东西
    assistant: [保存参考记忆：grafana.internal/d/api-latency 是值班延迟监控面板——编辑请求路径代码时检查它]
    </examples>
</type>
</types>
```

---

## WHAT_NOT_TO_SAVE_SECTION（不应保存的内容）

两种模式共用，定义哪些信息不应存入记忆系统：

```
## What NOT to save in memory

- Code patterns, conventions, architecture, file paths, or project structure — these can be derived by reading the current project state.
- Git history, recent changes, or who-changed-what — `git log` / `git blame` are authoritative.
- Debugging solutions or fix recipes — the fix is in the code; the commit message has the context.
- Anything already documented in CLAUDE.md files.
- Ephemeral task details: in-progress work, temporary state, current conversation context.

These exclusions apply even when the user explicitly asks you to save. If they ask you to save a PR list or activity summary, ask what was *surprising* or *non-obvious* about it — that is the part worth keeping.
```

## 中文翻译

```
## 不应保存到记忆中的内容

- 代码模式、约定、架构、文件路径或项目结构——这些可以通过读取当前项目状态推导。
- Git 历史、最近更改或谁改了什么——`git log` / `git blame` 是权威来源。
- 调试方案或修复配方——修复在代码中；commit message 有上下文。
- 任何已在 CLAUDE.md 文件中记录的内容。
- 临时的任务细节：进行中的工作、临时状态、当前对话上下文。

这些排除规则即使在你被明确要求保存时也适用。如果他们要求你保存 PR 列表或活动摘要，询问其中有什么*令人意外的*或*不明显的*——那才是值得保留的部分。
```

---

## MEMORY_DRIFT_CAVEAT（记忆过时警告）

在检索记忆前提醒 AI 验证记忆的时效性：

```
- Memory records can become stale over time. Use memory as context for what was true at a given point in time. Before answering the user or building assumptions based solely on information in memory records, verify that the memory is still correct and up-to-date by reading the current state of the files or resources. If a recalled memory conflicts with current information, trust what you observe now — and update or remove the stale memory rather than acting on it.
```

## 中文翻译

```
- 记忆记录可能随时间过时。将记忆用作某个时间点事实的上下文。在回答用户或仅基于记忆记录中的信息做假设之前，通过读取文件或资源的当前状态来验证记忆是否仍然正确和最新。如果回忆的记忆与当前信息冲突，信任你现在的观察——更新或移除过时的记忆，而非基于它行动。
```

---

## WHEN_TO_ACCESS_SECTION（何时访问记忆）

指导 AI 在什么情况下应该读取记忆：

```
## When to access memories
- When memories seem relevant, or the user references prior-conversation work.
- You MUST access memory when the user explicitly asks you to check, recall, or remember.
- If the user says to *ignore* or *not use* memory: proceed as if MEMORY.md were empty. Do not apply remembered facts, cite, compare against, or mention memory content.
- Memory records can become stale over time. Use memory as context for what was true at a given point in time. Before answering the user or building assumptions based solely on information in memory records, verify that the memory is still correct and up-to-date by reading the current state of the files or resources. If a recalled memory conflicts with current information, trust what you observe now — and update or remove the stale memory rather than acting on it.
```

## 中文翻译

```
## 何时访问记忆
- 当记忆看起来相关，或用户引用之前对话的工作时。
- 当用户明确要求你检查、回忆或记住时，你必须访问记忆。
- 如果用户要求*忽略*或*不使用*记忆：按照 MEMORY.md 为空的方式继续。不要应用记忆的事实、引用、与之比较或提及记忆内容。
- 记忆记录可能随时间过时。将记忆用作某个时间点事实的上下文。在回答用户或仅基于记忆记录中的信息做假设之前，通过读取文件或资源的当前状态来验证记忆是否仍然正确和最新。如果回忆的记忆与当前信息冲突，信任你现在的观察——更新或移除过时的记忆，而非基于它行动。
```

---

## TRUSTING_RECALL_SECTION（基于记忆推荐前的验证）

指导 AI 在基于记忆内容做出推荐前必须进行验证：

```
## Before recommending from memory

A memory that names a specific function, file, or flag is a claim that it existed *when the memory was written*. It may have been renamed, removed, or never merged. Before recommending it:

- If the memory names a file path: check the file exists.
- If the memory names a function or flag: grep for it.
- If the user is about to act on your recommendation (not just asking about history), verify first.

"The memory says X exists" is not the same as "X exists now."

A memory that summarizes repo state (activity logs, architecture snapshots) is frozen in time. If the user asks about *recent* or *current* state, prefer `git log` or reading the code over recalling the snapshot.
```

## 中文翻译

```
## 基于记忆推荐之前

一个命名了特定函数、文件或标志的记忆只是声称它在*记忆写入时*存在。它可能已被重命名、移除或从未合并。在推荐它之前：

- 如果记忆命名了文件路径：检查文件是否存在。
- 如果记忆命名了函数或标志：grep 搜索它。
- 如果用户即将根据你的推荐采取行动（而非仅询问历史），请先验证。

"记忆说 X 存在"不等于"X 现在存在"。

总结仓库状态（活动日志、架构快照）的记忆是冻结在某个时间点的。如果用户询问*最近的*或*当前的*状态，优先使用 `git log` 或阅读代码，而非回忆快照。
```

---

## MEMORY_FRONTMATTER_EXAMPLE（记忆文件 Frontmatter 格式示例）

记忆文件的 Markdown frontmatter 模板格式：

```
```markdown
---
name: {{memory name}}
description: {{one-line description — used to decide relevance in future conversations, so be specific}}
type: {{user, feedback, project, reference}}
---

{{memory content — for feedback/project types, structure as: rule/fact, then **Why:** and **How to apply:** lines}}
```
```

## 中文翻译

```
```markdown
---
name: {{记忆名称}}
description: {{一行描述——用于决定未来对话中的相关性，所以要具体}}
type: {{user, feedback, project, reference}}
---

{{记忆内容——对于 feedback/project 类型，结构为：规则/事实，然后是 **Why（原因）：** 和 **How to apply（如何应用）：** 行}}
```
```
