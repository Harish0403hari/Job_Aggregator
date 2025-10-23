<#
Automated setup and run script for Windows PowerShell.

What it does:
- Installs minimal Python runtime dependencies (fastapi, uvicorn, streamlit, requests, pymongo)
- Optionally starts MongoDB via Docker if Docker is installed (recommended)
- Starts the FastAPI uvicorn server and the Streamlit dashboard as background processes

Usage (run from repository root):
  powershell -ExecutionPolicy Bypass -File .\scripts\setup_and_run.ps1

Note: On Windows you might need to run PowerShell as Administrator to start services or install system-wide packages.
#>

param(
    [switch]$UseDocker = $true,
    [switch]$InstallFullRequirements = $false
)

function Write-Ok($msg){ Write-Host "[OK] $msg" -ForegroundColor Green }
function Write-Err($msg){ Write-Host "[ERR] $msg" -ForegroundColor Red }
function Write-Info($msg){ Write-Host "[INFO] $msg" -ForegroundColor Cyan }

Push-Location -Path (Split-Path -Path $MyInvocation.MyCommand.Path -Parent) | Out-Null
Push-Location .. | Out-Null

Write-Info "Project root: $(Get-Location)"

# 1) Ensure Python is available
try{
    $py = & python -V 2>&1
    Write-Ok "Found Python: $py"
} catch {
    Write-Err "Python is not on PATH. Please install Python 3.9+ and re-run this script."
    exit 1
}

# 2) Install minimal runtime packages
if ($InstallFullRequirements) {
    Write-Info "Installing full requirements (may build compiled wheels)..."
    & python -m pip install -U pip
    & python -m pip install -r requirements.txt
} else {
    Write-Info "Installing minimal runtime Python packages (fastapi, uvicorn, streamlit, requests, pymongo)"
    & python -m pip install -U pip
    & python -m pip install fastapi uvicorn streamlit requests pymongo python-dotenv
}

# 3) Optionally start MongoDB via Docker
if ($UseDocker) {
    $dockerOk = $false
    try{ & docker --version > $null 2>&1; $dockerOk = $true } catch {}
    if ($dockerOk) {
        Write-Info "Docker found. Ensuring a MongoDB container is running..."
        # check if container exists
        $existing = (& docker ps -a --filter "name=jobagg-mongo" --format "{{.Names}}") -ne ''
        if (-not $existing) {
            Write-Info "Pulling and starting MongoDB container 'jobagg-mongo'..."
            & docker run -d -p 27017:27017 --name jobagg-mongo mongo:6 | Out-Null
            Start-Sleep -Seconds 3
            Write-Ok "MongoDB container started (listening on localhost:27017)"
        } else {
            $running = (& docker ps --filter "name=jobagg-mongo" --format "{{.Names}}") -ne ''
            if ($running) { Write-Ok "MongoDB container 'jobagg-mongo' already running." } else { Write-Info "Starting existing container 'jobagg-mongo'..."; & docker start jobagg-mongo | Out-Null; Start-Sleep -Seconds 2; Write-Ok "MongoDB container started." }
        }
    } else {
        Write-Info "Docker not found. If you have MongoDB installed locally, ensure it's running on localhost:27017."
    }
} else {
    Write-Info "Skipping Docker startup for MongoDB. Ensure MongoDB is running if you want persistent messages."
}

# 4) Start FastAPI (uvicorn) and Streamlit as background processes
Write-Info "Starting FastAPI (uvicorn) on http://127.0.0.1:8000"
$uvicornArgs = "-m uvicorn app:app --host 127.0.0.1 --port 8000"
Start-Process -FilePath python -ArgumentList $uvicornArgs -WindowStyle Hidden -PassThru | Out-Null
Start-Sleep -Seconds 1

Write-Info "Starting Streamlit dashboard on http://127.0.0.1:8501"
$streamlitArgs = "-m streamlit run dashboard/app.py --server.port 8501 --server.headless true"
Start-Process -FilePath python -ArgumentList $streamlitArgs -WindowStyle Hidden -PassThru | Out-Null

Start-Sleep -Seconds 2

Write-Ok "Services started."
Write-Host "API: http://127.0.0.1:8000/health"
Write-Host "Dashboard: http://127.0.0.1:8501"

Pop-Location | Out-Null
Pop-Location | Out-Null

Write-Info "To stop the background python services, use Task Manager or run: Get-Process -Name python | Stop-Process -Force"
