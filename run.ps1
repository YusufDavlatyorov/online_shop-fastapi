$ErrorActionPreference = "Stop"

# Load .env if present
if (Test-Path .env) {
    Get-Content .env | ForEach-Object {
        if ($_ -match '^([^#][^=]*)=(.*)$') {
            [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), "Process")
        }
    }
    Write-Host "Loaded .env" -ForegroundColor Green
}

$python = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $python) {
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($null -eq $pyLauncher) {
        throw "Python is not available in PATH. Install Python 3.11+ from python.org, then rerun this script."
    }
    $pythonCommand = "py"
    $pythonArgs = @("-3")
} else {
    $pythonCommand = "python"
    $pythonArgs = @()
}

$venvPython = ".\.venv\Scripts\python.exe"
$venvOk = $false
if (Test-Path $venvPython) {
    & $venvPython --version | Out-Null
    $venvOk = $LASTEXITCODE -eq 0
}

if (-not $venvOk) {
    if (Test-Path ".venv") {
        Rename-Item -Path ".venv" -NewName ".venv-broken-$(Get-Date -Format 'yyyyMMddHHmmss')"
    }
    & $pythonCommand @pythonArgs -m venv .venv
}

& $venvPython -m pip install --upgrade pip --quiet
& $venvPython -m pip install -r requirements.txt --quiet
& $venvPython -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
