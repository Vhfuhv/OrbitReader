param(
    [string]$PipIndexUrl = $env:PIP_INDEX_URL,
    [string]$PipTrustedHost = $env:PIP_TRUSTED_HOST,
    [string]$IconPath = "assets\app-icon.ico",
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"

function Invoke-Native {
    param(
        [string]$FilePath,
        [string[]]$Arguments,
        [string]$FailureMessage
    )

    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw $FailureMessage
    }
}

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root "venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    throw "Virtual environment Python not found: $Python"
}

Push-Location $Root
try {
    if (-not $SkipInstall) {
        $PipArgs = @("-m", "pip", "install", "-r", "requirements.txt")
        if ($PipIndexUrl) {
            $PipArgs += @("-i", $PipIndexUrl)
            Write-Host "Using pip index: $PipIndexUrl"
        }
        if ($PipTrustedHost) {
            $PipArgs += @("--trusted-host", $PipTrustedHost)
            Write-Host "Using pip trusted host: $PipTrustedHost"
        }

        Invoke-Native `
            -FilePath $Python `
            -Arguments $PipArgs `
            -FailureMessage "Dependency installation failed. Check your network, SSL, proxy, or pass -PipIndexUrl/-PipTrustedHost."
    }
    else {
        Write-Host "Skipping dependency installation."
    }

    $RunningApp = Get-Process -Name "OrbitReader" -ErrorAction SilentlyContinue
    if ($RunningApp) {
        throw "OrbitReader is running. Close Orbit Reader before building so PyInstaller can replace dist\OrbitReader."
    }

    $BuildRoot = Join-Path ([System.IO.Path]::GetTempPath()) "OrbitReader-pyinstaller"
    $BuildWorkPath = Join-Path $BuildRoot ("work-" + [System.Diagnostics.Process]::GetCurrentProcess().Id)
    $SpecPath = Join-Path $Root ".pyinstaller-spec"
    New-Item -ItemType Directory -Path $BuildWorkPath -Force | Out-Null
    New-Item -ItemType Directory -Path $SpecPath -Force | Out-Null
    $FrontendPath = Join-Path $Root "frontend"

    $BuildArgs = @(
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name", "OrbitReader",
        "--workpath", $BuildWorkPath,
        "--specpath", $SpecPath,
        "--distpath", (Join-Path $Root "dist"),
        "--add-data", "$FrontendPath;frontend"
    )

    $ResolvedIconPath = Join-Path $Root $IconPath
    if (Test-Path $ResolvedIconPath) {
        $BuildArgs += @("--icon", $ResolvedIconPath)
    }
    else {
        Write-Host "Icon not found, building with default icon: $ResolvedIconPath"
    }

    $BuildArgs += "app_window.py"

    Invoke-Native `
        -FilePath $Python `
        -Arguments $BuildArgs `
        -FailureMessage "PyInstaller build failed."

    $DistDir = Join-Path $Root "dist\OrbitReader"
    if (-not (Test-Path $DistDir)) {
        throw "Build output directory not found: $DistDir"
    }

    $BundledDb = Join-Path $DistDir "rssreader.db"
    if (Test-Path $BundledDb) {
        Remove-Item -Path $BundledDb -Force
    }

    Write-Host "Built desktop app: $(Join-Path $DistDir 'OrbitReader.exe')"
    Write-Host "Runtime database path: %APPDATA%\OrbitReader\rssreader.db"
}
finally {
    Pop-Location
}
