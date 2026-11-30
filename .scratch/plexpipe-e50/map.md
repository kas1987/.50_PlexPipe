# Wayfinder map: PlexPipe on E:\.50_PlexPipe

## Destination

PlexPipe v0 is in this repository: canonical paths under `E:\.50_PlexPipe`, configured Plex library roots, CLI inventory and reachability, Linux migration export, and Apply-gated scans. The CLI history arrived from `integration/plexpipe-v0` in the former app checkout.

## Notes

- **Domain:** Windows desktop Plex host (E:); laptop as spillover only; future Linux always-on media/dev box (dad’s PC).
- **Repository:** `E:\.50_PlexPipe` is the local checkout and [kas1987/.50_PlexPipe](https://github.com/kas1987/.50_PlexPipe) is the remote. CLI, specs, config templates, and media paths share this tree. Media blobs stay gitignored.
- **Skills:** `/domain-modeling`, `/grilling`, `CONTEXT.md` in repo; `/research` for Plex API facts.
- **Bootstrap:** Filesystem scaffold on `E:\` was created at chart time (see [README](E:/.50_PlexPipe/README.md)); final paths stay subject to frontier tickets.

## Decisions so far

- **Single repository (2026-11-30):** `E:\.50_PlexPipe` and [kas1987/.50_PlexPipe](https://github.com/kas1987/.50_PlexPipe) hold the CLI, specs, and runtime layout. [kas1987/plexpipe](https://github.com/kas1987/plexpipe) is the earlier app remote only.
- [Plex API: inventory and scan surface](issues/03-plex-api-inventory-research.md) — No Plex Pass needed for list/scan/browse probes; use `python-plexapi` + owner token; webhooks out of scope for v0.
- [PlexPipe v0 scope boundaries](issues/01-v0-scope-boundaries.md) — Personal-use Python CLI: inventory, path checks, migration export; scans with `--apply` only; no daemon/UI/*arr/Tautulli in v0.
- [Canonical path layout on E:](issues/02-canonical-path-layout.md) — Plex libraries under `media/{movies,tv,incoming}`; `config`/`export`/`state` never in Plex; Linux map to `/data/media` + `/opt/plexpipe/*`.
- [Wire Plex libraries to E: folders](issues/05-plex-library-wiring-task.md) — PlexPipe-named libraries on all three roots; token in `config/local/plex.env`; legacy `Movies` @ `E:\` remains (remove manually).
- [Laptop spillover model](issues/04-laptop-spillover-model.md) — Copy-only to `media/incoming`; no laptop SMB in v0.
- [Secrets and Plex token layout](issues/06-secrets-layout.md) — `plex.env` + gitignored `roots.yaml`; env token overrides file.

## Spec

- [PlexPipe v0 spec](spec.md) — implemented; see tickets 07–10 for resolved CLI behavior slices.

## Not yet specified

- **Relationship to `E:\.40_Library`** and other E: zones (avoid collisions).
- **Dad’s Linux box** role split: dev vs media-only vs both.

## Out of scope

- Building a Plex Media Server replacement.
- NAS purchase/setup (future effort).
- Automating Sonarr/Radarr before Linux media host exists.
