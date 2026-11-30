# Canonical path layout on E:

Triage: needs-triage

Type: grilling  
Status: resolved  
Blocked by: 01

## Question

Lock the **on-disk layout** under `E:\.50_PlexPipe` and how it relates to Plex library folders.

Confirm or revise:

- `media/movies`, `media/tv`, `media/incoming` as Plex-backed roots.
- Whether `config/`, `export/`, `state/` stay PlexPipe-only (never scanned by Plex).
- Planned Linux mapping (e.g. `E:\.50_PlexPipe\media` → `/data/media`).

## Comments

## Answer

Operator confirmed existing scaffold (2026-11-30).

| Path | Plex library? | Role |
|------|---------------|------|
| `E:\.50_PlexPipe\media\movies` | Yes (Movies) | Canonical movie root |
| `E:\.50_PlexPipe\media\tv` | Yes (TV) | Canonical TV root |
| `E:\.50_PlexPipe\media\incoming` | Optional (folder) | Staging / spillover |
| `E:\.50_PlexPipe\config\` | **No** | PlexPipe + `roots.yaml`; `local/` for secrets |
| `E:\.50_PlexPipe\export\` | **No** | Migration manifests |
| `E:\.50_PlexPipe\state\` | **No** | CLI runtime (gitignored) |

**Linux mapping (locked):**

- `E:\.50_PlexPipe\media` → `/data/media`
- `E:\.50_PlexPipe\config` → `/opt/plexpipe/config`
- `E:\.50_PlexPipe\export` → `/opt/plexpipe/export`
- `E:\.50_PlexPipe\state` → `/opt/plexpipe/state`

**Asset:** example manifest at runtime repo `export/linux-path-map.example.json` (kas1987/.50_PlexPipe).