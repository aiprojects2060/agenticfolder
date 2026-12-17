# Checks the template, builds the program and puts agenticfolder.exe in this folder.
# Run it again after each change in ../workspace-template or in this folder. "-Test" also runs the tests.
# Settings for one computer only (for example CARGO_HOME or CARGO_TARGET_DIR) go in build.local.ps1, which git ignores.
param([switch]$Test)
$ErrorActionPreference = 'Stop'
$local = Join-Path $PSScriptRoot 'build.local.ps1'
if (Test-Path $local) { . $local }
if (-not $env:CARGO_TARGET_DIR) { $env:CARGO_TARGET_DIR = Join-Path $PSScriptRoot 'target' }
$env:CARGO_BUILD_JOBS = [math]::Max(1, [math]::Floor([Environment]::ProcessorCount * 0.8))
# Keep the paths of this computer out of the exe.
$cargoHome = if ($env:CARGO_HOME) { $env:CARGO_HOME } else { Join-Path $HOME '.cargo' }
$env:CARGO_ENCODED_RUSTFLAGS = "--remap-path-prefix=$cargoHome=cargo" + [char]0x1f + "--remap-path-prefix=$PSScriptRoot=agenticfolder"
(Get-Process -Id $PID).PriorityClass = 'Idle' # the build programs get the same low priority

Push-Location $PSScriptRoot
try {
    python -I -B ..\workspace-template\_system\check.py
    if ($LASTEXITCODE) { throw 'The template has a problem. Correct it first.' }
    if ($Test) { cargo test --release; if ($LASTEXITCODE) { throw 'A test failed.' } }
    cargo build --release
    if ($LASTEXITCODE) { throw 'The build failed.' }
    if (Test-Path gen) { Remove-Item gen -Recurse } # helper files of the build tool, made again each time
    Copy-Item "$env:CARGO_TARGET_DIR\release\agenticfolder.exe" . -Force
    Get-Item agenticfolder.exe | Select-Object Name, Length, LastWriteTime
} finally { Pop-Location }
