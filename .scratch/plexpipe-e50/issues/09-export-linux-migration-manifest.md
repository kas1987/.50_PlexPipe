# 09: Export the Linux migration manifest

Triage: ready-for-agent

**What to build:** The operator can export a machine-readable mapping from configured Windows library roots to their planned Linux destinations, while keeping PlexPipe-only runtime paths distinct from media roots.

**Blocked by:** 07: Plex inventory with safe configuration

**Status:** resolved

- [x] The export manifest command writes the configured library roots and their Linux destinations to the default runtime export location.
- [x] The command accepts an explicit output destination.
- [x] The manifest identifies PlexPipe-only runtime paths separately from media library roots.
- [x] Export works when an example template is present and when it is absent.
- [x] CLI behavior and resulting manifest contents are verified using a temporary runtime root.

Resolution: Integrated on `integration/plexpipe-v0`; covered by the full CLI behavior suite.
