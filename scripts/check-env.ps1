# check-env.ps1 - preflight: JDK 21, git, Gradle cache, and the three Maven endpoints
# Usage: powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot

function Write-Section($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function Ok($m)   { Write-Host "  [OK]   $m" -ForegroundColor Green }
function Warn($m) { Write-Host "  [WARN] $m" -ForegroundColor Yellow }
function Bad($m)  { Write-Host "  [FAIL] $m" -ForegroundColor Red }

Write-Section "System"
Write-Host "  $([System.Environment]::OSVersion.VersionString)"
Write-Host "  PowerShell $($PSVersionTable.PSVersion)"
Write-Host "  python : $((Get-Command python -ErrorAction SilentlyContinue).Source)"

Write-Section "JAVA_HOME"
if ($env:JAVA_HOME) {
    $javac = Join-Path $env:JAVA_HOME 'bin\javac.exe'
    if (Test-Path $javac) { Ok "JAVA_HOME = $env:JAVA_HOME" }
    else { Bad "no bin\javac.exe under JAVA_HOME: $env:JAVA_HOME (Gradle will report an invalid directory)" }
} else {
    Warn "JAVA_HOME is not set"
}

if (Get-Command java -ErrorAction SilentlyContinue) {
    $line = (& java -version 2>&1 | Select-Object -First 1)
    Write-Host "  java on PATH: $line"
} else {
    Bad "no java on PATH"
}

Write-Section "JDK 21 candidates"
function Resolve-Jdk($path) {
    if (-not $path -or -not (Test-Path $path) -or -not (Test-Path $path -PathType Container)) { return $null }
    if (Test-Path (Join-Path $path 'bin\javac.exe')) { return $path }
    foreach ($child in Get-ChildItem $path -Directory -ErrorAction SilentlyContinue) {
        if (Test-Path (Join-Path $child.FullName 'bin\javac.exe')) { return $child.FullName }
    }
    return $null
}

$candidates = @()
if ($env:JAVA_HOME) { $candidates += $env:JAVA_HOME }
$candidates += (Get-ChildItem 'D:\zulu21*', 'C:\Program Files\Java\jdk-21*',
    'C:\Program Files\Eclipse Adoptium\jdk-21*', "$env:USERPROFILE\.gradle\jdks\*" `
    -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })

$found = @()
foreach ($c in $candidates) {
    if (-not $c) { continue }
    $jdkRoot = Resolve-Jdk $c
    if (-not $jdkRoot) { continue }
    $v = (& (Join-Path $jdkRoot 'bin\javac.exe') -version 2>&1)
    if ("$v" -match '21\.') { $found += $jdkRoot; Ok "$jdkRoot  ($v)" }
}
if ($found.Count -eq 0) { Bad "no JDK 21 with javac found. Install one: https://adoptium.net/temurin/releases/?version=21" }
elseif ($found.Count -gt 1) { Write-Host "  (build.ps1 picks the first one)" }

Write-Section "git"
if (Get-Command git -ErrorAction SilentlyContinue) { Ok (& git --version) } else { Bad "git not found" }

Write-Section "Gradle cache"
$dists = "$env:USERPROFILE\.gradle\wrapper\dists"
if (Test-Path $dists) {
    $have = Get-ChildItem $dists -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }
    Ok "cached: $($have -join ', ')"
} else { Warn "no wrapper cache; the first build downloads a Gradle distribution" }

Write-Section "Network (the three Maven endpoints)"
foreach ($h in @('maven.fabricmc.net', 'maven.neoforged.net', 'maven.minecraftforge.net')) {
    $ok = Test-NetConnection -ComputerName $h -Port 443 -InformationLevel Quiet -WarningAction SilentlyContinue
    if ($ok) { Ok "$h : 443 reachable" } else { Bad "$h : 443 unreachable (the matching module cannot build)" }
}

Write-Section "Verdict"
if ($found.Count -gt 0) {
    Write-Host "  ready: powershell -ExecutionPolicy Bypass -File scripts\build.ps1" -ForegroundColor Green
    Write-Host "  build.ps1 will use: $($found[0])"
} else {
    Write-Host "  fix JDK 21 first, then run build.ps1" -ForegroundColor Yellow
}
