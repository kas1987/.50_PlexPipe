# One-shot PlexPipe E: setup (needs PLEX_TOKEN in config\local\plex.env or env)
$ErrorActionPreference = "Stop"
$Runtime = if ($env:PLEXPIPE_RUNTIME_ROOT) { $env:PLEXPIPE_RUNTIME_ROOT } else { "E:\.50_PlexPipe" }
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")

if (-not (Test-Path "$Runtime\config\roots.yaml") -and (Test-Path "$Runtime\config\roots.example.yaml")) {
  Copy-Item "$Runtime\config\roots.example.yaml" "$Runtime\config\roots.yaml"
}

$VenvPlex = Join-Path $RepoRoot ".venv\Scripts\plexpipe.exe"
if (-not (Test-Path $VenvPlex)) {
  Push-Location $RepoRoot
  python -m venv .venv
  .\.venv\Scripts\pip install -e . -q
  Pop-Location
}

Push-Location $RepoRoot
.\.venv\Scripts\plexpipe inventory
.\.venv\Scripts\plexpipe paths check
.\.venv\Scripts\plexpipe export manifest
Pop-Location

Write-Host "Done. Setup does not create or modify Plex libraries."
