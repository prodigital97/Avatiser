<#
Puts the Avatiser system in "Documents\Avatiser Content" on Windows, or updates it if it's already there.
Run again at any time: it never deletes or overwrites your own files.

  powershell -ExecutionPolicy Bypass -File setup-windows.ps1 [-Folder "D:\Avatiser Content"] [-KeysFrom "C:\path\to\old\.env"]
#>
param(
  [string]$Folder = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Avatiser Content'),
  [string]$KeysFrom = '',
  [string]$Repo = 'https://github.com/prodigital97/Avatiser.git',
  [string]$Branch = 'claude/amazing-albattani-4ifhg8'
)
$ErrorActionPreference = 'Continue'
function Have($n) { [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function Stop-Setup($m) { Write-Host "STOPPED: $m" -ForegroundColor Red; exit 1 }

if (-not (Have git)) { Stop-Setup 'Git is missing. Run: winget install Git.Git   then open a new window and run this again.' }
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
Set-Location -LiteralPath $Folder

# 1. the system: works in an empty folder, in one that already holds your content, and for updates
if (-not (Test-Path '.git')) { git init -q; if ($LASTEXITCODE) { Stop-Setup 'git init failed' }; git remote add origin $Repo }
git config core.longpaths true
git fetch -q origin $Branch
if ($LASTEXITCODE) { Stop-Setup 'Could not download from GitHub. Check the internet connection and your GitHub sign-in.' }
$current = git rev-parse --verify -q HEAD
if (-not $current) { git checkout -q -b $Branch --track "origin/$Branch" } else { git merge -q --ff-only "origin/$Branch" }
if ($LASTEXITCODE) { Stop-Setup 'Your copy has files or changes that clash with the update, so nothing was replaced. See the message above.' }
Write-Host "System folder: $Folder"

# 2. Python and its packages
$py = $null
foreach ($c in 'python', 'py', 'python3') { if (Have $c) { & $c -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>$null; if ($LASTEXITCODE -eq 0) { $py = $c; break } } }
if ($py) {
  & $py -m pip install --quiet --disable-pip-version-check -r studio/requirements.txt
  if ($LASTEXITCODE) { Write-Host 'Some Python packages did not install. See the message above.' -ForegroundColor Yellow } else { Write-Host "Python packages: ready ($py)" }
} else { Write-Host 'Python 3.9 or newer is missing. Run: winget install Python.Python.3.12' -ForegroundColor Yellow }
if (Have ffmpeg) { Write-Host 'ffmpeg: ready' } else { Write-Host 'ffmpeg is missing. Run: winget install Gyan.FFmpeg' -ForegroundColor Yellow }
if (-not (Have node)) { Write-Host 'Optional: Node.js for the campaign engine. Run: winget install OpenJS.NodeJS.LTS' }

# 3. keys stay on this computer, in studio\.env (never uploaded)
if (-not (Test-Path 'studio/.env')) {
  if ($KeysFrom -and (Test-Path -LiteralPath $KeysFrom)) { Copy-Item -LiteralPath $KeysFrom 'studio/.env'; Write-Host 'Keys: copied from your old .env' }
  else { Copy-Item 'studio/.env.example' 'studio/.env'; Write-Host 'Keys: open studio\.env in Notepad and paste them in' }
}
$names = Get-Content 'studio/.env' | Where-Object { $_ -match '^\s*([A-Za-z0-9_]+)\s*=\s*\S' } | ForEach-Object { ($_ -split '=')[0].Trim() }
if ($names -contains 'ARGOLINK_API_KEY') { if ($py) { & $py studio/tools/argo_run.py --balance } } else { Write-Host 'Still needed in studio\.env: ARGOLINK_API_KEY' -ForegroundColor Yellow }
if (-not ($names | Where-Object { $_ -in 'HF_KEY', 'HF_API_KEY', 'HF_API_KEY_ID' })) { Write-Host 'Still needed in studio\.env: HF_KEY (Higgsfield, for Soul 2.0 photos)' -ForegroundColor Yellow }
Write-Host 'Done. Open this folder in Claude Code or Antigravity and type /style-test' -ForegroundColor Green
exit 0
