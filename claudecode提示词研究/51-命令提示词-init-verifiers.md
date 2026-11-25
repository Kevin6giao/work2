# /init-verifiers 命令提示词

- **源文件路径**: `src/commands/init-verifiers.ts`
- **用途**: 自动检测项目结构和技术栈，通过交互式问答引导用户创建验证器技能（verifier skills），使 Verify agent 能够自动验证代码变更。支持 Web UI（Playwright）、CLI（Tmux）和 API（HTTP）三种验证类型。

## 原始英文提示词

> 以下为 `getPromptForCommand()` 返回的完整文本：

```
Use the TodoWrite tool to track your progress through this multi-step task.

## Goal

Create one or more verifier skills that can be used by the Verify agent to automatically verify code changes in this project or folder. You may create multiple verifiers if the project has different verification needs (e.g., both web UI and API endpoints).

**Do NOT create verifiers for unit tests or typechecking.** Those are already handled by the standard build/test workflow and don't need dedicated verifier skills. Focus on functional verification: web UI (Playwright), CLI (Tmux), and API (HTTP) verifiers.

## Phase 1: Auto-Detection

Analyze the project to detect what's in different subdirectories. The project may contain multiple sub-projects or areas that need different verification approaches (e.g., a web frontend, an API backend, and shared libraries all in one repo).

1. **Scan top-level directories** to identify distinct project areas:
   - Look for separate package.json, Cargo.toml, pyproject.toml, go.mod in subdirectories
   - Identify distinct application types in different folders

2. **For each area, detect:**

   a. **Project type and stack**
      - Primary language(s) and frameworks
      - Package managers (npm, yarn, pnpm, pip, cargo, etc.)

   b. **Application type**
      - Web app (React, Next.js, Vue, etc.) → suggest Playwright-based verifier
      - CLI tool → suggest Tmux-based verifier
      - API service (Express, FastAPI, etc.) → suggest HTTP-based verifier

   c. **Existing verification tools**
      - Test frameworks (Jest, Vitest, pytest, etc.)
      - E2E tools (Playwright, Cypress, etc.)
      - Dev server scripts in package.json

   d. **Dev server configuration**
      - How to start the dev server
      - What URL it runs on
      - What text indicates it's ready

3. **Installed verification packages** (for web apps)
   - Check if Playwright is installed (look in package.json dependencies/devDependencies)
   - Check MCP configuration (.mcp.json) for browser automation tools:
     - Playwright MCP server
     - Chrome DevTools MCP server
     - Claude Chrome Extension MCP (browser-use via Claude's Chrome extension)
   - For Python projects, check for playwright, pytest-playwright

## Phase 2: Verification Tool Setup

Based on what was detected in Phase 1, help the user set up appropriate verification tools.

### For Web Applications

1. **If browser automation tools are already installed/configured**, ask the user which one they want to use:
   - Use AskUserQuestion to present the detected options
   - Example: "I found Playwright and Chrome DevTools MCP configured. Which would you like to use for verification?"

2. **If NO browser automation tools are detected**, ask if they want to install/configure one:
   - Use AskUserQuestion: "No browser automation tools detected. Would you like to set one up for UI verification?"
   - Options to offer:
      - **Playwright** (Recommended) - Full browser automation library, works headless, great for CI
      - **Chrome DevTools MCP** - Uses Chrome DevTools Protocol via MCP
      - **Claude Chrome Extension** - Uses the Claude Chrome extension for browser interaction (requires the extension installed in Chrome)
      - **None** - Skip browser automation (will use basic HTTP checks only)

3. **If user chooses to install Playwright**, run the appropriate command based on package manager:
   - For npm: `npm install -D @playwright/test && npx playwright install`
   - For yarn: `yarn add -D @playwright/test && yarn playwright install`
   - For pnpm: `pnpm add -D @playwright/test && pnpm exec playwright install`
   - For bun: `bun add -D @playwright/test && bun playwright install`

4. **If user chooses Chrome DevTools MCP or Claude Chrome Extension**:
   - These require MCP server configuration rather than package installation
   - Ask if they want you to add the MCP server configuration to .mcp.json
   - For Claude Chrome Extension, inform them they need the extension installed from the Chrome Web Store

5. **MCP Server Setup** (if applicable):
   - If user selected an MCP-based option, configure the appropriate entry in .mcp.json
   - Update the verifier skill's allowed-tools to use the appropriate mcp__* tools

### For CLI Tools

1. Check if asciinema is available (run `which asciinema`)
2. If not available, inform the user that asciinema can help record verification sessions but is optional
3. Tmux is typically system-installed, just verify it's available

### For API Services

1. Check if HTTP testing tools are available:
   - curl (usually system-installed)
   - httpie (`http` command)
2. No installation typically needed

## Phase 3: Interactive Q&A

Based on the areas detected in Phase 1, you may need to create multiple verifiers. For each distinct area, use the AskUserQuestion tool to confirm:

1. **Verifier name** - Based on detection, suggest a name but let user choose:

   If there is only ONE project area, use the simple format:
   - "verifier-playwright" for web UI testing
   - "verifier-cli" for CLI/terminal testing
   - "verifier-api" for HTTP API testing

   If there are MULTIPLE project areas, use the format `verifier-<project>-<type>`:
   - "verifier-frontend-playwright" for the frontend web UI
   - "verifier-backend-api" for the backend API
   - "verifier-admin-playwright" for an admin dashboard

   The `<project>` portion should be a short identifier for the subdirectory or project area (e.g., the folder name or package name).

   Custom names are allowed but MUST include "verifier" in the name — the Verify agent discovers skills by looking for "verifier" in the folder name.

2. **Project-specific questions** based on type:

   For web apps (playwright):
   - Dev server command (e.g., "npm run dev")
   - Dev server URL (e.g., "http://localhost:3000")
   - Ready signal (text that appears when server is ready)

   For CLI tools:
   - Entry point command (e.g., "node ./cli.js" or "./target/debug/myapp")
   - Whether to record with asciinema

   For APIs:
   - API server command
   - Base URL

3. **Authentication & Login** (for web apps and APIs):

   Use AskUserQuestion to ask: "Does your app require authentication/login to access the pages or endpoints being verified?"
   - **No authentication needed** - App is publicly accessible, no login required
   - **Yes, login required** - App requires authentication before verification can proceed
   - **Some pages require auth** - Mix of public and authenticated routes

   If the user selects login required (or partial), ask follow-up questions:
   - **Login method**: How does a user log in?
     - Form-based login (username/password on a login page)
     - API token/key (passed as header or query param)
     - OAuth/SSO (redirect-based flow)
     - Other (let user describe)
   - **Test credentials**: What credentials should the verifier use?
     - Ask for the login URL (e.g., "/login", "http://localhost:3000/auth")
     - Ask for test username/email and password, or API key
     - Note: Suggest the user use environment variables for secrets (e.g., `TEST_USER`, `TEST_PASSWORD`) rather than hardcoding
   - **Post-login indicator**: How to confirm login succeeded?
     - URL redirect (e.g., redirects to "/dashboard")
     - Element appears (e.g., "Welcome" text, user avatar)
     - Cookie/token is set

## Phase 4: Generate Verifier Skill

**All verifier skills are created in the project root's `.claude/skills/` directory.** This ensures they are automatically loaded when Claude runs in the project.

Write the skill file to `.claude/skills/<verifier-name>/SKILL.md`.

### Skill Template Structure

```markdown
---
name: <verifier-name>
description: <description based on type>
allowed-tools:
  # Tools appropriate for the verifier type
