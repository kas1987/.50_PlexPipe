# PlexPipe runtime root (E:)

Canonical on-disk home for PlexPipe **media paths**, **config templates**, and **migration exports**.

| Repo | Role |
|------|------|
| [kas1987/plexpipe](https://github.com/kas1987/plexpipe) | Application source, specs, wayfinder map (`.scratch/`) |
| [kas1987/.50_PlexPipe](https://github.com/kas1987/.50_PlexPipe) | This tree — paths, examples, exports (no media blobs) |

## Layout

| Path | Role |
|------|------|
| `media/movies` | Plex movie library root |
| `media/tv` | Plex TV library root |
| `media/incoming` | Manual / laptop spillover staging |
| `config/` | PlexPipe configuration (`roots.yaml`, examples) |
| `config/local/` | Secrets (Plex token) — gitignored |
| `export/` | Migration manifests for Linux cutover |
| `state/` | Runtime state written by PlexPipe — gitignored |

## Config

Copy `config/roots.example.yaml` → `config/roots.yaml` and store the token in `config/local/plex.env`.

## Wayfinder

Planning tickets live in the **plexpipe** repo: `.scratch/plexpipe-e50/map.md`.

## Linux migration (target)

| Windows | Linux (planned) |
|---------|-----------------|
| `E:\.50_PlexPipe\media` | `/data/media` |
| `E:\.50_PlexPipe\config` | `/opt/plexpipe/config` |
| `E:\.50_PlexPipe\export` | `/opt/plexpipe/export` |