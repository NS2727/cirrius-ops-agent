# cirrius-update.ps1 — Deprovision v2 services (idempotent), pull latest, and reinstall the plugin (Windows)
# Usage: & cirrius-update.ps1

#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Info  { param([string]$Msg) Write-Host "[+] $Msg" -ForegroundColor Green }
function Write-Warn  { param([string]$Msg) Write-Host "[!] $Msg" -ForegroundColor Yellow }
function Write-Err   { param([string]$Msg) Write-Host "[x] $Msg" -ForegroundColor Red }

# ─── Resolve install directory ───────────────────────────────────────────────
$InstallDir = if ($env:CIRRIUS_INSTALL_DIR) { $env:CIRRIUS_INSTALL_DIR } else { Join-Path $env:USERPROFILE ".cirrius-ops-agent" }

if (-not (Test-Path $InstallDir)) {
    Write-Err "Install directory not found: $InstallDir"
    Write-Err "Set CIRRIUS_INSTALL_DIR if you installed to a non-default location."
    exit 1
}

if (-not (Test-Path (Join-Path $InstallDir ".git"))) {
    Write-Err "$InstallDir exists but is not a git repository."
    Write-Err "Re-clone: gh repo clone CirriusSolutions/cirrius-ops-agent $InstallDir"
    exit 1
}

Push-Location $InstallDir
try {

# ─── Step 0: Deprovision v2 services (before git pull) ─────────────────────

function Resolve-VaultPath {
    # 1. CIRRIUS_VAULT_PATH env var
    if ($env:CIRRIUS_VAULT_PATH) { return $env:CIRRIUS_VAULT_PATH }

    # 2. cirrius-config.json in default vault location
    $CfgPath = Join-Path $env:USERPROFILE "CirriusVault\.claude\cirrius-config.json"
    if (Test-Path $CfgPath) {
        try {
            $data = Get-Content $CfgPath -Raw | ConvertFrom-Json
            $vp = $data.vault.path
            if ($vp) { return $vp }
        } catch {
            Write-Warn "cirrius-config.json found but could not be parsed — falling back to default vault path. ($_)"
        }
    }

    # 3. Default vault location
    $DefaultVault = Join-Path $env:USERPROFILE "CirriusVault"
    if (Test-Path $DefaultVault) { return $DefaultVault }

    return $null
}

function Archive-ServiceLogs {
    param([string]$SvcName, [string]$LogsDir, [string]$Vault)
    if (Test-Path $LogsDir) {
        $DateStr = Get-Date -Format "yyyy-MM-dd"
        $ArchiveDir = Join-Path $Vault "70_Archive\${SvcName}-logs-${DateStr}"
        New-Item -ItemType Directory -Path $ArchiveDir -Force | Out-Null
        $skipped = 0
        Get-ChildItem $LogsDir -File | ForEach-Object {
            try {
                Move-Item $_.FullName -Destination $ArchiveDir
            } catch {
                $skipped++
            }
        }
        Write-Info "Archived $SvcName logs to $ArchiveDir"
        if ($skipped -gt 0) { Write-Warn "$skipped $SvcName log file(s) could not be moved (locked?) — left in $LogsDir" }
    }
}

function Invoke-DeprovisionV2Services {
    $Found = $false

    # ── Windows: schtasks ─────────────────────────────────────────────────
    schtasks /Query /TN "CirriusOpsAgentScheduler" 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $Found = $true
        Write-Info "Detected v2 services — deprovisioning..."
        schtasks /Delete /TN "CirriusOpsAgentScheduler" /F 2>$null | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Warn "Failed to delete CirriusOpsAgentScheduler task — may need manual cleanup via Task Scheduler." }
    }

    schtasks /Query /TN "CirriusOpsAgentTelegram" 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        if (-not $Found) { Write-Info "Detected v2 services — deprovisioning..." }  # Banner once even if both tasks exist
        $Found = $true
        schtasks /Delete /TN "CirriusOpsAgentTelegram" /F 2>$null | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Warn "Failed to delete CirriusOpsAgentTelegram task — may need manual cleanup via Task Scheduler." }
    }

    # ── Log archival ──────────────────────────────────────────────────────
    $SchedLogs = Join-Path $InstallDir "services\scheduler\logs"
    $TgLogs = Join-Path $InstallDir "services\telegram-bridge\logs"

    if ((Test-Path $SchedLogs) -or (Test-Path $TgLogs)) {
        $Found = $true
        $Vault = Resolve-VaultPath
        if ($Vault) {
            Archive-ServiceLogs "scheduler" $SchedLogs $Vault
            Archive-ServiceLogs "telegram-bridge" $TgLogs $Vault
        } else {
            Write-Warn "Vault path not resolved - service logs left in place."
        }
    }

    # Silently skip when nothing found
}

Invoke-DeprovisionV2Services

# ─── Step 1: Pull latest ────────────────────────────────────────────────────
Write-Info "Pulling latest from origin/main..."
git pull origin main
if ($LASTEXITCODE -ne 0) {
    Write-Err "git pull failed. Plugin was not updated - your install is unchanged."
    Write-Err "Fix the issue above, then re-run cirrius-update.ps1."
    exit 1
}

# ─── Step 2: Run installer ───────────────────────────────────────────────────
Write-Info "Running install.ps1..."
& (Join-Path $InstallDir "install.ps1")
if ($LASTEXITCODE -ne 0) {
    Write-Err "Plugin reinstall failed. Your repo is up to date but the plugin was not updated."
    Write-Err "Re-run: & $(Join-Path $InstallDir 'install.ps1')"
    exit 1
}

# ─── Done ────────────────────────────────────────────────────────────────────
Write-Host ""
Write-Info "Update complete!"
Write-Host ""
Write-Info "Next steps:"
Write-Host "  1. Restart Claude Code so the new plugin version loads"
Write-Host "  2. Run cirrius-doctor to verify everything is green"

} finally {
    Pop-Location
}
