<img src="assets/icon.svg" width="64" height="64" alt="">

# PlexPipe

Created in [T3 Code](https://t3.codes).

**Runtime root (Windows):** `E:\.50_PlexPipe` — [kas1987/.50_PlexPipe](https://github.com/kas1987/.50_PlexPipe).

**Agent setup:** [AGENTS.md](AGENTS.md) · **Wayfinder:** [.scratch/plexpipe-e50/map.md](.scratch/plexpipe-e50/map.md)

### Dev install

```powershell
cd C:\Users\kas41\.t3\projects\plexpipe
python -m venv .venv
.\.venv\Scripts\pip install -e .
plexpipe --help
```

Configure `E:\.50_PlexPipe\config\roots.yaml` with the canonical roots
`media\movies`, `media\tv`, and `media\incoming`; store the Plex token in
`config\local\plex.env` or set `PLEX_TOKEN`. Setup preserves an existing
`roots.yaml`. Plex libraries must already be wired to those roots: PlexPipe
setup and the CLI do not create or modify libraries.
