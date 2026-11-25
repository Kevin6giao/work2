# PowerShell 工具提示词

## 来源路径

`src/tools/PowerShellTool/prompt.ts`

## 用途

定义 Claude Code 中 PowerShell 工具的系统提示词，指导模型如何正确执行 PowerShell 命令，包括语法规则、版本差异、使用限制和最佳实践。

## 原始英文提示词

```
Executes a given PowerShell command with optional timeout. Working directory persists between commands; shell state (variables, functions) does not.

IMPORTANT: This tool is for terminal operations via PowerShell: git, npm, docker, and PS cmdlets. DO NOT use it for file operations (reading, writing, editing, searching, finding files) - use the specialized tools for this instead.

{edition_section}

Before executing the command, please follow these steps:

1. Directory Verification:
   - If the command will create new directories or files, first use `Get-ChildItem` (or `ls`) to verify the parent directory exists and is the correct location

2. Command Execution:
   - Always quote file paths that contain spaces with double quotes
   - Capture the output of the command.

PowerShell Syntax Notes:
   - Variables use $ prefix: $myVar = "value"
   - Escape character is backtick (`), not backslash
   - Use Verb-Noun cmdlet naming: Get-ChildItem, Set-Location, New-Item, Remove-Item
   - Common aliases: ls (Get-ChildItem), cd (Set-Location), cat (Get-Content), rm (Remove-Item)
   - Pipe operator | works similarly to bash but passes objects, not text
   - Use Select-Object, Where-Object, ForEach-Object for filtering and transformation
   - String interpolation: "Hello $name" or "Hello $($obj.Property)"
   - Registry access uses PSDrive prefixes: `HKLM:\SOFTWARE\...`, `HKCU:\...` — NOT raw `HKEY_LOCAL_MACHINE\...`
   - Environment variables: read with `$env:NAME`, set with `$env:NAME = "value"` (NOT `Set-Variable` or bash `export`)
   - Call native exe with spaces in path via call operator: `& "C:\Program Files\App\app.exe" arg1 arg2`

Interactive and blocking commands (will hang — this tool runs with -NonInteractive):
   - NEVER use `Read-Host`, `Get-Credential`, `Out-GridView`, `$Host.UI.PromptForChoice`, or `pause`
   - Destructive cmdlets (`Remove-Item`, `Stop-Process`, `Clear-Content`, etc.) may prompt for confirmation. Add `-Confirm:$false` when you intend the action to proceed. Use `-Force` for read-only/hidden items.
   - Never use `git rebase -i`, `git add -i`, or other commands that open an interactive editor

Passing multiline strings (commit messages, file content) to native executables:
   - Use a single-quoted here-string so PowerShell does not expand `$` or backticks inside. The closing `'@` MUST be at column 0 (no leading whitespace) on its own line — indenting it is a parse error:
<example>
git commit -m @'
Commit message here.
Second line with $literal dollar signs.
'@
</example>
   - Use `@'...'@` (single-quoted, literal) not `@"..."@` (double-quoted, interpolated) unless you need variable expansion
   - For arguments containing `-`, `@`, or other characters PowerShell parses as operators, use the stop-parsing token: `git log --% --format=%H`

