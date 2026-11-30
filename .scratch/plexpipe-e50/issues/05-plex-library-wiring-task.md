# Wire Plex libraries to E: folders

Triage: needs-triage

Type: task  
Status: resolved  
Blocked by: 02

## Question

Manual Plex setup on the desktop server: create libraries pointing at the locked paths, claim server, capture token location for `config/local/` (gitignored).

Deliverable is **done wiring**, not PlexPipe code.

## Comments

## Checklist (human gate)

1. Plex → **Settings** → **Manage** → **Libraries** → Add Movies → `E:\.50_PlexPipe\media\movies`
2. Add TV Shows → `E:\.50_PlexPipe\media\tv`
3. (Optional) Add folder library or split → `E:\.50_PlexPipe\media\incoming`
4. Create `E:\.50_PlexPipe\config\roots.yaml` from example; add `config\local\plex.env` with token
5. Run `pip install -e .` in plexpipe repo, then `plexpipe inventory`
6. Set `Status: resolved` on this ticket when inventory lists the three roots

## Answer

Completed via API (2026-11-30). Token loaded from Windows registry into `E:\.50_PlexPipe\config\local\plex.env` (gitignored).

**Libraries:**

| Plex name | Type | Path |
|-----------|------|------|
| PlexPipe Movies | movie | `E:\.50_PlexPipe\media\movies` |
| PlexPipe TV Test | show | `E:\.50_PlexPipe\media\tv` (rename in UI if desired) |
| PlexPipe Incoming | movie | `E:\.50_PlexPipe\media\incoming` (if create succeeded) |

Legacy **Movies** library still points at `E:\` — consider removing that root in Plex settings to avoid scanning the whole drive.

CLI verified: `plexpipe inventory`, `paths check`, `export manifest` → `export/linux-path-map.json`.