$ErrorActionPreference = "Stop"

$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..")
$VenvDir = if ($env:VENV_DIR) { $env:VENV_DIR } else { Join-Path $RootDir ".venv" }
$EnvFile = Join-Path $RootDir ".env"
$ServerExe = Join-Path $VenvDir "Scripts\clouddoc-mcp-server.exe"

Set-Location $RootDir

if (Test-Path $EnvFile) {
    Get-Content $EnvFile | ForEach-Object {
        $Line = $_.Trim()
        if ($Line -and -not $Line.StartsWith("#")) {
            $Name, $Value = $Line -split "=", 2
            if ($Name) {
                [Environment]::SetEnvironmentVariable($Name.Trim(), $Value.Trim(), "Process")
            }
        }
    }
}

if (-not (Test-Path $ServerExe)) {
    throw "Virtual environment is not ready. Run .\scripts\deploy.ps1 first."
}

& $ServerExe
