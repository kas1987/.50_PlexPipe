from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from plexpipe import cli


def configure_runtime(tmp_path: Path, monkeypatch, *, token: str = "secret") -> Path:
    runtime = tmp_path / "runtime"
    config_dir = runtime / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "roots.yaml").write_text(
        yaml.safe_dump(
            {
                "plex": {"baseurl": "http://plex.test:32400"},
                "libraries": {
                    name: str(runtime / "media" / name)
                    for name in ("movies", "tv", "incoming")
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("PLEXPIPE_RUNTIME_ROOT", str(runtime))
    monkeypatch.setenv("PLEX_TOKEN", token)
    return runtime


def test_inventory_lists_live_sections_and_empty_locations(tmp_path, monkeypatch):
    configure_runtime(tmp_path, monkeypatch)

    class Section:
        def __init__(self, key, kind, title, locations):
            self.key = key
            self.type = kind
            self.title = title
            self.locations = locations

    class Library:
        def sections(self):
            return [
                Section(1, "movie", "Movies", [r"E:\Media\Movies"]),
                Section(2, "show", "TV", []),
            ]

    class Server:
        library = Library()

    def connect(baseurl, token):
        assert baseurl == "http://plex.test:32400"
        assert token == "secret"
        return Server()

    monkeypatch.setattr(cli, "PlexServer", connect)
    result = CliRunner().invoke(cli.main, ["inventory"])

    assert result.exit_code == 0
    assert "1\tmovie\tMovies\tE:\\Media\\Movies" in result.output
    assert "2\tshow\tTV\t(none)" in result.output


def test_inventory_reports_plex_connection_failure_actionably(tmp_path, monkeypatch):
    configure_runtime(tmp_path, monkeypatch)

    def connect(*_args):
        raise RuntimeError("server unavailable")

    monkeypatch.setattr(cli, "PlexServer", connect)
    result = CliRunner().invoke(cli.main, ["inventory"])

    assert result.exit_code != 0
    assert "Plex inventory failed" in result.output
    assert "server unavailable" in result.output


def test_inventory_reports_missing_roots_config_and_credentials(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    monkeypatch.setenv("PLEXPIPE_RUNTIME_ROOT", str(runtime))
    monkeypatch.delenv("PLEX_TOKEN", raising=False)
    result = CliRunner().invoke(cli.main, ["inventory"])
    assert result.exit_code != 0
    assert "Missing" in result.output and "roots.yaml" in result.output

    roots = runtime / "config" / "roots.yaml"
    roots.parent.mkdir(parents=True)
    roots.write_text(yaml.safe_dump({"libraries": {
        name: str(runtime / "media" / name) for name in ("movies", "tv", "incoming")
    }}), encoding="utf-8")
    result = CliRunner().invoke(cli.main, ["inventory"])
    assert result.exit_code != 0
    assert "Missing PLEX_TOKEN" in result.output

    monkeypatch.setenv("PLEX_TOKEN", "secret")
    roots.write_text("libraries: {}\n", encoding="utf-8")
    monkeypatch.setattr(cli, "PlexServer", lambda *_args: pytest.fail("Plex should not be contacted"))
    result = CliRunner().invoke(cli.main, ["inventory"])
    assert result.exit_code != 0
    assert "No library roots configured" in result.output


def test_token_environment_takes_precedence_over_local_token_file(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch, token="environment-token")
    local = runtime / "config" / "local"
    local.mkdir()
    (local / "plex.env").write_text("PLEX_TOKEN=local-token\n", encoding="utf-8")

    class Library:
        def sections(self):
            return []

    class Server:
        library = Library()

    observed = []
    monkeypatch.setattr(cli, "PlexServer", lambda base, token: observed.append(token) or Server())
    result = CliRunner().invoke(cli.main, ["inventory"])

    assert result.exit_code == 0
    assert observed == ["environment-token"]


def test_manifest_exports_default_linux_mapping_without_template(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch)
    result = CliRunner().invoke(cli.main, ["export", "manifest"])

    assert result.exit_code == 0, result.output
    manifest_path = runtime / "export" / "linux-path-map.json"
    assert manifest_path.is_file()
    manifest = __import__("json").loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["library_roots"] == {
        name: {"windows": str(runtime / "media" / name), "linux": f"/data/media/{name}"}
        for name in ("movies", "tv", "incoming")
    }
    assert manifest["runtime_root"] == {
        "windows": str(runtime), "linux": "/opt/plexpipe"
    }
    assert manifest["media_root"] == {
        "windows": str(runtime / "media"), "linux": "/data/media"
    }
    assert manifest["plexpipe_only"] == {
        name: {"windows": str(runtime / name), "linux": f"/opt/plexpipe/{name}"}
        for name in ("config", "export", "state")
    }


def test_manifest_uses_explicit_output_and_preserves_template_fields(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch)
    export_dir = runtime / "export"
    export_dir.mkdir()
    (export_dir / "linux-path-map.example.json").write_text(
        '{"version": 7, "operator_note": "keep me"}\n', encoding="utf-8"
    )
    destination = tmp_path / "archive" / "migration.json"

    result = CliRunner().invoke(cli.main, ["export", "manifest", "--out", str(destination)])

    assert result.exit_code == 0, result.output
    assert destination.is_file()
    manifest = __import__("json").loads(destination.read_text(encoding="utf-8"))
    assert manifest["version"] == 7
    assert manifest["operator_note"] == "keep me"
    assert manifest["plexpipe_only"]["config"]["linux"] == "/opt/plexpipe/config"
    assert not (export_dir / "linux-path-map.json").exists()

def test_paths_check_reports_configured_and_live_reachability(tmp_path, monkeypatch):
    configured = configure_runtime(tmp_path, monkeypatch)
    existing = configured / "media" / "movies"
    existing.mkdir(parents=True)
    missing = configured / "media" / "tv"

    class Section:
        title = "Movies"
        locations = [str(existing), str(missing)]

    class Library:
        def sections(self):
            return [Section()]

    class Server:
        library = Library()

        def isBrowsable(self, path):
            if path == str(missing):
                return False
            return True

    monkeypatch.setattr(cli, "PlexServer", lambda *_args: Server())
    result = CliRunner().invoke(cli.main, ["paths", "check"])

    assert result.exit_code == 0
    assert "## configured libraries (roots.yaml)" in result.output
    assert f"movies\t{existing}\tos=True\tplex_browse=True" in result.output
    assert "## plex library locations" in result.output
    assert f"Movies\t{existing}\tos=True\tplex_browse=True" in result.output
    assert f"Movies\t{missing}\tos=False\tplex_browse=False" in result.output


def test_paths_check_distinguishes_browse_failures_and_exceptions(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch)
    missing = tmp_path / "Movies"
    configured = runtime
    (runtime / "config" / "roots.yaml").write_text(yaml.safe_dump({"libraries": {
        name: str(configured / "media" / name) for name in ("movies", "tv", "incoming")
    }}), encoding="utf-8")

    class Section:
        title = "Movies"
        locations = ["Z:/Unavailable"]

    class Library:
        def sections(self):
            return [Section()]

    class Server:
        library = Library()

        def isBrowsable(self, path):
            if path == str(configured / "media" / "movies"):
                raise RuntimeError("Plex cannot browse configured root")
            if path == str(missing):
                return False
            raise RuntimeError("Plex cannot browse location")

    monkeypatch.setattr(cli, "PlexServer", lambda *_args: Server())
    result = CliRunner().invoke(cli.main, ["paths", "check"])

    assert result.exit_code == 0
    assert f"movies\t{configured / 'media' / 'movies'}\tos=False\tplex_browse=error:Plex cannot browse configured root" in result.output
    assert "Movies\tZ:/Unavailable\tos=False\tplex_browse=error:Plex cannot browse location" in result.output


@pytest.mark.parametrize("failure", ["config", "connection", "sections"])
def test_paths_check_reports_actionable_top_level_errors_and_keeps_reachability(
    tmp_path, monkeypatch, failure
):
    configure_runtime(tmp_path, monkeypatch)

    class Server:
        class Library:
            def sections(self):
                if failure == "sections":
                    raise RuntimeError("sections unavailable")
                return []

        library = Library()

        def isBrowsable(self, path):
            return False

    if failure == "config":
        (tmp_path / "runtime" / "config" / "roots.yaml").write_text("bad: [", encoding="utf-8")
    elif failure == "connection":
        monkeypatch.setattr(cli, "PlexServer", lambda *_args: (_ for _ in ()).throw(RuntimeError("connection refused")))
    else:
        monkeypatch.setattr(cli, "PlexServer", lambda *_args: Server())

    result = CliRunner().invoke(cli.main, ["paths", "check"])
    assert result.exit_code != 0
    expected = {"config": "Could not read", "connection": "Plex connection failed", "sections": "Plex library sections failed"}[failure]
    assert expected in result.output
    if failure == "sections":
        assert "movies\t" in result.output and "plex_browse=False" in result.output


@pytest.mark.parametrize("template", ["{", "[]", "null", '"string"', '{"library_roots": []}'])
def test_manifest_rejects_invalid_template_as_actionable_error(tmp_path, monkeypatch, template):
    runtime = configure_runtime(tmp_path, monkeypatch)
    export_dir = runtime / "export"
    export_dir.mkdir()
    (export_dir / "linux-path-map.example.json").write_text(template, encoding="utf-8")

    result = CliRunner().invoke(cli.main, ["export", "manifest"])

    assert result.exit_code != 0
    assert "Invalid migration template" in result.output


def test_roots_config_must_use_canonical_media_directories(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch)
    roots = runtime / "config" / "roots.yaml"
    roots.write_text(
        yaml.safe_dump({"libraries": {
            "movies": str(runtime / "media" / "other"),
            "tv": str(runtime / "media" / "tv"),
            "incoming": str(runtime / "media" / "incoming"),
        }}), encoding="utf-8"
    )

    result = CliRunner().invoke(cli.main, ["inventory"])

    assert result.exit_code != 0
    assert "movies" in result.output and str(runtime / "media" / "movies") in result.output


def test_paths_check_config_error_is_actionable(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    (runtime / "config").mkdir(parents=True)
    (runtime / "config" / "roots.yaml").write_text("broken: [", encoding="utf-8")
    monkeypatch.setenv("PLEXPIPE_RUNTIME_ROOT", str(runtime))

    result = CliRunner().invoke(cli.main, ["paths", "check"])

    assert result.exit_code != 0
    assert "Could not read" in result.output


def test_setup_script_preserves_roots_and_does_not_wire_libraries():
    setup = (Path(__file__).parents[1] / "scripts" / "setup-e50.ps1").read_text(encoding="utf-8")
    assert "-Force" not in setup
    assert "wire_plex_libraries.py" not in setup


def test_local_issues_have_triage_metadata_and_preserve_status():
    issue_dir = Path(__file__).parents[1] / ".scratch" / "plexpipe-e50" / "issues"
    for issue in issue_dir.glob("*.md"):
        content = issue.read_text(encoding="utf-8")
        assert content.startswith("# ") and "Status:" in content
        assert "\nTriage: " in content



def test_inventory_uses_local_token_when_environment_is_unset(tmp_path, monkeypatch):
    runtime = configure_runtime(tmp_path, monkeypatch)
    monkeypatch.delenv("PLEX_TOKEN")
    local = runtime / "config" / "local"
    local.mkdir()
    (local / "plex.env").write_text("PLEX_TOKEN=local-token\n", encoding="utf-8")

    class Library:
        def sections(self):
            return []

    class Server:
        library = Library()

    observed = []
    monkeypatch.setattr(cli, "PlexServer", lambda base, token: observed.append(token) or Server())
    result = CliRunner().invoke(cli.main, ["inventory"])

    assert result.exit_code == 0
    assert observed == ["local-token"]


def test_scan_without_apply_is_a_dry_run_and_does_not_contact_plex(tmp_path, monkeypatch):
    configure_runtime(tmp_path, monkeypatch)
    monkeypatch.setattr(
        cli,
        "PlexServer",
        lambda *_args: pytest.fail("dry-run must not contact Plex"),
    )

    result = CliRunner().invoke(cli.main, ["scan", "7"])

    assert result.exit_code == 0
    assert "Dry run" in result.output
    assert "Pass --apply" in result.output


def test_scan_with_apply_starts_full_scan_for_selected_section(tmp_path, monkeypatch):
    configure_runtime(tmp_path, monkeypatch)
    updates = []

    class Section:
        title = "Movies"

        def update(self, **kwargs):
            updates.append(kwargs)

    class Library:
        def sectionByID(self, section_key):
            assert section_key == 7
            return Section()

    class Server:
        library = Library()

    monkeypatch.setattr(cli, "PlexServer", lambda *_args: Server())
    result = CliRunner().invoke(cli.main, ["scan", "7", "--apply"])

    assert result.exit_code == 0
    assert updates == [{}]
    assert "Scan started: Movies" in result.output


def test_scan_with_apply_passes_subpath_for_partial_scan(tmp_path, monkeypatch):
    configure_runtime(tmp_path, monkeypatch)
    updates = []

    class Section:
        title = "Movies"

        def update(self, **kwargs):
            updates.append(kwargs)

    class Library:
        def sectionByID(self, section_key):
            assert section_key == 7
            return Section()

    class Server:
        library = Library()

    monkeypatch.setattr(cli, "PlexServer", lambda *_args: Server())
    result = CliRunner().invoke(
        cli.main, ["scan", "7", "--apply", "--path", r"E:\\Media\\Movies\\2024"]
    )

    assert result.exit_code == 0
    assert updates == [{"path": r"E:\\Media\\Movies\\2024"}]
    assert "Partial scan started: Movies" in result.output
