# check-env.ps1 —— 构建前自检：JDK 21、git、Gradle 缓存、三个 Maven 源连通性
# 用法： powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot

function Write-Section($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Ok($m)   { Write-Host "  [OK]   $m" -ForegroundColor Green }
function Warn($m) { Write-Host "  [WARN] $m" -ForegroundColor Yellow }
function Bad($m)  { Write-Host "  [FAIL] $m" -ForegroundColor Red }

Write-Section "系统"
Write-Host "  $([System.Environment]::OSVersion.VersionString)"
Write-Host "  PowerShell $($PSVersionTable.PSVersion)"
Write-Host "  python : $((Get-Command python -ErrorAction SilentlyContinue).Source)"

Write-Section "JAVA_HOME"
if ($env:JAVA_HOME) {
    $javac = Join-Path $env:JAVA_HOME 'bin\javac.exe'
    if (Test-Path $javac) { Ok "JAVA_HOME = $env:JAVA_HOME" }
    else { Bad "JAVA_HOME 指向的目录里没有 bin\javac.exe：$env:JAVA_HOME（Gradle 会直接报 invalid directory）" }
} else {
    Warn "JAVA_HOME 未设置"
}

if (Get-Command java -ErrorAction SilentlyContinue) {
    $line = (& java -version 2>&1 | Select-Object -First 1)
    Write-Host "  PATH 上的 java：$line"
} else {
    Bad "PATH 上找不到 java"
}

Write-Section "可用的 JDK 21 候选"
$candidates = @()
$candidates += $env:JAVA_HOME
$candidates += (Get-ChildItem 'D:\zulu21*', 'C:\Program Files\Java\jdk-21*',
    'C:\Program Files\Eclipse Adoptium\jdk-21*', "$env:USERPROFILE\.gradle\jdks\*" `
    -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })

function Resolve-Jdk($path) {
    if (-not $path -or -not (Test-Path $path) -or -not (Test-Path $path -PathType Container)) { return $null }
    if (Test-Path (Join-Path $path 'bin\javac.exe')) { return $path }
    foreach ($child in Get-ChildItem $path -Directory -ErrorAction SilentlyContinue) {
        if (Test-Path (Join-Path $child.FullName 'bin\javac.exe')) { return $child.FullName }
    }
    return $null
}

$found = @()
foreach ($c in $candidates) {
    if (-not $c) { continue }
    $jdkRoot = Resolve-Jdk $c
    if (-not $jdkRoot) { continue }
    $v = (& (Join-Path $jdkRoot 'bin\javac.exe') -version 2>&1)
    if ("$v" -match '21\.') { $found += $jdkRoot; Ok "$jdkRoot  ($v)" }
}
if ($found.Count -eq 0) { Bad "没找到带 javac 的 JDK 21。装一个：https://adoptium.net/temurin/releases/?version=21" }
elseif ($found.Count -gt 1) { Write-Host "  （多个候选时，build.ps1 取第一个）" }

Write-Section "git"
if (Get-Command git -ErrorAction SilentlyContinue) { Ok (& git --version) } else { Bad "找不到 git" }

Write-Section "Gradle 缓存"
$dists = "$env:USERPROFILE\.gradle\wrapper\dists"
if (Test-Path $dists) {
    $have = Get-ChildItem $dists -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }
    Ok "已缓存：$($have -join ', ')"
} else { Warn "没有 wrapper 缓存，首次构建要下 Gradle 8.6（约 130 MB）" }

Write-Section "网络（构建要用的三个源）"
foreach ($h in @('maven.fabricmc.net', 'maven.neoforged.net', 'services.gradle.org')) {
    $ok = Test-NetConnection -ComputerName $h -Port 443 -InformationLevel Quiet -WarningAction SilentlyContinue
    if ($ok) { Ok "$h : 443 可达" } else { Bad "$h : 443 连不上（构建会卡在依赖下载）" }
}

Write-Section "结论"
if ($found.Count -gt 0) {
    Write-Host "  可以直接跑： powershell -ExecutionPolicy Bypass -File scripts\build.ps1" -ForegroundColor Green
    Write-Host "  build.ps1 会自动用：$($found[0])"
} else {
    Write-Host "  先解决 JDK 21，再跑 build.ps1" -ForegroundColor Yellow
}
