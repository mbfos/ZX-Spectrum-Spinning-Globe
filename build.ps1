# Build the spinning globe: tables, assembly, tests, tape and GIFs.
# Usage: powershell -ExecutionPolicy Bypass -File build.ps1 [-Run] [-Frames 3328]
# -Run opens the tape in Speccy. Frames is the length of each long test;
# 3328 is 13 turns. It has to be 256 or more.
param([switch]$Run, [int]$Frames = 3328)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$python = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"  # NumPy, SkoolKit
$imagePython = 'C:\Python314\python.exe'                            # Pillow
$speccy = 'C:\Users\Jeff\Desktop\Coding-Projects\Speccy'
$assembler = "$speccy\sjasm\sjasmplus.exe"

function Invoke-Step($name, $program, $arguments) {
    Write-Host "== $name"
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}

# Assemble src/<name>.asm. Any warning stops the build too.
function Invoke-Assembler($name) {
    Write-Host "== Assemble $name"
    $ErrorActionPreference = 'Continue'     # it reports on stderr
    $said = & $assembler --nologo --msg=war --inc=src/gen `
        "--sym=builds/$name.sym" "--lst=builds/$name.lst" "src/$name.asm" 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($code -ne 0 -or $said) { $said | Out-Host; throw "$name failed" }
}

# Start a program without waiting for it; its output goes to a file.
function Start-Check($name, $program, $arguments) {
    $job = Start-Process $program $arguments -NoNewWindow -PassThru `
        -RedirectStandardOutput "builds/$name.txt" `
        -RedirectStandardError "builds/$name.err"
    $null = $job.Handle                     # needed to read ExitCode later
    @{ Name = $name; Job = $job }
}

# Wait for all of them, show what they said, and stop on failure.
function Wait-Checks($jobs) {
    $failed = @()
    foreach ($entry in $jobs) {
        $entry.Job.WaitForExit()
        Get-Content "builds/$($entry.Name).txt" | Out-Host
        if ($entry.Job.ExitCode -ne 0) {
            Get-Content "builds/$($entry.Name).err" | Out-Host
            $failed += $entry.Name
        }
    }
    if ($failed) { throw "Failed: $failed" }
}

New-Item -ItemType Directory -Force builds, builds\edge, src\gen | Out-Null
Invoke-Step 'Tables' $python @('tools/globe/make_globe_tables.py', 'src/gen')
Invoke-Step 'Budget on paper' $python @('tools/globe/budget.py')
Invoke-Assembler 'spinning_globe'
Invoke-Assembler 'beam_test'
Invoke-Step 'Tape' '.\bin2tap.exe' @('-a', '28672', '-r', '28672',
    '-c', '28671', '-b', '-n', 'globe', '-o', 'builds/spinning-globe.tap',
    'builds/spinning-globe.bin')
Invoke-Step 'Read the mock-up' $imagePython @('tools/harness/images.py',
    'unpack', 'reference/earth_upright.gif', 'builds/mock_up.raw')

Write-Host "== Test the recorder, the model, the globe ($Frames frames) and the tape"
$globe = 'tools/harness/test_globe.py', 'builds/spinning-globe.bin',
    'builds/spinning_globe.sym'
$jobs = @(
    Start-Check 'test_beam' $python @('tools/harness/test_beam.py',
        'builds/beam_test.bin', 'builds/beam_test.sym')
    Start-Check 'test_model' $python @('tools/globe/compare_mock_up.py',
        'builds/mock_up.raw')
    Start-Check 'edge_options' $python @('tools/globe/edge_options.py',
        'builds/edge')
    Start-Check 'test_late' $python ($globe + @('512', 'late'))
    Start-Check 'test_steady' $python ($globe +
        @("$Frames", 'steady', 'builds/globe.raw'))
    Start-Check 'test_shaken' $python ($globe + @("$Frames", 'shaken'))
    Start-Check 'test_speccy' $python ($globe + @("$Frames", 'speccy'))
    Start-Check 'test_tape' $python @('tools/harness/test_tape.py',
        'builds/spinning-globe.bin', 'builds/spinning_globe.sym',
        'builds/spinning-globe.tap'))
Wait-Checks $jobs

Write-Host '== Pictures of one turn'
$jobs = @(
    Start-Check 'film' $imagePython @('tools/harness/images.py', 'film',
        'builds/spinning-globe.gif', 'builds/globe.raw')
    Start-Check 'compare' $imagePython @('tools/harness/images.py', 'compare',
        'builds/compare.gif', 'builds/compare.png', 'Mock-up',
        'reference/earth_upright.gif', 'Z80', 'builds/globe.raw')
    Start-Check 'closeup' $imagePython @('tools/harness/images.py', 'closeup',
        'builds/edge-before-after.gif', 'builds/edge-before-after.png',
        'Before', 'builds/edge/now.raw', 'After', 'builds/globe.raw'))
Wait-Checks $jobs
Write-Host 'Built builds/spinning-globe.tap'
if ($Run) { & "$speccy\Speccy.exe" -48 -fasttap "$PSScriptRoot\builds\spinning-globe.tap" }
