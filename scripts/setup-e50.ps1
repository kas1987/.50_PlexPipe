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
  try {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "python -m venv failed with exit code $LASTEXITCODE" }
    .\.venv\Scripts\pip install -e . -q
    if ($LASTEXITCODE -ne 0) { throw "pip install failed with exit code $LASTEXITCODE" }
  }
  finally {
    Pop-Location
  }
}

Push-Location $RepoRoot
try {
  & $VenvPlex inventory
  if ($LASTEXITCODE -ne 0) { throw "plexpipe inventory failed with exit code $LASTEXITCODE" }
  & $VenvPlex paths check
  if ($LASTEXITCODE -ne 0) { throw "plexpipe paths check failed with exit code $LASTEXITCODE" }
  & $VenvPlex export manifest
  if ($LASTEXITCODE -ne 0) { throw "plexpipe export manifest failed with exit code $LASTEXITCODE" }
}
finally {
  Pop-Location
}

Write-Host "Done. Setup does not create or modify Plex libraries."
