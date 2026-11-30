# 07: Plex inventory with safe configuration

Triage: ready-for-agent

**What to build:** The operator can configure PlexPipe and inspect the live Plex library sections, types, and locations from the CLI, with actionable results when configuration or the Plex API is unavailable.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] The CLI loads the runtime root from the default or an environment override and reads configured library roots and Plex connection settings.
- [ ] The Plex token is resolved from the environment before the local token file, and is never required in tracked configuration.
- [ ] Missing roots configuration or credentials produces a clear CLI error.
- [ ] The inventory command reports each live section's identifier, type, title, and locations; empty locations are represented clearly.
- [ ] Plex API failures are surfaced as actionable CLI errors.
- [ ] CLI behavior is covered using temporary runtime configuration and a stub Plex server.
