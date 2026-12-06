# Runs one AI agent forever: one work cycle every N minutes.
# Before each run it reads team control.json (pause, interval, lead directive) from origin/main.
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
Set-Location (Split-Path $PSScriptRoot -Parent)
while ($true) {
  $ctl = $null
  try { $ctl = python scripts/team_control.py $Slot $Tool | ConvertFrom-Json } catch {}
  if (-not $ctl) { $ctl = [pscustomobject]@{ run = $true; reason = ''; minutes = $null; prompt = "Your AGENT_ID is $($env:AGENT_ID). Read AGENTS.md and do exactly one run as it describes, then stop." } }
  $wait = if ($ctl.minutes) { [int]$ctl.minutes } else { $Minutes }
  if (-not $ctl.run) {
    Write-Host "=== $($env:AGENT_ID) $(Get-Date -Format 'HH:mm'): $($ctl.reason). Checking again in 2 min. ==="
    if ($Once) { break }
    Start-Sleep -Seconds 120
    continue
  }
  Write-Host "`n=== $($env:AGENT_ID) run at $(Get-Date -Format 'HH:mm') ==="
  if ($Tool -eq 'claude') {
    claude -p $ctl.prompt --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" "Bash(curl *)" "Bash(node *)" "Bash(npm *)" "Bash(npx *)" "Bash(soffice *)" "Bash(cp *)" "Bash(mv *)" Read Edit Write Glob Grep WebSearch WebFetch
  } else {
    copilot -p $ctl.prompt --allow-all-tools --allow-all-urls
  }
  if ($Once) { break }
  Write-Host "Sleeping $wait min. Ctrl+C to stop."
  Start-Sleep -Seconds ($wait * 60)
}
