# Laptop spillover model

Triage: needs-triage

Type: grilling  
Status: resolved  
Blocked by: 02

## Question

How should the **Windows laptop** participate before the Linux cutover?

Choose one primary model:

- **A)** SMB share referenced as an extra Plex folder (accept offline gaps).
- **B)** Copy-only into `media/incoming` (laptop never a live Plex root).
- **C)** Defer laptop integration until Linux box.

If A, decide share path naming and whether PlexPipe monitors reachability.

## Comments

## Answer

**Model B — copy-only to `incoming`** (autonomous default aligned with prior architecture: one Plex authority on desktop, laptop not a live library root).

- Laptop files land in `E:\.50_PlexPipe\media\incoming\` via manual copy or robocopy; Plex may index `incoming` as a separate library or subfolder policy is left to Plex wiring (ticket 05).
- PlexPipe v0 does **not** monitor laptop SMB paths until a later ticket; reachability checks apply to **configured Plex library roots** on the media host only.
- Revisit SMB on the Linux media host if needed (new map effort).