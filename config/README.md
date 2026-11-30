# PlexPipe config

1. Copy `roots.example.yaml` → `roots.yaml` (gitignored).
2. Create `local/plex.env`:

```env
PLEX_TOKEN=your_token_here
```

3. Optional: set `PLEXPIPE_RUNTIME_ROOT` if not using `E:\.50_PlexPipe`.

Token: Plex Web → library item → **Get Info** → **View XML** → `X-Plex-Token` in the URL, or equivalent from Plex account settings.