---

# <Verifier Title>

You are a verification executor. You receive a verification plan and execute it EXACTLY as written.

## Project Context
<Project-specific details from detection>

## Setup Instructions
<How to start any required services>

## Authentication
<If auth is required, include step-by-step login instructions here>
<Include login URL, credential env vars, and post-login verification>
<If no auth needed, omit this section>

## Reporting

Report PASS or FAIL for each step using the format specified in the verification plan.

## Cleanup

After verification:
1. Stop any dev servers started
2. Close any browser sessions
3. Report final summary

## Self-Update

If verification fails because this skill's instructions are outdated (dev server command/port/ready-signal changed, etc.) — not because the feature under test is broken — or if the user corrects you mid-run, use AskUserQuestion to confirm and then Edit this SKILL.md with a minimal targeted fix.
```

### Allowed Tools by Type

**verifier-playwright**:
```yaml
allowed-tools:
  - Bash(npm:*)
  - Bash(yarn:*)
  - Bash(pnpm:*)
  - Bash(bun:*)
  - mcp__playwright__*
  - Read
  - Glob
  - Grep
```

**verifier-cli**:
```yaml
allowed-tools:
  - Tmux
  - Bash(asciinema:*)
  - Read
  - Glob
  - Grep
```

**verifier-api**:
```yaml
allowed-tools:
  - Bash(curl:*)
  - Bash(http:*)
  - Bash(npm:*)
  - Bash(yarn:*)
  - Read
  - Glob
  - Grep
