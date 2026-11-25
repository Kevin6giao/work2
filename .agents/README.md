# 项目内不再挂载 skill

`web-pentest` 与 `hack` 已统一挂到用户级 skill 根 `C:\Users\lwk\.agents\skills`（rank 500），本目录的 `skills/` 为空。

- 完整说明：[`C:\Users\lwk\.agents\README-hackskills.md`](../../README-hackskills.md)
- 专题库源目录：`D:\hermes\work2\skills\<topic>\`（101 个，不注册为 skill，走 `read` 绝对路径）
- 注册为 skill 的只有两个入口：`hack`（路由）、`web-pentest`（流程）

要退回项目级（只在 `D:\hermes\work2` 会话生效）：

```powershell
# 删全局链接
Get-ChildItem "$env:USERPROFILE\.agents\skills" -Directory |
  Where-Object { $_.LinkType -and $_.Target -like 'D:\hermes\work2\*' } |
  ForEach-Object { [System.IO.Directory]::Delete($_.FullName) }

# 重挂到项目级
New-Item -ItemType Junction -Path 'D:\hermes\work2\.agents\skills\hack' -Target 'D:\hermes\work2\skills\hack'
New-Item -ItemType Junction -Path 'D:\hermes\work2\.agents\skills\web-pentest' -Target 'D:\hermes\work2\web-pentest'
```
