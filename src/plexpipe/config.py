from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

DEFAULT_RUNTIME_ROOT = Path(r"E:\.50_PlexPipe")


@dataclass(frozen=True)
class PlexConfig:
    baseurl: str
    token: str


@dataclass(frozen=True)
class RootsConfig:
    runtime_root: Path
    plex: PlexConfig
    libraries: dict[str, Path]


def runtime_root() -> Path:
    raw = os.environ.get("PLEXPIPE_RUNTIME_ROOT")
    return Path(raw) if raw else DEFAULT_RUNTIME_ROOT


def _load_dotenv(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def resolve_token(runtime: Path) -> str:
    if tok := os.environ.get("PLEX_TOKEN"):
        return tok
    env_file = _load_dotenv(runtime / "config" / "local" / "plex.env")
    if tok := env_file.get("PLEX_TOKEN"):
        return tok
    raise SystemExit(
        "Missing PLEX_TOKEN. Set env or create "
        f"{runtime / 'config' / 'local' / 'plex.env'}"
    )


def load_roots() -> RootsConfig:
    root = runtime_root()
    roots_path = root / "config" / "roots.yaml"
    if not roots_path.is_file():
        raise SystemExit(
            f"Missing {roots_path}. Copy roots.example.yaml to roots.yaml."
        )
    data = yaml.safe_load(roots_path.read_text(encoding="utf-8")) or {}
    plex = data.get("plex") or {}
    baseurl = str(plex.get("baseurl", "http://127.0.0.1:32400"))
    token = resolve_token(root)
    libs_raw = data.get("libraries") or {}
    libraries = {name: Path(str(path)) for name, path in libs_raw.items()}
    return RootsConfig(
        runtime_root=root,
        plex=PlexConfig(baseurl=baseurl, token=token),
        libraries=libraries,
    )