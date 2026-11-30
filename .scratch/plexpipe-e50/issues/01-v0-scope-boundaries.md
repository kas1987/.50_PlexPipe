# PlexPipe v0 scope boundaries

Triage: needs-triage

Type: grilling  
Status: resolved  
Blocked by:

## Question

What is **in scope for PlexPipe v0** on Windows, versus what stays Plex/Tautulli/manual for now?

Concretely decide:

1. Primary operator (you only vs household).
2. Must-have outcomes for v0 (pick up to three): library root inventory, path reachability (laptop SMB), scan orchestration, migration manifest export, simple dashboard.
3. What v0 explicitly does **not** build (e.g. download automation, transcoding, multi-Plex aggregation).

## Comments

## Answer

Confirmed with operator (2026-11-30):

1. **Operator:** Personal use only — migration prep and solo ops, not household admin product.
2. **v0 must-haves (three):** library root inventory; migration manifest export (roots + Linux path map); path reachability checks for configured roots (incl. future laptop SMB).
3. **Out of v0:** Sonarr/Radarr automation; Tautulli; Kometa; multi-Plex aggregation; family-facing web UI/auth; always-on Windows daemon/service (defer to Linux media host); scans without explicit opt-in.
4. **Surface:** Python CLI on Windows (`inventory`, `export`, reachability probes; optional `scan` subcommands).
5. **Plex mutation policy:** Default read-only + export; library scans only with an explicit `--apply` flag (no accidental writes).

**v0 command sketch (non-binding):** `plexpipe inventory`, `plexpipe paths check`, `plexpipe export manifest`, `plexpipe scan --apply …`