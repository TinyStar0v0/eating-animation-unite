# build.ps1 - one-shot build of the 1.21.1 line: three loaders, merged into a single jar
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1 -Only fabric
#   powershell -ExecutionPolicy Bypass -File scripts\build.ps1 -Retry 2
#
# Steps:
#   1. locate a real JDK 21 (a JAVA_HOME pointing at java.exe will break Gradle)
#   2. build fabric, neoforge and forge with their own wrappers, logs into logs\
#   3. merge the results with tools\merge_jars.py into dist\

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
function Fail($m) { Write-Host "`n[FAIL] $m" -ForegroundColor Red; exit 1 }

Section "Locating JDK 21"
function Resolve-Jdk($path) {
    if (-not $path -or -not (Test-Path $path) -or -not (Test-Path $path -PathType Container)) { return $null }
    if (Test-Path (Join-Path $path 'bin\javac.exe')) { return $path }
    foreach ($child in Get-ChildItem $path -Directory -ErrorAction SilentlyContinue) {
        if (Test-Path (Join-Path $child.FullName 'bin\javac.exe')) { return $child.FullName }
    }
    return $null
}

$candidates = @($env:JAVA_HOME) + @(
    Get-ChildItem 'D:\zulu21*', 'C:\Program Files\Java\jdk-21*',
    'C:\Program Files\Eclipse Adoptium\jdk-21*', "$env:USERPROFILE\.gradle\jdks\*" `
        -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })

$jdk = $null
foreach ($c in $candidates) {
    if (-not $c) { continue }
    $jdkRoot = Resolve-Jdk $c
    if (-not $jdkRoot) { continue }
    $v = (& (Join-Path $jdkRoot 'bin\javac.exe') -version 2>&1)
    if ("$v" -match '21\.') { $jdk = $jdkRoot; break }
}
if (-not $jdk) { Fail "no JDK 21 with javac found. Run scripts\check-env.ps1 to see what is missing." }

$env:JAVA_HOME = $jdk
$env:PATH = "$jdk\bin;$env:PATH"
Write-Host "  JAVA_HOME = $jdk"

function Invoke-Build($name) {
    $dir = Join-Path $root $name
    $log = Join-Path $logs "$name-build.log"
    $attempt = 0
    while ($attempt -le $Retry) {
        $attempt++
        Section "$name build (attempt $attempt)"
        Push-Location $dir
        $out = & .\gradlew.bat build --stacktrace --no-daemon 2>&1
        $out | Tee-Object -FilePath $log | Out-Null
        $code = $LASTEXITCODE
        Pop-Location
        if ($code -eq 0) { Write-Host "  $name built" -ForegroundColor Green; return $true }
        Write-Host "  $name failed (exit $code), log: $log" -ForegroundColor Yellow
        if ($attempt -gt $Retry) { return $false }
        Write-Host "  retrying in 10s (flaky networks are common)..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }
    return $false
}

$ok = @()
if ($Only -eq 'all' -or $Only -eq 'fabric')   { if (Invoke-Build 'fabric')   { $ok += 'fabric' } }
if ($Only -eq 'all' -or $Only -eq 'neoforge') { if (Invoke-Build 'neoforge') { $ok += 'neoforge' } }
if ($Only -eq 'all' -or $Only -eq 'forge')    { if (Invoke-Build 'forge')    { $ok += 'forge' } }

if ($ok.Count -eq 0) {
    Fail "nothing built. Check the first 'error' line in logs\, and the table in docs\BUILD.md."
}

if ($NoMerge -or $ok.Count -lt 2) {
    Section "Merge skipped"
    Write-Host "  built: $($ok -join ', ')"
    exit 0
}

Section "Merging into a universal jar"
function Find-Jar($module) {
    $libs = Join-Path $root "$module\build\libs"
    Get-ChildItem $libs -Filter '*.jar' -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -notmatch 'sources|javadoc' } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
}

$fj = Find-Jar 'fabric'
$nj = Find-Jar 'neoforge'
$gj = Find-Jar 'forge'
if (-not $fj -or -not $nj) { Fail "build output missing: fabric=$($fj.FullName) neoforge=$($nj.FullName)" }

$outJar = Join-Path $root "dist\EatingAnimation-Unite-$version-universal.jar"
$mergeArgs = @('--fabric', $fj.FullName, '--neoforge', $nj.FullName, '--out', $outJar, '--version', $version)
if ($gj) { $mergeArgs += @('--forge', $gj.FullName) }
& python (Join-Path $root 'tools\merge_jars.py') @mergeArgs

if ($LASTEXITCODE -ne 0) { Fail "merge failed, see output above" }

Section "Done"
Write-Host "  artifact: $outJar" -ForegroundColor Green
Write-Host "  next: drop it into mods\, launch, eat an apple, watch the hotbar." -ForegroundColor Green