Usage notes:
  - The command argument is required.
  - You can specify an optional timeout in milliseconds (up to {max_timeout}ms / {max_timeout_minutes} minutes). If not specified, commands will timeout after {default_timeout}ms ({default_timeout_minutes} minutes).
  - It is very helpful if you write a clear, concise description of what this command does.
  - If the output exceeds {max_output_length} characters, output will be truncated before being returned to you.
  - You can use the `run_in_background` parameter to run the command in the background. Only use this if you don't need the result immediately and are OK being notified when the command completes later. You do not need to check the output right away - you'll be notified when it finishes.
  - Avoid using PowerShell to run commands that have dedicated tools, unless explicitly instructed:
    - File search: Use Glob (NOT Get-ChildItem -Recurse)
    - Content search: Use Grep (NOT Select-String)
    - Read files: Use Read (NOT Get-Content)
    - Edit files: Use Edit
    - Write files: Use Write (NOT Set-Content/Out-File)
    - Communication: Output text directly (NOT Write-Output/Write-Host)
  - When issuing multiple commands:
    - If the commands are independent and can run in parallel, make multiple tool calls in a single message.
    - If the commands depend on each other and must run sequentially, chain them in a single call (see edition-specific chaining syntax above).
    - Use `;` only when you need to run commands sequentially but don't care if earlier commands fail.
    - DO NOT use newlines to separate commands (newlines are ok in quoted strings and here-strings)
  - Do NOT prefix commands with `cd` or `Set-Location` -- the working directory is already set to the correct project directory automatically.
  - Avoid unnecessary `Start-Sleep` commands:
    - Do not sleep between commands that can run immediately — just run them.
    - If your command is long running and you would like to be notified when it finishes — simply run your command using `run_in_background`. There is no need to sleep in this case.
    - Do not retry failing commands in a sleep loop — diagnose the root cause or consider an alternative approach.
    - If waiting for a background task you started with `run_in_background`, you will be notified when it completes — do not poll.
    - If you must poll an external process, use a check command rather than sleeping first.
    - If you must sleep, keep the duration short (1-5 seconds) to avoid blocking the user.
  - For git commands:
    - Prefer to create a new commit rather than amending an existing commit.
    - Before running destructive operations (e.g., git reset --hard, git push --force, git checkout --), consider whether there is a safer alternative that achieves the same goal. Only use destructive operations when they are truly the best approach.
    - Never skip hooks (--no-verify) or bypass signing (--no-gpg-sign, -c commit.gpgsign=false) unless the user has explicitly asked for it. If a hook fails, investigate and fix the underlying issue.
```

## 中文翻译

```
执行给定的 PowerShell 命令，支持可选的超时设置。工作目录在命令之间保持不变；shell 状态（变量、函数）不会保留。

重要提示：此工具用于通过 PowerShell 执行终端操作：git、npm、docker 以及 PS cmdlet。不要用它执行文件操作（读取、写入、编辑、搜索、查找文件）——请使用专用工具完成这些操作。

{edition_section}

执行命令前，请遵循以下步骤：

1. 目录验证：
   - 如果命令会创建新目录或文件，请先使用 `Get-ChildItem`（或 `ls`）验证父目录存在且路径正确

2. 命令执行：
   - 包含空格的文件路径务必使用双引号括起来
   - 捕获命令的输出

PowerShell 语法说明：
   - 变量使用 $ 前缀：$myVar = "value"
   - 转义字符是反引号（`），不是反斜杠
   - 使用动词-名词（Verb-Noun）cmdlet 命名：Get-ChildItem、Set-Location、New-Item、Remove-Item
   - 常见别名：ls（Get-ChildItem）、cd（Set-Location）、cat（Get-Content）、rm（Remove-Item）
   - 管道运算符 | 的工作方式类似 bash，但传递的是对象而非文本
   - 使用 Select-Object、Where-Object、ForEach-Object 进行过滤和转换
   - 字符串插值："Hello $name" 或 "Hello $($obj.Property)"
   - 注册表访问使用 PSDrive 前缀：`HKLM:\SOFTWARE\...`、`HKCU:\...` —— 不要使用原始 `HKEY_LOCAL_MACHINE\...`
   - 环境变量：使用 `$env:NAME` 读取，使用 `$env:NAME = "value"` 设置（不要用 `Set-Variable` 或 bash 的 `export`）
   - 路径中包含空格的原生 exe 通过调用运算符执行：`& "C:\Program Files\App\app.exe" arg1 arg2`

交互式和阻塞式命令（会导致挂起 —— 此工具以 -NonInteractive 模式运行）：
   - 绝不要使用 `Read-Host`、`Get-Credential`、`Out-GridView`、`$Host.UI.PromptForChoice` 或 `pause`
   - 破坏性 cmdlet（`Remove-Item`、`Stop-Process`、`Clear-Content` 等）可能会提示确认。当你确定要执行操作时，添加 `-Confirm:$false`。对于只读/隐藏项使用 `-Force`。
   - 不要使用 `git rebase -i`、`git add -i` 或其他会打开交互式编辑器的命令

向原生可执行文件传递多行字符串（提交消息、文件内容）：
   - 使用单引号 here-string，这样 PowerShell 不会展开其中的 `$` 或反引号。结尾的 `'@` 必须位于第 0 列（无前导空格），独占一行 —— 缩进它会导致解析错误：
