from __future__ import annotations

import json
from pathlib import Path

import click
from plexapi.server import PlexServer

from plexpipe.config import load_roots, runtime_root


@click.group()
def main() -> None:
    """PlexPipe — inventory, path checks, migration export."""


@main.command("inventory")
def inventory_cmd() -> None:
    """List Plex library sections and filesystem locations."""
    try:
        cfg = load_roots()
        server = PlexServer(cfg.plex.baseurl, cfg.plex.token)
        sections = server.library.sections()
        for section in sections:
            locs = ", ".join(section.locations or []) or "(none)"
            click.echo(f"{section.key}\t{section.type}\t{section.title}\t{locs}")
    except SystemExit as exc:
        raise click.ClickException(str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 — translate Plex/API failures at CLI boundary
        raise click.ClickException(f"Plex inventory failed: {exc}") from exc


@main.group("paths")
def paths_group() -> None:
    """Path reachability checks."""


def _report_path_status(server: PlexServer | None, label: str, path: str) -> None:
    os_ok = Path(path).exists()
    if server is None:
        click.echo(f"{label}\t{path}\tos={os_ok}\tplex_browse=unavailable")
        return
    try:
        plex_ok = server.isBrowsable(path)
    except Exception as exc:  # noqa: BLE001 — surface Plex errors to operator
        click.echo(f"{label}\t{path}\tos={os_ok}\tplex_browse=error:{exc}")
        return
    click.echo(f"{label}\t{path}\tos={os_ok}\tplex_browse={plex_ok}")


@paths_group.command("check")
def paths_check() -> None:
    """Check configured roots and Plex library locations."""
    try:
        cfg = load_roots()
    except SystemExit as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo("## configured libraries (roots.yaml)")
    try:
        server = PlexServer(cfg.plex.baseurl, cfg.plex.token)
    except Exception as exc:  # noqa: BLE001
        for name, path in cfg.libraries.items():
            _report_path_status(None, name, str(path))
        click.echo("\n## plex library locations")
        raise click.ClickException(
            f"Plex connection failed; live library locations could not be checked: {exc}"
        ) from exc

    for name, path in cfg.libraries.items():
        _report_path_status(server, name, str(path))

    click.echo("\n## plex library locations")
    try:
        sections = server.library.sections()
    except Exception as exc:  # noqa: BLE001
        raise click.ClickException(f"Plex library sections failed: {exc}") from exc
    for section in sections:
        for loc in section.locations or []:
            _report_path_status(server, section.title, loc)


@main.group("export")
def export_group() -> None:
    """Export migration artifacts."""


@export_group.command("manifest")
@click.option(
    "--out",
    type=click.Path(path_type=Path),
    default=None,
    help="Output JSON path (default: <runtime>/export/linux-path-map.json)",
)
def export_manifest(out: Path | None) -> None:
    """Write linux-path-map.json for cutover."""
    cfg = load_roots()
    root = runtime_root()
    template_path = root / "export" / "linux-path-map.example.json"
    if template_path.is_file():
        try:
            doc = json.loads(template_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(f"Invalid migration template {template_path}: {exc}") from exc
        if not isinstance(doc, dict):
            raise click.ClickException(
                f"Invalid migration template {template_path}: expected a JSON object."
            )
        for key in ("library_roots", "plexpipe_only"):
            if key in doc and not isinstance(doc[key], dict):
                raise click.ClickException(
                    f"Invalid migration template {template_path}: '{key}' must be a JSON object."
                )
    else:
        doc = {"version": 1, "library_roots": {}, "plexpipe_only": {}}

    doc["library_roots"] = {
        name: {
            "windows": str(path),
            "linux": f"/data/media/{name}",
        }
        for name, path in cfg.libraries.items()
    }
    doc["runtime_root"] = {"windows": str(root), "linux": "/opt/plexpipe"}
    doc["media_root"] = {"windows": str(root / "media"), "linux": "/data/media"}
    doc["plexpipe_only"] = {
        name: {
            "windows": str(root / name),
            "linux": f"/opt/plexpipe/{name}",
        }
        for name in ("config", "export", "state")
    }

    dest = out or (root / "export" / "linux-path-map.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    click.echo(f"Wrote {dest}")


@main.command("scan")
@click.argument("section_key", type=int)
@click.option("--apply", is_flag=True, help="Actually trigger Plex library scan.")
@click.option("--path", default=None, help="Optional subpath for partial scan.")
def scan_cmd(section_key: int, apply: bool, path: str | None) -> None:
    """Trigger library scan (dry-run unless --apply)."""
    if not apply:
        click.echo("Dry run. Pass --apply to scan.")
        return
    try:
        cfg = load_roots()
    except SystemExit as exc:
        raise click.ClickException(str(exc)) from exc
    try:
        server = PlexServer(cfg.plex.baseurl, cfg.plex.token)
        section = server.library.sectionByID(section_key)
        if path:
            section.update(path=path)
            click.echo(f"Partial scan started: {section.title} path={path}")
        else:
            section.update()
            click.echo(f"Scan started: {section.title}")
    except Exception as exc:  # noqa: BLE001 — keep Plex failures actionable at the CLI boundary
        raise click.ClickException(f"Plex scan failed for section {section_key}: {exc}") from exc
