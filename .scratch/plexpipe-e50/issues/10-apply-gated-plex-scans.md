# 10: Require Apply mode for Plex scans

Triage: ready-for-agent

**What to build:** The operator can preview a requested Plex library scan safely, then explicitly start a full or partial scan by passing Apply mode.

**Blocked by:** 07: Plex inventory with safe configuration

**Status:** resolved

- [x] A scan without `--apply` reports that it is a dry run and makes no Plex mutation.
- [x] A scan with `--apply` starts a scan for the selected Plex section.
- [x] An optional subpath is passed to Plex for a partial scan.
- [x] CLI behavior is verified with a stub Plex server for dry-run, full-scan, and partial-scan outcomes.

Resolution: Integrated on `integration/plexpipe-v0`; covered by the full CLI behavior suite.
