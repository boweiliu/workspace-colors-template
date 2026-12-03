from pathlib import Path
from unittest.mock import Mock

from workspace_colors.app import ORIGINAL, create_app


def test_fresh_workspace_can_apply_a_color_and_restore_the_default_palette(
    tmp_path: Path,
):
    active = "standard"

    def studio(base, path, body=None):
        nonlocal active
        if path == "/api/themes/default":
            requested = body["theme"]
            assert (tmp_path / "themes" / requested / "theme.toml").is_file()
            active = requested
        return {
            "default": active,
            "themes": [
                {"id": active, "name": active},
            ],
        }

    client = create_app(tmp_path, shell=studio).test_client()
    assert client.get("/api/colors").json["theme"] == "standard"
    assert not (tmp_path / "themes").exists()
    headers = {"X-Workspace-Colors": "confirm"}

    applied = client.post("/api/colors", json={"color": "#AD31E5"}, headers=headers)
    assert applied.status_code == 200
    assert applied.json["color"] == "#ad31e5"
    assert active == "workspace-colors"
    generated = tmp_path / "themes" / "workspace-colors" / "tokens.css"
    assert "--theme-taskbar-bottom: #ad31e5;" in generated.read_text()
    original = tmp_path / "themes" / ORIGINAL / "tokens.css"
    assert "--c-accent: #4a67b8;" in original.read_text()
    original.write_text(original.read_text() + "\n/* Local edit */\n")

    restored = client.post("/api/colors", json={"color": "#4a67b8"}, headers=headers)
    assert restored.status_code == 200
    assert active == ORIGINAL
    assert original.read_text().endswith("/* Local edit */\n")


def test_a_guest_or_invalid_color_cannot_change_theme_files(tmp_path: Path):
    shell = Mock()
    client = create_app(tmp_path, shell=shell).test_client()
    headers = {"X-Workspace-Colors": "confirm"}
    guest = client.post(
        "/api/colors",
        json={"color": "#123456"},
        headers={**headers, "X-Imbue-Identity": '{"owner":false}'},
    )
    invalid = client.post(
        "/api/colors", json={"color": "url(example)"}, headers=headers
    )
    assert guest.status_code == 403
    assert invalid.status_code == 400
    assert not (tmp_path / "themes").exists()
    shell.assert_not_called()
