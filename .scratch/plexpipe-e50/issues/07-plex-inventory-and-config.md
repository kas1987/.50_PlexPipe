# 07: Plex inventory with safe configuration

Triage: ready-for-agent

**What to build:** The operator can configure PlexPipe and inspect the live Plex library sections, types, and locations from the CLI, with actionable results when configuration or the Plex API is unavailable.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] The CLI loads the runtime root from the default or an environment override and reads configured library roots and Plex connection settings.
- [x] The Plex token is resolved from the environment before the local token file, and is never required in tracked configuration.
- [x] Missing roots configuration or credentials produces a clear CLI error.
- [x] The inventory command reports each live section's identifier, type, title, and locations; empty locations are represented clearly.
- [x] Plex API failures are surfaced as actionable CLI errors.
- [x] CLI behavior is covered using temporary runtime configuration and a stub Plex server.

Resolution: Integrated on `integration/plexpipe-v0`; covered by the full CLI behavior suite.
