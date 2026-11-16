<#
Run the repository's local regression checks on Windows.
Usage: .\scripts\run_all_checks.ps1
#>
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

function Test-SupportedPython {
    param([string]$Executable, [string[]]$Arguments = @())
    try {
        $versionText = (& $Executable @Arguments --version 2>&1 | Out-String).Trim()
        return $versionText -match 'Python 3\.(11|12)(\D|$)'
    } catch {
        return $false
    }
}

$python = $null
$venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'
if (Test-Path $venvPython) {
    # Do not trust a venv shim blindly: it may point at an interpreter that was removed.
    if (Test-SupportedPython $venvPython) { $python = $venvPython }
}
if (-not $python) {
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) {
        if (Test-SupportedPython $launcher.Source @('-3.12')) { $python = "$($launcher.Source) -3.12" }
    }
}
if (-not $python) {
    $command = Get-Command python -ErrorAction SilentlyContinue
    if ($command -and (Test-SupportedPython $command.Source)) { $python = $command.Source }
}
if (-not $python) {
    throw 'No usable Python 3.11/3.12 interpreter found. Create the README venv and install requirements.txt.'
}

$pythonExe = $python
$pythonArgs = @()
if ($python -match ' -3\.12$') {
    $pythonExe = $python.Substring(0, $python.LastIndexOf(' -3.12'))
    $pythonArgs = @('-3.12')
}
$null = New-Item -ItemType Directory -Force -Path 'reports/qa/evidence'
$checksFailed = $false
# Run all tests without coverage first. Coverage instrumentation slows the
# wall-clock-budgeted planners and can turn otherwise valid UI runs into
# time_budget_exceeded results.
& $pythonExe @pythonArgs -m pytest -q -ra 2>&1 | Tee-Object -FilePath 'reports/qa/evidence/pytest_full.log'
if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: full pytest suite exit code $LASTEXITCODE"; $checksFailed = $true }

# Measure core statement coverage separately; UI worker timing tests are
# exercised above without instrumentation. Keep the project's 85% gate.
& $pythonExe @pythonArgs -m pytest -q -ra tests --ignore=tests/ui `
    --cov=src.environment --cov=src.robot --cov=src.algorithms --cov=src.coverage --cov=src.analytics `
    --cov-report=term-missing --cov-report=html:reports/qa/coverage_html --cov-fail-under=85 2>&1 |
    Tee-Object -FilePath 'reports/qa/evidence/pytest_coverage.log'
if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: core coverage suite/85% threshold exit code $LASTEXITCODE"; $checksFailed = $true }

# Repeat the responsiveness gate in fresh pytest processes to expose intermittent stalls.
for ($run = 1; $run -le 5; $run++) {
    Write-Host "P6 responsiveness repetition $run/5"
    & $pythonExe @pythonArgs -m pytest -q -s tests/ui/test_p6_gate.py::test_p6_department_coverage_responsiveness_through_terminal_stop 2>&1 |
        Tee-Object -FilePath "reports/qa/evidence/p6_responsiveness_run_$run.log"
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: P6 responsiveness repetition $run"; $checksFailed = $true }
}

$null = & $pythonExe @pythonArgs -m ruff --version 2>$null
if ($LASTEXITCODE -eq 0) {
    & $pythonExe @pythonArgs -m ruff check src tests scripts
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: ruff exit code $LASTEXITCODE"; $checksFailed = $true }
} else {
    Write-Host 'SKIP: ruff is not installed in this interpreter.'
}

$mypyAvailable = $false
try {
    $mypyVersion = & $pythonExe @pythonArgs -m mypy --version 2>&1
    $mypyAvailable = ($LASTEXITCODE -eq 0)
} catch {
    $mypyAvailable = $false
}
if ($mypyAvailable) {
    & $pythonExe @pythonArgs -m mypy src
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: mypy exit code $LASTEXITCODE"; $checksFailed = $true }
} else {
    Write-Host 'SKIP: mypy is optional and is not installed in this interpreter.'
}

if ($checksFailed) { throw 'One or more regression, coverage, repeatability, or lint checks failed.' }
Write-Host 'PASS: regression suite, coverage, five P6 responsiveness runs, and available lint checks completed.'
