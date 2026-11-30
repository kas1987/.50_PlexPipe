# Secrets and Plex token layout

Triage: needs-triage

Type: grilling  
Status: resolved  
Blocked by:

## Question

Where do Plex and PlexPipe secrets live on Windows, and what must never be committed?

Decide:

1. Token file path (`config/local/plex.env` vs other).
2. Whether `roots.yaml` on disk is gitignored (machine-specific) while `roots.example.yaml` stays in git.
3. How the CLI loads secrets (env file order, optional `%PLEX_TOKEN%`).

## Comments

## Answer

Locked layout on the runtime root (E:\.50_PlexPipe):

1. **Token:** `config/local/plex.env` with `PLEX_TOKEN=` (gitignored via `config/local/.gitignore`).
2. **`roots.yaml`:** machine-specific copy of `roots.example.yaml`; gitignored on E: repo (already in `.gitignore`).
3. **Load order (CLI):** `PLEX_TOKEN` in process env → `config/local/plex.env` → fail closed if missing. `PLEXPIPE_RUNTIME_ROOT` overrides default `E:\.50_PlexPipe`.
4. **Base URL:** `roots.yaml` → `plex.baseurl`, default `http://127.0.0.1:32400`.

**Asset:** `config/README.md` on runtime repo; `plexpipe.config` module in code repo.