param([switch]$Auth)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$taskNode = Get-Command node -ErrorAction SilentlyContinue
$taskPython = $null
if ($taskNode) {
    $taskDeps = Split-Path (Split-Path (Split-Path $taskNode.Path))
    $taskCandidate = Join-Path $taskDeps 'python\python.exe'
    if (Test-Path -LiteralPath $taskCandidate) { $taskPython = $taskCandidate }
}
if (-not $taskPython) {
    $taskCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($taskCommand) { $taskPython = $taskCommand.Path }
}
if (-not $taskPython) { throw 'Python 3.10+ is required. Install it from python.org.' }
Write-Output 'Open http://127.0.0.1:8765 after the server starts.'
$taskArguments = @()
if ($Auth) { $taskArguments += '--auth' }
& $taskPython (Join-Path $PSScriptRoot 'backend\server.py') @taskArguments
