# 取回 jadx-1.5.3-all.jar（121 MB，超出 GitHub 单文件上限，放在 Release 附件里）
#
# 用法（在仓库根目录）：
#   powershell -ExecutionPolicy Bypass -File '360加固静态解密还原\辅助工具\fetch-jadx.ps1'
#
# 会下载到 360加固静态解密还原\辅助工具\jadx-1.5.3\lib\jadx-1.5.3-all.jar，
# 并校验 SHA256；已有正确文件时直接跳过。

$ErrorActionPreference = 'Stop'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$libDir = Join-Path $here 'jadx-1.5.3\lib'
$dst = Join-Path $libDir 'jadx-1.5.3-all.jar'

$url = 'https://github.com/Kevin6giao/work2/releases/download/jadx-1.5.3/jadx-1.5.3-all.jar'
$want = '05B8F908D6F5CDDE2E5FAE25E87C2D74095CA2E0FC1EF6AA8AA9B9619ECC3CB3'
$wantSize = 127558582

function Test-Jar {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $f = Get-Item -LiteralPath $Path
    if ($f.Length -ne $wantSize) { return $false }
    return ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -eq $want)
}

New-Item -ItemType Directory -Force -Path $libDir | Out-Null

if (Test-Jar $dst) {
    Write-Host "[skip] 已经是正确的 jar：$dst"
    exit 0
}

Write-Host "[get ] $url"
Write-Host "[to  ] $dst"

$curl = Get-Command curl.exe -ErrorAction SilentlyContinue
if ($curl) {
    # 断点续传 + 重试；失败时直接看 curl 退码
    & $curl.Source -L --fail --retry 3 --retry-delay 3 -C - -o $dst $url
    if ($LASTEXITCODE -ne 0) { throw "curl 下载失败，退码 $LASTEXITCODE" }
} else {
    Invoke-WebRequest -Uri $url -OutFile $dst -UseBasicParsing
}

if (-not (Test-Jar $dst)) {
    $got = if (Test-Path -LiteralPath $dst) { (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash } else { '(no file)' }
    throw "校验失败：期望 $want，实际 $got"
}

Write-Host "[ ok ] 校验通过，jadx 可以直接用了："
Write-Host "       $(Join-Path $here 'jadx-1.5.3\bin\jadx-gui.bat')"