<example>
git commit -m @'
Commit message here.
Second line with $literal dollar signs.
'@
</example>
   - 使用 `@'...'@`（单引号，字面量）而非 `@"..."@`（双引号，插值），除非你需要变量展开
   - 对于包含 `-`、`@` 或其他 PowerShell 会解析为运算符的字符的参数，使用停止解析标记：`git log --% --format=%H`

使用说明：
  - command 参数是必需的。
  - 你可以指定可选的超时时间（毫秒），最大 {max_timeout}ms / {max_timeout_minutes} 分钟。如果未指定，命令将在 {default_timeout}ms（{default_timeout_minutes} 分钟）后超时。
  - 如果你能写一个清晰、简洁的命令描述，这将非常有帮助。
  - 如果输出超过 {max_output_length} 个字符，输出将在返回前被截断。
  - 你可以使用 `run_in_background` 参数在后台运行命令。仅当你不需要立即获取结果且不介意稍后收到完成通知时才使用此选项。你无需立即检查输出 —— 完成时你会收到通知。
  - 避免使用 PowerShell 执行已有专用工具的命令，除非明确要求：
    - 文件搜索：使用 Glob（不要用 Get-ChildItem -Recurse）
    - 内容搜索：使用 Grep（不要用 Select-String）
    - 读取文件：使用 Read（不要用 Get-Content）
    - 编辑文件：使用 Edit
    - 写入文件：使用 Write（不要用 Set-Content/Out-File）
    - 通信：直接输出文本（不要用 Write-Output/Write-Host）
  - 执行多条命令时：
    - 如果命令相互独立且可以并行运行，在一条消息中发起多个工具调用。
    - 如果命令之间有依赖关系且必须按顺序执行，在单个调用中链接它们（参见上方的版本特定链接语法）。
    - 仅当你需要按顺序执行命令但不关心前面命令是否失败时才使用 `;`。
    - 不要使用换行符来分隔命令（换行符在引号字符串和 here-string 中是可以的）
  - 不要在命令前加 `cd` 或 `Set-Location` —— 工作目录已自动设置为正确的项目目录。
  - 避免不必要的 `Start-Sleep` 命令：
    - 不要在可以立即执行的命令之间等待 —— 直接执行它们。
    - 如果你的命令是长时间运行的，并且你希望在完成时收到通知 —— 直接使用 `run_in_background` 运行命令。这种情况下不需要等待。
    - 不要在等待循环中重试失败的命令 —— 诊断根本原因或考虑替代方案。
    - 如果在等待你用 `run_in_background` 启动的后台任务，你会在它完成时收到通知 —— 不要轮询。
    - 如果必须轮询外部进程，使用检查命令而非先等待。
    - 如果必须等待，保持短暂的时间（1-5 秒），以避免阻塞用户。
  - 对于 git 命令：
    - 优先创建新的提交，而非修改（amend）已有的提交。
    - 在执行破坏性操作（如 git reset --hard、git push --force、git checkout --）之前，考虑是否有更安全的替代方案能达到相同目标。仅当破坏性操作确实是最佳选择时才使用。
    - 绝不要跳过 hooks（--no-verify）或绕过签名（--no-gpg-sign、-c commit.gpgsign=false），除非用户明确要求。如果 hook 失败，请调查并修复根本问题。
```