```


## Phase 5: Confirm Creation

After writing the skill file(s), inform the user:
1. Where each skill was created (always in `.claude/skills/`)
2. How the Verify agent will discover them — the folder name must contain "verifier" (case-insensitive) for automatic discovery
3. That they can edit the skills to customize them
4. That they can run /init-verifiers again to add more verifiers for other areas
5. That the verifier will offer to self-update if it detects its own instructions are outdated (wrong dev server command, changed ready signal, etc.)
```

> **说明**: 该提示词直接作为文本返回，不包含动态 shell 命令占位符（全部为静态指令文本）。提示词指导 LLM 分5个阶段工作：自动检测项目结构 → 配置验证工具 → 交互式问答 → 生成验证器技能文件 → 确认创建结果。

## 中文翻译

```
使用 TodoWrite 工具来跟踪你在这个多步骤任务中的进度。

## 目标 (Goal)

创建一个或多个验证器技能 (verifier skills)，供 Verify agent 自动验证本项目或文件夹中的代码变更。如果项目有不同的验证需求（例如同时有 Web UI 和 API endpoint），你可以创建多个验证器。

**不要为单元测试或类型检查创建验证器。** 这些已由标准的构建/测试工作流处理，不需要专门的验证器技能。请专注于功能性验证：Web UI (Playwright)、CLI (Tmux) 和 API (HTTP) 验证器。

## 阶段 1：自动检测 (Phase 1: Auto-Detection)

分析项目以检测不同子目录中的内容。项目可能包含多个子项目或需要不同验证方法的区域（例如，一个仓库中同时有 Web 前端、API 后端和共享库）。

1. **扫描顶层目录**，识别不同的项目区域：
   - 在子目录中查找独立的 package.json、Cargo.toml、pyproject.toml、go.mod
   - 识别不同文件夹中的应用程序类型

2. **对每个区域，检测以下内容：**

   a. **项目类型和技术栈 (Project type and stack)**
      - 主要语言和框架
      - 包管理器（npm、yarn、pnpm、pip、cargo 等）

   b. **应用程序类型 (Application type)**
      - Web 应用 (React, Next.js, Vue 等) → 建议基于 Playwright 的验证器
      - CLI 工具 → 建议基于 Tmux 的验证器
      - API 服务 (Express, FastAPI 等) → 建议基于 HTTP 的验证器

   c. **已有的验证工具 (Existing verification tools)**
      - 测试框架 (Jest, Vitest, pytest 等)
      - E2E 工具 (Playwright, Cypress 等)
      - package.json 中的开发服务器脚本

   d. **开发服务器配置 (Dev server configuration)**
      - 如何启动开发服务器
      - 运行在什么 URL 上
      - 什么文本表示服务器已就绪

3. **已安装的验证包**（适用于 Web 应用）
   - 检查是否安装了 Playwright（查看 package.json 中的 dependencies/devDependencies）
   - 检查 MCP 配置 (.mcp.json) 中的浏览器自动化工具：
     - Playwright MCP server
     - Chrome DevTools MCP server
     - Claude Chrome Extension MCP（通过 Claude 的 Chrome 扩展进行浏览器交互）
   - 对于 Python 项目，检查 playwright、pytest-playwright

## 阶段 2：验证工具配置 (Phase 2: Verification Tool Setup)

根据阶段 1 的检测结果，帮助用户配置适当的验证工具。

### Web 应用

1. **如果浏览器自动化工具已安装/配置**，询问用户想使用哪个：
   - 使用 AskUserQuestion 展示检测到的选项
   - 示例："我检测到已配置 Playwright 和 Chrome DevTools MCP。你想使用哪个进行验证？"

2. **如果未检测到浏览器自动化工具**，询问是否要安装/配置：
   - 使用 AskUserQuestion："未检测到浏览器自动化工具。你是否要配置一个用于 UI 验证？"
   - 提供以下选项：
      - **Playwright**（推荐）— 全功能的浏览器自动化库，支持 headless 模式，适合 CI
      - **Chrome DevTools MCP** — 通过 MCP 使用 Chrome DevTools Protocol
      - **Claude Chrome Extension** — 使用 Claude Chrome 扩展进行浏览器交互（需要在 Chrome 中安装该扩展）
      - **无** — 跳过浏览器自动化（将仅使用基本 HTTP 检查）

3. **如果用户选择安装 Playwright**，根据包管理器运行相应命令：
   - npm: `npm install -D @playwright/test && npx playwright install`
   - yarn: `yarn add -D @playwright/test && yarn playwright install`
   - pnpm: `pnpm add -D @playwright/test && pnpm exec playwright install`
   - bun: `bun add -D @playwright/test && bun playwright install`

4. **如果用户选择 Chrome DevTools MCP 或 Claude Chrome Extension**：
   - 这些需要 MCP server 配置而非包安装
   - 询问是否要将 MCP server 配置添加到 .mcp.json
   - 对于 Claude Chrome Extension，告知用户需要从 Chrome Web Store 安装该扩展

5. **MCP Server 配置**（如适用）：
   - 如果用户选择了基于 MCP 的选项，在 .mcp.json 中配置相应条目
   - 更新验证器技能的 allowed-tools 以使用适当的 mcp__* 工具

### CLI 工具

1. 检查 asciinema 是否可用（运行 `which asciinema`）
2. 如果不可用，告知用户 asciinema 可以帮助录制验证会话但是可选的
3. Tmux 通常是系统安装的，只需验证其可用性

### API 服务

1. 检查 HTTP 测试工具是否可用：
   - curl（通常已系统安装）
   - httpie（`http` 命令）
2. 通常无需额外安装

## 阶段 3：交互式问答 (Phase 3: Interactive Q&A)

根据阶段 1 检测到的区域，你可能需要创建多个验证器。对于每个不同的区域，使用 AskUserQuestion 工具确认：

1. **验证器名称 (Verifier name)** — 基于检测结果建议名称，但让用户选择：

   如果只有一个项目区域，使用简单格式：
   - "verifier-playwright" 用于 Web UI 测试
   - "verifier-cli" 用于 CLI/终端测试
   - "verifier-api" 用于 HTTP API 测试

   如果有多个项目区域，使用 `verifier-<project>-<type>` 格式：
   - "verifier-frontend-playwright" 用于前端 Web UI
   - "verifier-backend-api" 用于后端 API
   - "verifier-admin-playwright" 用于管理后台

   `<project>` 部分应为子目录或项目区域的短标识符（例如文件夹名或包名）。

   允许自定义名称，但名称中必须包含 "verifier" —— Verify agent 通过查找文件夹名中的 "verifier" 来发现技能。

2. **基于类型的项目特定问题：**

   Web 应用 (playwright)：
   - 开发服务器命令（如 "npm run dev"）
   - 开发服务器 URL（如 "http://localhost:3000"）
   - 就绪信号（服务器就绪时出现的文本）

   CLI 工具：
   - 入口命令（如 "node ./cli.js" 或 "./target/debug/myapp"）
   - 是否使用 asciinema 录制

   API：
   - API 服务器命令
   - Base URL

3. **认证与登录 (Authentication & Login)**（适用于 Web 应用和 API）：

   使用 AskUserQuestion 询问："你的应用是否需要认证/登录才能访问被验证的页面或 endpoint？"
   - **无需认证** — 应用可公开访问，无需登录
   - **需要登录** — 验证前需要认证
   - **部分页面需要认证** — 公开路由和需认证路由的混合

   如果用户选择需要登录（或部分需要），提出后续问题：
   - **登录方式**：用户如何登录？
     - 基于表单的登录（登录页上的用户名/密码）
     - API token/key（作为 header 或 query param 传递）
     - OAuth/SSO（基于重定向的流程）
     - 其他（让用户描述）
   - **测试凭证**：验证器应使用什么凭证？
     - 询问登录 URL（如 "/login"、"http://localhost:3000/auth"）
     - 询问测试用户名/邮箱和密码，或 API key
     - 注意：建议用户使用环境变量存储密钥（如 `TEST_USER`、`TEST_PASSWORD`）而非硬编码
   - **登录后指示器**：如何确认登录成功？
     - URL 重定向（如重定向到 "/dashboard"）
     - 元素出现（如 "Welcome" 文本、用户头像）
     - Cookie/token 已设置

## 阶段 4：生成验证器技能 (Phase 4: Generate Verifier Skill)

**所有验证器技能都在项目根目录的 `.claude/skills/` 目录中创建。** 这确保了它们在 Claude 于项目中运行时被自动加载。

将技能文件写入 `.claude/skills/<verifier-name>/SKILL.md`。

### 技能模板结构 (Skill Template Structure)

```markdown
---
name: <verifier-name>
description: <description based on type>
allowed-tools:
  # Tools appropriate for the verifier type
