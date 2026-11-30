# PlexPipe — ubiquitous language

## Terms

| Term | Meaning |
|------|---------|
| **Media host** | The machine that runs Plex Media Server (desktop today; Linux box later). |
| **Runtime root** | `E:\.50_PlexPipe` — the git checkout, PlexPipe config, exports, and canonical media tree. Media blobs are not committed. |
| **Library root** | A folder Plex indexes under `media/` (`movies`, `tv`, `incoming`); not `config/`, `export/`, or `state/`. |
| **PlexPipe-only path** | `config/`, `export/`, or `state/` under the runtime root — never added as Plex library folders. |
| **Spillover source** | Non-authoritative storage (e.g. laptop) feeding the media host. |
| **Migration manifest** | Machine-readable map of library roots and paths for Windows → Linux cutover. |
| **Apply mode** | CLI flag (`--apply`) required before PlexPipe triggers mutating Plex actions (e.g. library scan). |

## Boundaries

- **PlexPipe v0** (personal CLI): read Plex library roots, check path reachability, export migration manifest; optional scans only with **Apply mode**. Does not replace Plex, Tautulli, *arr, Kometa, or a web dashboard.
- **Plex** remains the media server and primary viewer experience.