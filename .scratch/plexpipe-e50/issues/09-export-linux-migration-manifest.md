# 09: Export the Linux migration manifest

Triage: ready-for-agent

**What to build:** The operator can export a machine-readable mapping from configured Windows library roots to their planned Linux destinations, while keeping PlexPipe-only runtime paths distinct from media roots.

**Blocked by:** 07: Plex inventory with safe configuration

**Status:** ready-for-agent

- [ ] The export manifest command writes the configured library roots and their Linux destinations to the default runtime export location.
- [ ] The command accepts an explicit output destination.
- [ ] The manifest identifies PlexPipe-only runtime paths separately from media library roots.
- [ ] Export works when an example template is present and when it is absent.
- [ ] CLI behavior and resulting manifest contents are verified using a temporary runtime root.
