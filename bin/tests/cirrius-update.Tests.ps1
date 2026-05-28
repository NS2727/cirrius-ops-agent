#Requires -Modules @{ ModuleName = 'Pester'; ModuleVersion = '5.0' }

BeforeAll {
    $script:PS1Path = Join-Path $PSScriptRoot '..' 'cirrius-update.ps1' | Resolve-Path
    # Use AST extraction (not dot-source) — dot-sourcing runs the script body (git pull, install) destructively.
    $ast = [System.Management.Automation.Language.Parser]::ParseFile(
        $script:PS1Path, [ref]$null, [ref]$null
    )
    $funcs = $ast.FindAll(
        { $args[0] -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $false
    )
    $funcScript = ($funcs | ForEach-Object { $_.ToString() }) -join "`n"
    . ([scriptblock]::Create($funcScript))

    # Match production error environment so tests catch bugs that only surface under Stop semantics
    Set-StrictMode -Version Latest
    $ErrorActionPreference = "Stop"
}

Describe "Smoke" {
    It "script parses without syntax errors" {
        $errors = $null
        [System.Management.Automation.Language.Parser]::ParseFile($script:PS1Path, [ref]$null, [ref]$errors) | Out-Null
        $errors | Should -HaveCount 0
    }

    It "Resolve-VaultPath function is defined" {
        Get-Command Resolve-VaultPath -ErrorAction SilentlyContinue | Should -Not -BeNullOrEmpty
    }

    It "Archive-ServiceLogs function is defined" {
        Get-Command Archive-ServiceLogs -ErrorAction SilentlyContinue | Should -Not -BeNullOrEmpty
    }

    It "Invoke-DeprovisionV2Services function is defined" {
        Get-Command Invoke-DeprovisionV2Services -ErrorAction SilentlyContinue | Should -Not -BeNullOrEmpty
    }
}

Describe "Resolve-VaultPath" {
    BeforeEach {
        $script:OrigVaultPath = $env:CIRRIUS_VAULT_PATH
        $script:OrigUserProfile = $env:USERPROFILE
        $env:CIRRIUS_VAULT_PATH = $null
        $env:USERPROFILE = $TestDrive
    }

    AfterEach {
        $env:CIRRIUS_VAULT_PATH = $script:OrigVaultPath
        $env:USERPROFILE = $script:OrigUserProfile
    }

    It "returns CIRRIUS_VAULT_PATH env var when set" {
        $env:CIRRIUS_VAULT_PATH = "$TestDrive/MyVault"
        Resolve-VaultPath | Should -Be "$TestDrive/MyVault"
    }

    It "falls back to cirrius-config.json" {
        $cfgDir = Join-Path $TestDrive "CirriusVault\.claude"
        New-Item -ItemType Directory -Path $cfgDir -Force | Out-Null
        $cfgPath = Join-Path $cfgDir "cirrius-config.json"
        @{ vault = @{ path = "$TestDrive/ConfigVault" } } | ConvertTo-Json | Set-Content $cfgPath
        Resolve-VaultPath | Should -Be "$TestDrive/ConfigVault"
    }

    It "falls back to default CirriusVault directory" {
        $defaultVault = Join-Path $TestDrive "CirriusVault"
        New-Item -ItemType Directory -Path $defaultVault -Force | Out-Null
        Resolve-VaultPath | Should -Be $defaultVault
    }

    It "returns null when nothing resolvable" {
        Resolve-VaultPath | Should -BeNullOrEmpty
    }
}

Describe "Archive-ServiceLogs" {
    It "moves files from logs dir to vault archive" {
        $vault = Join-Path $TestDrive "vault"
        New-Item -ItemType Directory -Path $vault -Force | Out-Null
        $logsDir = Join-Path $TestDrive "logs"
        New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
        Set-Content (Join-Path $logsDir "app.log") "log data"

        Archive-ServiceLogs -SvcName "scheduler" -LogsDir $logsDir -Vault $vault

        $archiveDirs = Get-ChildItem (Join-Path $vault "70_Archive") -Directory
        $archiveDirs | Should -HaveCount 1
        $archiveDirs[0].Name | Should -BeLike "scheduler-logs-*"
        Get-Content (Join-Path $archiveDirs[0].FullName "app.log") | Should -Be "log data"
    }

    It "skips silently when logs dir does not exist" {
        $vault = Join-Path $TestDrive "vault"
        New-Item -ItemType Directory -Path $vault -Force | Out-Null
        $nonexistent = Join-Path $TestDrive "nonexistent"

        Archive-ServiceLogs -SvcName "scheduler" -LogsDir $nonexistent -Vault $vault

        Test-Path (Join-Path $vault "70_Archive") | Should -BeFalse
    }
}

Describe "Invoke-DeprovisionV2Services idempotency" {
    BeforeEach {
        $script:OrigVaultPath = $env:CIRRIUS_VAULT_PATH
        $script:OrigUserProfile = $env:USERPROFILE
        $env:CIRRIUS_VAULT_PATH = $null
        $env:USERPROFILE = $TestDrive

        # Set up a fake InstallDir (the function references $InstallDir)
        $script:InstallDir = Join-Path $TestDrive "install"
        New-Item -ItemType Directory -Path $script:InstallDir -Force | Out-Null
    }

    AfterEach {
        $env:CIRRIUS_VAULT_PATH = $script:OrigVaultPath
        $env:USERPROFILE = $script:OrigUserProfile
    }

    It "no tasks found - no banner, no delete calls" {
        Mock schtasks {
            # $global: required — Pester mock bodies don't propagate $LASTEXITCODE automatically
            $global:LASTEXITCODE = 1
        }

        $output = Invoke-DeprovisionV2Services 6>&1 | Out-String
        $output | Should -Not -BeLike "*deprovisioning*"
        Should -Invoke schtasks -Times 2 -Exactly -ParameterFilter { $args -contains '/Query' }
        Should -Invoke schtasks -Times 0 -Exactly -ParameterFilter { $args -contains '/Delete' }
    }

    It "only CirriusOpsAgentScheduler found - banner once, delete once" {
        Mock schtasks {
            # $global: required — Pester mock bodies don't propagate $LASTEXITCODE automatically
            if ($args -contains 'CirriusOpsAgentScheduler' -and $args -contains '/Query') {
                $global:LASTEXITCODE = 0
            } elseif ($args -contains '/Delete') {
                $global:LASTEXITCODE = 0
            } else {
                $global:LASTEXITCODE = 1
            }
        }

        $output = Invoke-DeprovisionV2Services 6>&1 | Out-String
        ($output | Select-String -Pattern "deprovisioning" -AllMatches).Matches.Count | Should -Be 1
        Should -Invoke schtasks -Times 1 -Exactly -ParameterFilter { $args -contains '/Delete' }
    }

    It "both tasks found - banner once, delete twice" {
        Mock schtasks {
            # $global: required — Pester mock bodies don't propagate $LASTEXITCODE automatically
            if ($args -contains '/Query') {
                $global:LASTEXITCODE = 0
            } elseif ($args -contains '/Delete') {
                $global:LASTEXITCODE = 0
            } else {
                $global:LASTEXITCODE = 1
            }
        }

        $output = Invoke-DeprovisionV2Services 6>&1 | Out-String
        ($output | Select-String -Pattern "deprovisioning" -AllMatches).Matches.Count | Should -Be 1
        Should -Invoke schtasks -Times 2 -Exactly -ParameterFilter { $args -contains '/Delete' }
    }

    It "only CirriusOpsAgentTelegram found - banner once, delete once" {
        Mock schtasks {
            # $global: required — Pester mock bodies don't propagate $LASTEXITCODE automatically
            if ($args -contains 'CirriusOpsAgentTelegram' -and $args -contains '/Query') {
                $global:LASTEXITCODE = 0
            } elseif ($args -contains 'CirriusOpsAgentScheduler' -and $args -contains '/Query') {
                $global:LASTEXITCODE = 1
            } elseif ($args -contains '/Delete') {
                $global:LASTEXITCODE = 0
            } else {
                $global:LASTEXITCODE = 1
            }
        }

        $output = Invoke-DeprovisionV2Services 6>&1 | Out-String
        ($output | Select-String -Pattern "deprovisioning" -AllMatches).Matches.Count | Should -Be 1
        Should -Invoke schtasks -Times 1 -Exactly -ParameterFilter { $args -contains '/Delete' }
    }
}

Describe "Structural: try/finally wrapping" {
    It "main body is wrapped in try/finally" {
        $content = Get-Content $script:PS1Path -Raw
        $ast = [System.Management.Automation.Language.Parser]::ParseInput($content, [ref]$null, [ref]$null)
        $tryStatements = $ast.FindAll(
            { $args[0] -is [System.Management.Automation.Language.TryStatementAst] }, $false
        )
        $tryStatements | Should -Not -BeNullOrEmpty
        $tryStatements | Where-Object { $_.Finally -ne $null } | Should -Not -BeNullOrEmpty
    }

    It "Pop-Location appears exactly once (only in finally)" {
        $content = Get-Content $script:PS1Path -Raw
        $matches = ([regex]::Matches($content, 'Pop-Location')).Count
        $matches | Should -Be 1
    }
}

Describe "Exit-code propagation" {
    It "exits 1 when git pull fails" {
        # Arrange: create a minimal fake install dir with a .git marker
        $fakeRepo = New-Item -ItemType Directory -Path (Join-Path $TestDrive "fake-repo") -Force
        New-Item -ItemType Directory -Path (Join-Path $fakeRepo ".git") -Force | Out-Null
        $env:CIRRIUS_INSTALL_DIR = $fakeRepo.FullName

        # Act: run the script as a subprocess so exit codes are real process exit codes
        $proc = Start-Process pwsh -ArgumentList @(
            "-NonInteractive", "-File", "`"$script:PS1Path`""
        ) -PassThru -Wait -NoNewWindow -RedirectStandardOutput (Join-Path $TestDrive "stdout.txt") `
          -RedirectStandardError (Join-Path $TestDrive "stderr.txt")

        # Assert: script must exit 1 when git pull fails (no git remote configured)
        $proc.ExitCode | Should -Be 1
    }

    AfterEach {
        $env:CIRRIUS_INSTALL_DIR = $null
    }
}
