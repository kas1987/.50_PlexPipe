# PlexPipe v0 spec

Triage: ready-for-agent

## Problem Statement

The media host stores Plex-managed media alongside PlexPipe configuration, exports, and state. The operator needs a reliable view of which folders Plex indexes, whether configured library roots are visible both to Windows and Plex, and how those roots map to a future Linux media host. Without a small local tool, these checks and migration notes are manual and easy to let drift.

## Solution

PlexPipe v0 is a personal Python CLI for the Windows Plex media host. It reads configured library roots, connects to the local Plex Media Server, reports live library inventory and path reachability, exports a machine-readable Windows-to-Linux migration manifest, and offers an explicit scan command whose default is a dry run. Plex remains the media server and primary viewer.

The canonical runtime root is `E:\.50_PlexPipe`. The library roots are `media/movies`, `media/tv`, and `media/incoming`. Configuration, migration exports, and state live in separate runtime-root directories and must never become Plex library folders. A laptop may feed the incoming library by copy, while the media host remains authoritative.

## User Stories

1. As the PlexPipe operator, I want to list Plex library sections, types, and locations, so that I can see what the server currently indexes.
2. As the operator, I want to compare configured library roots with Plex's live locations, so that I can find drift between desired and actual setup.
3. As the operator, I want to know whether each configured root exists on the media host, so that I can identify missing or unavailable storage.
4. As the operator, I want to know whether Plex can browse each configured root, so that I can distinguish filesystem availability from Plex access.
5. As the operator, I want Plex API and path errors included in command output, so that I can diagnose failed checks without guessing.
6. As the operator, I want a migration manifest that maps Windows library roots to their Linux destinations, so that a future host cutover can preserve library organization.
7. As the operator, I want to choose an alternate manifest output location, so that I can review or archive an export without overwriting the default.
8. As the operator, I want a scan command to report its intended action without changing Plex by default, so that an accidental invocation cannot start a scan.
9. As the operator, I want to pass `--apply` before PlexPipe starts a scan, so that every mutating Plex action requires explicit intent.
10. As the operator, I want to scan a selected Plex section, so that I can refresh one library when needed.
11. As the operator, I want to request a partial scan for a subpath, so that I can limit work to the relevant part of a library.
12. As the operator, I want Plex credentials kept outside version control, so that the server token is not committed with the CLI source.
13. As the operator, I want an environment variable to override the locally stored token, so that automation and temporary sessions can supply credentials without editing files.
14. As the operator, I want a configurable local Plex base URL with localhost as the default, so that the CLI works on the media host and can target an explicitly configured server.
15. As the operator, I want the runtime root to be overrideable, so that I can use a different installation or a temporary root for validation.
16. As the operator, I want a clear configuration error when required roots or credentials are missing, so that setup problems are actionable.
17. As the operator, I want incoming media separated from organized movie and TV roots, so that copied spillover content has a clear staging location.
18. As the operator, I want the migration manifest to distinguish media library roots from PlexPipe-only directories, so that configuration and state are not mistaken for media during cutover.

## Implementation Decisions

- Keep v0 as a personal Python CLI. It is not a Plex replacement and does not add a daemon, web dashboard, or multi-server control plane.
- Keep Plex as the media server, library indexer, and primary viewing experience. Use the Plex API through the existing Python PlexAPI dependency.
- Use the canonical runtime root `E:\.50_PlexPipe`, with an environment override for alternate roots.
- Keep three configured library roots: movies, TV, and incoming. Keep `config/`, `export/`, and `state/` PlexPipe-only; never add these folders as Plex library locations.
- Keep the Windows media host authoritative. Laptop spillover is copy-only into incoming in v0; do not monitor laptop SMB shares.
- Use `config/roots.yaml` for Plex connection and library-root configuration. Resolve the Plex token from `PLEX_TOKEN` first, then the gitignored local token file under the runtime root.
- Default the Plex base URL to `http://127.0.0.1:32400` when no explicit value is configured.
- Provide `inventory`, `paths check`, `export manifest`, and `scan` CLI operations. Inventory reports live sections, types, and locations. Path checks report operating-system existence and Plex browse status for configured roots and live locations. Manifest export maps Windows roots to `/data/media/<library>` and records PlexPipe-only runtime locations. Scan accepts a section identifier and optional partial path.
- Require `--apply` before a scan calls Plex. Without it, report dry-run status and make no Plex mutation.
- Keep the future Linux host destination at `/data/media` for library content and `/opt/plexpipe/*` for PlexPipe-only runtime directories, as recorded in the wayfinder decisions.
- The Plex server has been wired to PlexPipe-named libraries on the three configured roots. A legacy `Movies` library still points at the whole `E:\` drive; its removal is manual maintenance, not an automated v0 action. The TV library currently has a temporary test-oriented name.
- Do not automate library creation, library renaming, or destructive Plex library cleanup in v0. The existing wiring was completed as a one-time setup task.

## Testing Decisions

- Use the CLI boundary as the primary seam: invoke commands with temporary runtime-root configuration and filesystem state, and substitute a stub Plex server at the PlexAPI boundary.
- Assert externally visible command output, exit behavior, manifest contents, and whether a Plex mutation was or was not requested. Avoid tests that assert private helper structure or implementation details.
- Cover inventory using multiple sections and locations, including empty locations and API errors.
- Cover `paths check` for present and missing local paths, Plex browse success/failure, and browse exceptions, for both configured roots and live Plex locations.
- Cover manifest export with and without an example template, the default destination, an explicit output destination, and preservation of Windows-to-Linux mappings plus PlexPipe-only path distinctions.
- Cover scan dry-run behavior to prove Plex is not called without `--apply`; cover full and partial scans with `--apply` to prove the selected section and optional path reach Plex.
- Cover configuration behavior through CLI-visible outcomes for runtime-root override, environment-token precedence over the local token file, local token fallback, missing credentials, and missing roots configuration.
- There is no established test suite or test framework in the current repository. Add behavior-focused CLI tests using the project's selected Python test tooling when implementation begins; no comparable test prior art was found in the repository.

## Out of Scope

- Replacing Plex Media Server or its web and client applications.
- A PlexPipe daemon, Windows service, headless scheduler, or web dashboard.
- Managing multiple Plex servers.
- Tautulli, Kometa, Sonarr/Radarr, or other *arr integrations.
- Monitoring, mounting, or scanning laptop SMB shares; spillover remains copy-only.
- Automated creation, renaming, or deletion of Plex libraries, including removal of the legacy whole-drive Movies location.
- NAS purchase or setup, and decisions about whether the future Linux machine is development-only, media-only, or both.
- Automatic Linux cutover. V0 only exports a migration manifest.
- Automatic scans; scans remain opt-in through Apply mode.

## Further Notes

- The relevant domain terms and boundaries are defined in the project glossary: **media host**, **runtime root**, **library root**, **PlexPipe-only path**, **spillover source**, **migration manifest**, and **Apply mode**.
- The wayfinder map records the Plex API research, canonical path layout, spillover model, secrets layout, and completed library wiring. The open decisions about the relationship to `E:\.40_Library` and the Linux box's role remain outside this v0 spec.
- The `plexpipe inventory`, `paths check`, and `export manifest` commands were run against the configured local Plex server during setup. That proves the one-time setup outcome at that time, not ongoing server availability or a future Linux cutover.
