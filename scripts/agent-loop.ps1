# Runs one AI agent forever: one work cycle every N minutes.
# Each agent works in its OWN git worktree (..\magperf-<AGENT_ID>) so agents on the same PC
# never share a checkout. A lock file stops the same agent from running twice on one PC.
# Before each run it reads team control.json (pause, interval, lead directive) from origin/main.
# Usage (from repo root):
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool claude
#   .\scripts\agent-loop.ps1 -Slot p1 -Tool copilot
param(
  [Parameter(Mandatory)][ValidateSet('p1','p2','p3')][string]$Slot,
  [Parameter(Mandatory)][ValidateSet('claude','copilot','agy','codex','opencode')][string]$Tool,
  [int]$Minutes = 10,
  [switch]$Once
)
$env:AGENT_ID = "$Slot-$Tool"

# A click inside a console window turns on QuickEdit "Select" mode, which freezes every program writing to it
# (an agent once sat frozen for 23 hours that way). Turn QuickEdit off for this window.
try {
  Add-Type -Namespace AgentLoop -Name Console -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern System.IntPtr GetStdHandle(int h);
[DllImport("kernel32.dll")] public static extern bool GetConsoleMode(System.IntPtr h, out uint m);
[DllImport("kernel32.dll")] public static extern bool SetConsoleMode(System.IntPtr h, uint m);
'@ -ErrorAction Stop
  $hIn = [AgentLoop.Console]::GetStdHandle(-10); $cm = [uint32]0
  if ([AgentLoop.Console]::GetConsoleMode($hIn, [ref]$cm)) { [void][AgentLoop.Console]::SetConsoleMode($hIn, (($cm -band (-bnot 0x40)) -bor 0x80)) }
} catch {}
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
    # watchdog: if the AI CLI runs longer than max_run_minutes (hung), kill it so the loop keeps going
    $limit = if ($ctl.max_run_minutes) { [int]$ctl.max_run_minutes } else { 150 }
    $dog = Start-Job -ArgumentList $PID, $limit -ScriptBlock {
      param($loopPid, $limit)
      Start-Sleep -Seconds ($limit * 60)
      Get-CimInstance Win32_Process -Filter "ParentProcessId=$loopPid" |
        Where-Object { $_.Name -ne 'conhost.exe' -and $_.ProcessId -ne $PID } |
        ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null }
    }
    try {
    if ($Tool -eq 'claude') {
      claude -p $ctl.prompt --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" "Bash(curl *)" "Bash(node *)" "Bash(npm *)" "Bash(npx *)" "Bash(soffice *)" "Bash(cp *)" "Bash(mv *)" Read Edit Write Glob Grep WebSearch WebFetch @extra
    } elseif ($Tool -eq 'copilot') {
      copilot -p $ctl.prompt --allow-all-tools --allow-all-urls @extra
    } elseif ($Tool -eq 'agy') {
      agy --mode auto --dangerously-skip-permissions @extra --print $ctl.prompt
    } elseif ($Tool -eq 'opencode') {
      opencode run --auto --archived @extra $ctl.prompt
    } else {
      codex exec --dangerously-bypass-approvals-and-sandbox @extra $ctl.prompt
    }
    } finally {
      Stop-Job $dog -ErrorAction SilentlyContinue; Remove-Job $dog -Force -ErrorAction SilentlyContinue
    }
    if ($Once) { break }
    Write-Host "Sleeping $wait min. Ctrl+C to stop."
    Start-Sleep -Seconds ($wait * 60)
  }
} finally {
  if ((Get-Content $lock -ErrorAction SilentlyContinue) -eq "$PID") { Remove-Item $lock -ErrorAction SilentlyContinue }
}
