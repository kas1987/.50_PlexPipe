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

Configure `E:\.50_PlexPipe\config\roots.yaml` and `config\local\plex.env` first (see runtime repo `config/README.md`).
