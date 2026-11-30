# build.ps1 —— 一键构建 1.21.1 线的 universal jar（Fabric + NeoForge 合包）
#
# 用法：
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1 -Only fabric
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1 -Retry 2
#
# 做的事：
#   1. 找一个真正的 JDK 21（本机 JAVA_HOME 是坏的，指向 java.exe 而不是 JDK 根目录）
#   2. 分别跑 fabric、neoforge 的 gradlew build，日志落到 logs\
#   3. 用 tools\merge_jars.py 合成 dist\EatingAnimation-<ver>-universal.jar

param(
    [ValidateSet('all', 'fabric', 'neoforge', 'forge')]
    [string]$Only = 'all',
    [int]$Retry = 1,
    [switch]$NoMerge
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$version = '2.0.0+1.21.1'
$logs = Join-Path $root 'logs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null

function Section($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Fail($m) { Write-Host "`n[失败] $m" -ForegroundColor Red; exit 1 }

Section "查找 JDK 21"
$candidates = @($env:JAVA_HOME) + @(
    Get-ChildItem 'D:\zulu21*', 'C:\Program Files\Java\jdk-21*',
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

$jdk = $null
foreach ($c in $candidates) {
    if (-not $c) { continue }
    $jdkRoot = Resolve-Jdk $c
    if (-not $jdkRoot) { continue }
    $v = (& (Join-Path $jdkRoot 'bin\javac.exe') -version 2>&1)
    if ("$v" -match '21\.') { $jdk = $jdkRoot; break }
}
if (-not $jdk) { Fail "找不到 JDK 21（要有 bin\javac.exe）。先跑 scripts\check-env.ps1 看缺什么。" }

$env:JAVA_HOME = $jdk
$env:PATH = "$jdk\bin;$env:PATH"
Write-Host "  JAVA_HOME = $jdk"

function Invoke-Build($name) {
    $dir = Join-Path $root $name
    $log = Join-Path $logs "$name-build.log"
    $attempt = 0
    while ($attempt -le $Retry) {
        $attempt++
        Section "$name 构建（第 $attempt 次）"
        Push-Location $dir
        $out = & .\gradlew.bat build --stacktrace --no-daemon 2>&1
        $out | Tee-Object -FilePath $log | Out-Null
        $code = $LASTEXITCODE
        Pop-Location
        if ($code -eq 0) { Write-Host "  $name 构建成功" -ForegroundColor Green; return $true }
        Write-Host "  $name 构建失败（exit $code），日志：$log" -ForegroundColor Yellow
        if ($attempt -gt $Retry) { return $false }
        Write-Host "  10 秒后重试（网络抖动很常见）..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }
    return $false
}

$ok = @()
if ($Only -eq 'all' -or $Only -eq 'fabric')   { if (Invoke-Build 'fabric')   { $ok += 'fabric' } }
if ($Only -eq 'all' -or $Only -eq 'neoforge') { if (Invoke-Build 'neoforge') { $ok += 'neoforge' } }
if ($Only -eq 'all' -or $Only -eq 'forge')    { if (Invoke-Build 'forge')    { $ok += 'forge' } }

if ($ok.Count -eq 0) {
    Fail "两个都没构建成功。先看 logs\ 里第一处 error，多半是插件/依赖版本号，见 docs\BUILD.md 的对照表。"
}

if ($NoMerge -or $ok.Count -lt 2) {
    Section "跳过合并"
    Write-Host "  已构建：$($ok -join ', ')"
    exit 0
}

Section "合并成 universal jar"
function Find-Jar($module) {
    $libs = Join-Path $root "$module\build\libs"
    Get-ChildItem $libs -Filter '*.jar' -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -notmatch 'sources|javadoc' } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
}

$fj = Find-Jar 'fabric'
$nj = Find-Jar 'neoforge'
$gj = Find-Jar 'forge'
if (-not $fj -or -not $nj) { Fail "找不到构建产物：fabric=$($fj.FullName) neoforge=$($nj.FullName)" }

$outJar = Join-Path $root "dist\EatingAnimation-Unite-$version-universal.jar"
$mergeArgs = @('--fabric', $fj.FullName, '--neoforge', $nj.FullName, '--out', $outJar, '--version', $version)
if ($gj) { $mergeArgs += @('--forge', $gj.FullName) }
& python (Join-Path $root 'tools\merge_jars.py') @mergeArgs

if ($LASTEXITCODE -ne 0) { Fail "合并失败，见上面输出" }

Section "完成"
Write-Host "  产物：$outJar" -ForegroundColor Green
Write-Host "  下一步：把 jar 放进 mods\，进游戏吃个苹果，看快捷栏有没有三帧。" -ForegroundColor Green