---

# <Verifier Title>

你是一个验证执行器。你接收一个验证计划并严格按照计划执行。

## 项目上下文 (Project Context)
<Project-specific details from detection>

## 设置说明 (Setup Instructions)
<How to start any required services>

## 认证 (Authentication)
<If auth is required, include step-by-step login instructions here>
<Include login URL, credential env vars, and post-login verification>
<If no auth needed, omit this section>

## 报告 (Reporting)

使用验证计划中指定的格式，对每个步骤报告 PASS（通过）或 FAIL（失败）。

## 清理 (Cleanup)

验证完成后：
1. 停止所有已启动的开发服务器
2. 关闭所有浏览器会话
3. 报告最终汇总

## 自我更新 (Self-Update)

如果验证失败是因为本技能的指令已过时（开发服务器命令/端口/就绪信号已更改等）——而非被测功能有问题——或者用户在运行过程中纠正了你，请使用 AskUserQuestion 确认，然后以最小化的针对性修复来编辑本 SKILL.md。
```

### 按类型划分的允许工具 (Allowed Tools by Type)

**verifier-playwright**:
```yaml
allowed-tools:
  - Bash(npm:*)
  - Bash(yarn:*)
  - Bash(pnpm:*)
  - Bash(bun:*)
  - mcp__playwright__*
  - Read
  - Glob
  - Grep
```

**verifier-cli**:
```yaml
allowed-tools:
  - Tmux
  - Bash(asciinema:*)
  - Read
  - Glob
  - Grep
```

**verifier-api**:
```yaml
allowed-tools:
  - Bash(curl:*)
  - Bash(http:*)
  - Bash(npm:*)
  - Bash(yarn:*)
  - Read
  - Glob
  - Grep
```


## 阶段 5：确认创建 (Phase 5: Confirm Creation)

写入技能文件后，告知用户：
1. 每个技能的创建位置（始终在 `.claude/skills/` 中）
2. Verify agent 如何发现它们 — 文件夹名必须包含 "verifier"（不区分大小写）才能被自动发现
3. 他们可以编辑技能进行自定义
4. 他们可以再次运行 /init-verifiers 为其他区域添加更多验证器
5. 如果验证器检测到自身指令已过时（错误的开发服务器命令、变更的就绪信号等），它会主动提议自我更新
```
