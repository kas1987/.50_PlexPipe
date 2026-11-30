"""Create or update Plex libraries for E:\\.50_PlexPipe media roots (owner token required)."""

from __future__ import annotations

import sys

from plexapi.exceptions import BadRequest
from plexapi.server import PlexServer

from plexpipe.config import load_roots

LIBRARY_SPECS = (
    ("movies", "movie", "PlexPipe Movies", "com.plexapp.agents.themoviedb", "Plex Movie Scanner"),
    ("tv", "show", "PlexPipe TV", "com.plexapp.agents.thetvdb", "Plex TV Scanner"),
    ("incoming", "movie", "PlexPipe Incoming", "com.plexapp.agents.themoviedb", "Plex Movie Scanner"),
)


def ensure_section(
    server: PlexServer,
    path_key: str,
    lib_type: str,
    title: str,
    folder: str,
    agent: str,
    scanner: str,
) -> None:
    folder_norm = folder.replace("/", "\\").rstrip("\\")
    for section in server.library.sections():
        locs = [loc.replace("/", "\\").rstrip("\\") for loc in (section.locations or [])]
        if folder_norm.lower() in {loc.lower() for loc in locs}:
            print(f"OK  {section.title} already uses {folder}")
            return
        if section.title == title:
            section.addLocations(folder)
            print(f"ADD {title} location {folder}")
            return
    server.library.add(
        name=title,
        type=lib_type,
        agent=agent,
        scanner=scanner,
        location=folder,
        language="en",
    )
    print(f"NEW {title} @ {folder}")


def main() -> int:
    cfg = load_roots()
    server = PlexServer(cfg.plex.baseurl, cfg.plex.token)
    for key, lib_type, title, agent, scanner in LIBRARY_SPECS:
        folder = str(cfg.libraries.get(key) or cfg.runtime_root / "media" / key)
        if not folder:
            print(f"skip {key}: no path", file=sys.stderr)
            continue
        try:
            ensure_section(server, key, lib_type, title, folder, agent, scanner)
        except BadRequest as exc:
            print(f"FAIL {title}: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())