# Runs one AI agent forever: one work cycle every N minutes.
# Usage (from repo root):
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool claude
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool copilot
param(
  [Parameter(Mandatory)][ValidateSet('p1','p2','p3')][string]$Slot,
  [Parameter(Mandatory)][ValidateSet('claude','copilot')][string]$Tool,
  [int]$Minutes = 10,
  [switch]$Once
)
$env:AGENT_ID = "$Slot-$Tool"
$prompt = "Your AGENT_ID is $($env:AGENT_ID). Read AGENTS.md and do exactly one run as it describes, then stop."
Set-Location (Split-Path $PSScriptRoot -Parent)
while ($true) {
  Write-Host "`n=== $($env:AGENT_ID) run at $(Get-Date -Format 'HH:mm') ==="
  if ($Tool -eq 'claude') {
    claude -p $prompt --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" Read Edit Write Glob Grep WebSearch WebFetch
  } else {
    copilot -p $prompt --allow-all-tools --allow-all-urls
  }
  if ($Once) { break }
  Write-Host "Sleeping $Minutes min. Ctrl+C to stop."
  Start-Sleep -Seconds ($Minutes * 60)
}
