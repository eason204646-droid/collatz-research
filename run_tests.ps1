# PowerShell entry point for the cross-platform checks in run_tests.py.
param(
    [string]$Python = "python"
)

$ErrorActionPreference = 'Stop'
& $Python -X utf8 (Join-Path $PSScriptRoot 'run_tests.py')
exit $LASTEXITCODE
