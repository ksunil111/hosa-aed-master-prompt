# Runs one AI agent forever: one work cycle every N minutes.
# Each agent works in its OWN git worktree (..\magperf-<AGENT_ID>) so agents on the same PC
# never share a checkout. A lock file stops the same agent from running twice on one PC.
# Before each run it reads team control.json (pause, interval, lead directive) from origin/main.
# Usage (from repo root):
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool claude
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool copilot
param(
  [Parameter(Mandatory)][ValidateSet('p1','p2','p3')][string]$Slot,
  [Parameter(Mandatory)][ValidateSet('claude','copilot','gemini','agy','codex')][string]$Tool,
  [int]$Minutes = 10,
  [switch]$Once
)
$env:AGENT_ID = "$Slot-$Tool"
$repo = Split-Path $PSScriptRoot -Parent
$wt = Join-Path (Split-Path $repo -Parent) "magperf-$($env:AGENT_ID)"

# --- one copy per agent per PC ---
$lockDir = Join-Path $repo ".agent-control"
New-Item -ItemType Directory -Force $lockDir | Out-Null
$lock = Join-Path $lockDir "$($env:AGENT_ID).pid"
if (Test-Path $lock) {
  $old = Get-Content $lock -ErrorAction SilentlyContinue
  if ($old -and (Get-Process -Id $old -ErrorAction SilentlyContinue) -and [int]$old -ne $PID) {
    Write-Host "$($env:AGENT_ID) is already running (PID $old). Not starting a second copy."
    exit 1
  }
}
Set-Content $lock $PID

try {
  # --- own worktree ---
  if (-not (Test-Path (Join-Path $wt ".git"))) {
    git -C $repo fetch -q origin
    git -C $repo worktree prune
    git -C $repo worktree add --detach $wt origin/main
  }
  while ($true) {
    # keep the main folder (scripts, app) current; ignore failures if the user has local edits
    git -C $repo pull -q --ff-only 2>$null | Out-Null
    $ctl = $null
    try { $ctl = python (Join-Path $repo "scripts\team_control.py") $Slot $Tool | ConvertFrom-Json } catch {}
    if (-not $ctl) { $ctl = [pscustomobject]@{ run = $true; reason = ''; minutes = $null; prompt = "Your AGENT_ID is $($env:AGENT_ID). Read AGENTS.md and do exactly one run as it describes, then stop." } }
    $wait = if ($ctl.minutes) { [int]$ctl.minutes } else { $Minutes }
    if (-not $ctl.run) {
      Write-Host "=== $($env:AGENT_ID) $(Get-Date -Format 'HH:mm'): $($ctl.reason). Checking again in 2 min. ==="
      if ($Once) { break }
      Start-Sleep -Seconds 120
      continue
    }
    Write-Host "`n=== $($env:AGENT_ID) run at $(Get-Date -Format 'HH:mm') in $wt ==="
    $extra = @($ctl.args | Where-Object { $_ })   # per-agent flags from control.json (effort, model)
    Set-Location $wt
    git fetch -q origin
    if ($Tool -eq 'claude') {
      claude -p $ctl.prompt --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" "Bash(curl *)" "Bash(node *)" "Bash(npm *)" "Bash(npx *)" "Bash(soffice *)" "Bash(cp *)" "Bash(mv *)" Read Edit Write Glob Grep WebSearch WebFetch @extra
    } elseif ($Tool -eq 'copilot') {
      copilot -p $ctl.prompt --allow-all-tools --allow-all-urls @extra
    } elseif ($Tool -eq 'gemini') {
      gemini --approval-mode yolo --skip-trust @extra -p $ctl.prompt
    } elseif ($Tool -eq 'agy') {
      agy --mode auto --dangerously-skip-permissions @extra --print $ctl.prompt
    } else {
      codex exec --dangerously-bypass-approvals-and-sandbox @extra $ctl.prompt
    }
    if ($Once) { break }
    Write-Host "Sleeping $wait min. Ctrl+C to stop."
    Start-Sleep -Seconds ($wait * 60)
  }
} finally {
  if ((Get-Content $lock -ErrorAction SilentlyContinue) -eq "$PID") { Remove-Item $lock -ErrorAction SilentlyContinue }
}
