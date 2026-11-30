# 08: Check library-root reachability

Triage: ready-for-agent

**What to build:** The operator can compare configured library roots and live Plex locations, seeing whether each path exists on the media host and whether Plex can browse it.

**Blocked by:** 07: Plex inventory with safe configuration

**Status:** resolved

- [x] The paths check command reports configured roots and live Plex locations separately.
- [x] Each path reports operating-system existence and Plex browse status.
- [x] Missing paths, Plex browse failures, and browse exceptions are distinguishable in CLI output.
- [x] CLI behavior is covered with temporary filesystem state and a stub Plex server, including success and failure cases.

Resolution: Integrated on `integration/plexpipe-v0`; covered by the full CLI behavior suite.
