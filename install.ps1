# Windows launcher: finds Git Bash and runs install.sh (which also copies README.md and IMPROVEMENTS.md
# to ~/.claude/sdd-kit/) with the same arguments.
$ErrorActionPreference = "Stop"
$candidates = @(
  "C:\Program Files\Git\bin\bash.exe",
  "C:\Program Files (x86)\Git\bin\bash.exe",
  "$env:LOCALAPPDATA\Programs\Git\bin\bash.exe"
)
$bash = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $bash) {
  $cmd = Get-Command bash.exe -ErrorAction SilentlyContinue
  if ($cmd) { $bash = $cmd.Source }
}
if (-not $bash) {
  Write-Error "Git Bash not found. Install Git for Windows (https://git-scm.com/download/win) and re-run."
  exit 1
}
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $here
try {
  & $bash "./install.sh" @args
  exit $LASTEXITCODE
} finally { Pop-Location }
