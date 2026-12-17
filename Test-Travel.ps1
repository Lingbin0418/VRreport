param(
    [string]$UE = "D:/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe",
    [string]$Only = "."
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Test-Path $UE)) { throw "Set -UE to UnrealEditor-Cmd.exe" }
New-Item -ItemType Directory -Path Saved -Force | Out-Null

$hub   = "/Game/Maps/L_Hub"
$range = "/Game/Maps/L_Range"
$runes = "/Game/Maps/L_Runes"
$cliff = "/Game/Maps/L_Cliff"

$tests = @(
    @("runes", $hub,   "0 0 10 25 0 0",            $runes, 10),
    @("cliff", $hub,   "0 0 10 5 46 0",            $cliff, 42),
    @("range", $hub,   "0 0 10 5 -46 0",           $range, 65),
    @("pad",   $runes, "-2280 -80 100 0 180 0",    $hub,   10),
    @("exit",  $range, "-745 -1421 600 4 40 0",    $hub,   10)
)

$failed = 0
$runSummary = "Saved/check-results-" + (Get-Date -Format yyyyMMdd-HHmmss) + ".txt"
foreach ($test in $tests) {
    $id, $start, $pose, $end, $seconds = $test
    if ($id -notmatch $Only) { continue }
    $file = "Saved/check-$id.log"
    $prevEAP = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $UE "$PWD/final_exam.uproject" $start -game -nullrhi -novr -unattended -nosound -nop4 -NoShaderCompile -NoSplash -ddc=NoZenLocalFallback -benchmark -fps=30 "-benchmarkseconds=$seconds" "-ExecCmds=BugItGo $pose" -stdout -FullStdOutLogOutput -UTF8Output *> $file
    $rc = $LASTEXITCODE
    $ErrorActionPreference = $prevEAP
    $hits = Select-String -Path $file -SimpleMatch "Load map complete $end"
    $bad = Select-String -Path $file -Pattern "Accessed None|LogScript: Warning|LogBlueprint: Error|TravelFailure|Fatal error|LogStreaming: Error|Failed to load package"
    $travel = Select-String -Path $file -SimpleMatch "Load map complete /Game/"
    $last = $travel | Select-Object -Last 1
    $expected = if ($id -in @("range", "cliff")) { $hub } else { $end }
    if ($rc -ne 0 -or !$hits -or $bad -or !$last -or !$last.Line.EndsWith($expected)) { $failed++ }
    "test=$id exit=$rc target=$($hits.Count) errors=$($bad.Count) last=$($last.Line.Split(' ')[-1])" | Tee-Object -FilePath $runSummary -Append
}
if ($failed) { throw "$failed travel tests failed" }
