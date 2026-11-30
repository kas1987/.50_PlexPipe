# Plex API: inventory and scan surface

Triage: needs-triage

Type: research  
Status: resolved  
Blocked by:

## Question

What can Plex’s API (and common clients like python-plexapi) do **without Plex Pass**, for v0 features?

- List libraries and filesystem locations per section.
- Detect offline/unreachable paths.
- Trigger partial vs full library scans.
- Auth model (token, server URL) suitable for a local daemon.

Summarize limits and recommended client library.

## Comments

## Answer

### Plex Pass vs v0 surface

- **No Plex Pass required** for library inventory, scan/refresh, or local authenticated API calls; these are core PMS features, not subscriber-only. ([Plex URL commands – scanning](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/), [Scan vs refresh](https://support.plex.tv/articles/200289306-scanning-vs-refreshing-a-library/))
- **Plex Pass gates other APIs** (e.g. [webhooks](https://support.plex.tv/articles/115002267687-webhooks/)); python-plexapi exposes pass-related capabilities via `PlexServer.ownerFeatures` (e.g. `webhooks`, `sync`, `dvr`) — not needed for v0. ([python-plexapi `PlexServer`](https://python-plexapi.readthedocs.io/en/latest/modules/server.html))
- **Free Plex account + server owner token** is enough; Pass is unrelated to running a local PMS or calling its API.

### List libraries and filesystem locations

- **REST:** `GET /library/sections` returns each library (`Directory`) with nested `Location` elements (`id`, `path`). ([URL commands – listing libraries](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/), [OpenAPI list sections](https://plexapi.dev/api-reference/library/list-library-sections))
- **REST (per section):** `GET /library/sections/{sectionId}/location` lists folder paths for that section. ([PMS API reference summary](https://github.com/Breezyslasher/Vita_plex/blob/main/plex_api_reference.txt))
- **python-plexapi:** `PlexServer(url, token)` → `plex.library.sections()` / `sectionByID()`; each `LibrarySection` exposes `key`, `title`, `type`, `locations` (list of paths), `refreshing` (scan in progress). ([library module](https://python-plexapi.readthedocs.io/en/latest/modules/library.html))
- **Mutations (owner):** `addLocations` / `removeLocations` edit configured paths; `addLocations` rejects paths the server cannot browse (`isBrowsable`). ([library source](https://python-plexapi.readthedocs.io/en/latest/_modules/plexapi/library.html))
- **Optional filesystem view:** `PlexServer.browse(path)` / `walk(path)` use PMS `/services/browse` (server-side FS view, not a library index). ([browse PR / server API](https://github.com/pkkid/python-plexapi/pull/601))

### Detect offline / unreachable paths

- **No first-class “location offline” field** on `Location` in `/library/sections`; paths are whatever was configured, not live mount status.
- **Location-level probe (owner token):** `PlexServer.isBrowsable(path)` and `browse(path)` ask PMS whether a path is reachable — useful for “is this library root mounted?” without scanning items. ([server module](https://python-plexapi.readthedocs.io/en/latest/modules/server.html))
- **Item-level unavailable media:** `GET /library/metadata/{id}?checkFiles=1` populates `Part` attributes `exists` / `accessible` (same signal as Web UI “unavailable”). ([forum: checkFiles](https://forums.plex.tv/t/checking-media-availability/143422), [MediaPart docs](https://python-plexapi.readthedocs.io/en/latest/_modules/plexapi/media.html))
- **python-plexapi:** reload/fetch items with `checkFiles=True`; inspect `media[].parts[].exists` / `.accessible`. Per-section `.all()` can be heavy on large libraries — batch metadata IDs where possible. ([issue #385](https://github.com/pushingkarmaorg/python-plexapi/issues/385))
- **UX note:** “Unavailable” often means missing/moved files, not only offline roots. ([Plex support](https://support.plex.tv/articles/201806463-why-does-plex-media-server-say-my-content-is-unavailable/))
- **PlexPipe implication:** v0 can combine **configured `locations`** + **`isBrowsable` per root** for spillover/migration manifests; optional deeper checks via `checkFiles` sampling.

### Trigger partial vs full scans

- **Standard scan (new/changed files):** `GET` or `POST` `/library/sections/{sectionKey}/refresh` with owner `X-Plex-Token` — same as “Scan Library Files”. ([URL commands](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/), [OpenAPI refresh](https://plexapi.dev/api-reference/library/refresh-a-library-section), [PMS docs](https://developer.plex.tv/pms/#tag/Library/operation/libraryPostSectionsRefresh))
- **Full metadata refresh:** same endpoint with `force=1` (“Refresh All Metadata”). ([URL commands](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/))
- **Partial path scan (PMS ≥ 1.20.0.3125):** `.../refresh?path={URL-encoded-subpath}` under a configured library location. ([URL commands](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/), [Plexopedia partial scan](https://www.plexopedia.com/plex-media-server/api/library/scan-partial/))
- **python-plexapi:** `LibrarySection.update()` → section refresh; `LibrarySection.update(path=...)` → partial; `LibrarySection.refresh()` → `force=1`. `LibrarySection.refreshing` / `Library.refreshing` for in-progress state. ([library source `update`/`refresh`](https://github.com/pkkid/python-plexapi/blob/master/plexapi/library.py))
- **Authz:** only the **server owner** (or equivalent admin token) can mutate server state; shared/managed users cannot trigger scans. ([forum](https://forums.plex.tv/t/allow-library-scan-for-other-users/290707))
- **Returns immediately;** scan runs asynchronously on PMS (poll `refreshing` or activity/logs if needed).

### Local daemon auth (token, URL)

- **Base URL:** `http://127.0.0.1:32400` (or LAN IP); HTTPS if configured. Token on every request as `X-Plex-Token` query param or header. ([PMS auth](https://developer.plex.tv/pms/), [finding a token](https://support.plex.tv/articles/204059436-finding-an-authentication-token-x-plex-token/))
- **Token sources:** (1) owner token from Plex Web “View XML” / browser network (`X-Plex-Token`); (2) long-lived token via [third-party auth flow](https://forums.plex.tv/c/dev/api/5) for tools; (3) co-located daemon may read server prefs — treat as secret. ([config `server_token`](https://python-plexapi.readthedocs.io/en/latest/configuration.html))
- **python-plexapi daemon pattern:** `PlexServer(baseurl, token)` or env/config `PLEXAPI__AUTH__SERVER_BASEURL` / `SERVER_TOKEN`; optional `MyPlexAccount()` only for discovery, not required for local URL+token. ([configuration](https://python-plexapi.readthedocs.io/en/latest/configuration.html))
- **Signed-in server:** unauthenticated local calls are rejected when the server is claimed — token is mandatory for automation.

### Recommended client for v0

- **`python-plexapi`** — thin wrapper over the same PMS endpoints PlexPipe needs; stable helpers for sections, `locations`, `update(path=...)`, `isBrowsable`/`browse`, and `checkFiles` via item reload. Alternatives: raw `curl`/httpx with [URL commands](https://support.plex.tv/articles/201638786-plex-media-server-url-commands/) or [plexapi.dev OpenAPI](https://plexapi.dev/) if minimizing dependencies.

### Out of scope / gaps for v0

- Native **webhooks** for change notification → **Plex Pass**; v0 should poll, filesystem watch, or explicit scan triggers instead. ([webhooks](https://support.plex.tv/articles/115002267687-webhooks/))
- OpenAPI documents `force` on refresh; **`path` remains documented mainly in support articles** — legacy `GET` refresh still works but POST is the forward-looking method. ([forum API clarification](https://forums.plex.tv/t/api-library-refresh-clarification/932118))