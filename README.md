<img src="assets/icon.svg" width="64" height="64" alt="">

# PlexPipe

One repository for the PlexPipe CLI, specs, and the Windows runtime tree.

**Local checkout and runtime root:** `E:\.50_PlexPipe`  
**Remote:** [kas1987/.50_PlexPipe](https://github.com/kas1987/.50_PlexPipe)

Media files under `media/` stay on disk and are not committed. Plex remains the media server.

**Agent setup:** [AGENTS.md](AGENTS.md) · **Wayfinder:** [.scratch/plexpipe-e50/map.md](.scratch/plexpipe-e50/map.md)

## Layout

| Path | Role |
|------|------|
| `src/plexpipe` | CLI |
| `.scratch/plexpipe-e50` | Spec and wayfinder tickets |
| `media/movies` | Plex movie library root |
| `media/tv` | Plex TV library root |
| `media/incoming` | Manual / laptop spillover staging |
| `config/` | Configuration templates (`roots.example.yaml`) |
| `config/local/` | Secrets (Plex token) — gitignored |
| `export/` | Migration manifests for Linux cutover |
| `state/` | Runtime state written by PlexPipe — gitignored |

## Dev install

```powershell
cd E:\.50_PlexPipe
python -m venv .venv
.\.venv\Scripts\pip install -e .
plexpipe --help
```

Copy `config/roots.example.yaml` → `config/roots.yaml` and store the token in `config/local/plex.env` or set `PLEX_TOKEN`. Setup preserves an existing `roots.yaml`. Plex libraries must already be wired to `media\movies`, `media\tv`, and `media\incoming`. Setup and the CLI do not create or modify libraries.

## Linux migration (target)

| Windows | Linux (planned) |
|---------|-----------------|
| `E:\.50_PlexPipe\media` | `/data/media` |
| `E:\.50_PlexPipe\config` | `/opt/plexpipe/config` |
| `E:\.50_PlexPipe\export` | `/opt/plexpipe/export` |
