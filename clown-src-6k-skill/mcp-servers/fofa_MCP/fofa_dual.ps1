# FOFA 多账号 helper（主号 → backup → backup2，限流切下一个）
# 邮箱和 KEY 不再硬编码，跑之前设环境变量（按你有几个号填几个）：
#   FOFA_PRIMARY_EMAIL / FOFA_PRIMARY_KEY
#   FOFA_BACKUP_KEY
#   FOFA_BACKUP2_EMAIL / FOFA_BACKUP2_KEY
$script:FOFA_PRIMARY_EMAIL = $env:FOFA_PRIMARY_EMAIL
$script:FOFA_PRIMARY_KEY   = $env:FOFA_PRIMARY_KEY
$script:FOFA_BACKUP_KEY    = $env:FOFA_BACKUP_KEY
$script:FOFA_BACKUP2_EMAIL = $env:FOFA_BACKUP2_EMAIL
$script:FOFA_BACKUP2_KEY   = $env:FOFA_BACKUP2_KEY
$script:FOFA_EXHAUSTED     = @()

function Invoke-FofaSearch {
  param(
    [Parameter(Mandatory=$true)][string]$Query,
    [int]$Size = 100,
    [string]$Fields = "host,ip,port,title,server"
  )
  $q64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Query))
  $all = @()
  if ($script:FOFA_PRIMARY_KEY)  { $all += "primary" }
  if ($script:FOFA_BACKUP_KEY)   { $all += "backup" }
  if ($script:FOFA_BACKUP2_KEY)  { $all += "backup2" }
  if (-not $all) {
    throw "没有 FOFA 凭据：先设环境变量 FOFA_PRIMARY_EMAIL/FOFA_PRIMARY_KEY（或 FOFA_BACKUP_KEY、FOFA_BACKUP2_EMAIL+FOFA_BACKUP2_KEY）"
  }
  $tryOrder = @($all | Where-Object { $script:FOFA_EXHAUSTED -notcontains $_ }) + @($all | Where-Object { $script:FOFA_EXHAUSTED -contains $_ })
  foreach ($acc in $tryOrder) {
    if ($acc -eq "primary") {
      $uri = "https://fofa.info/api/v1/search/all?email=$($script:FOFA_PRIMARY_EMAIL)&key=$($script:FOFA_PRIMARY_KEY)&qbase64=$q64&size=$Size&fields=$Fields"
    } elseif ($acc -eq "backup") {
      $uri = "https://fofa.info/api/v1/search/all?key=$($script:FOFA_BACKUP_KEY)&qbase64=$q64&size=$Size&fields=$Fields"
    } else {
      $uri = "https://fofa.info/api/v1/search/all?email=$($script:FOFA_BACKUP2_EMAIL)&key=$($script:FOFA_BACKUP2_KEY)&qbase64=$q64&size=$Size&fields=$Fields"
    }
    try {
      $r = Invoke-WebRequest -Uri $uri -UseBasicParsing -TimeoutSec 30
      $j = $r.Content | ConvertFrom-Json
      if ($j.error -eq $true) {
        $em = [string]$j.errmsg
        if ($em -match "820041|频繁|上限|F点" -or $r.StatusCode -eq 429) {
          if ($script:FOFA_EXHAUSTED -notcontains $acc) { $script:FOFA_EXHAUSTED += $acc }
          continue
        }
      }
      return [pscustomobject]@{ account=$acc; data=$j; query=$Query }
    } catch {
      $msg = $_.Exception.Message
      if ($msg -match "429|Too Many") {
        if ($script:FOFA_EXHAUSTED -notcontains $acc) { $script:FOFA_EXHAUSTED += $acc }
        continue
      }
      if ($acc -eq "backup2") { throw }
    }
  }
  throw "FOFA all accounts failed/rate-limited"
}
