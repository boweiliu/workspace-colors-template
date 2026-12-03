"""A color picker backed by the local Studio theme catalog."""

import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from threading import Lock
from urllib.request import Request, urlopen

from flask import Flask, jsonify, request
from werkzeug.serving import run_simple

ORIGINAL = "periwinkle-indigo"
CUSTOM = "workspace-colors"
ORIGINAL_ACCENT = "#4a67b8"
COLOR = re.compile(r"#[0-9a-f]{6}", re.IGNORECASE)
DESCRIPTION = "Preview and apply accent colors to the workspace."
MANIFEST = """contract = 1
id = "workspace-colors"
name = "Workspace Colors"
description = "The accent selected in Workspace Colors."
base = "periwinkle-indigo"

[styles]
files = ["tokens.css", "parts.css"]
"""
PARTS = "::selection { background: var(--theme-custom-selection); }\n"
ORIGINAL_FILES = Path(__file__).with_name("periwinkle")


def studio_request(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=5) as response:
        return json.load(response)


def rgb(accent):
    return tuple(int(accent[i : i + 2], 16) for i in (1, 3, 5))


def mix(channels, weight, background=255):
    return "#" + "".join(
        f"{round(channel * weight + background * (1 - weight)):02x}"
        for channel in channels
    )


def readable(accent):
    # Leave contrast headroom for the lightly tinted workspace surfaces.
    def linear(channel):
        v = channel / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    for percent in range(100, -1, -1):
        candidate = mix(rgb(accent), percent / 100, 0)
        luminance = sum(
            linear(c) * w for c, w in zip(rgb(candidate), (0.2126, 0.7152, 0.0722))
        )
        if 1.05 / (luminance + 0.05) >= 5:
            return candidate


def theme_tokens(accent):
    channels = rgb(accent)
    ink = readable(accent)
    tokens = {
        "--theme-picked-accent": accent,
        "--c-accent": ink,
        "--c-accent-hover": mix(rgb(ink), 0.82, 0),
        "--c-accent-light": mix(channels, 0.10),
        "--c-bg": mix(channels, 0.05),
        "--c-bg-chat": mix(channels, 0.04),
        "--c-bg-sidebar": mix(channels, 0.08),
        "--c-bg-composer": mix(channels, 0.02),
        "--c-bg-code": mix(channels, 0.08),
        "--c-surface": mix(channels, 0.02),
        "--c-surface-secondary": mix(channels, 0.08),
        "--c-bg-user-bubble": f"rgb({' '.join(map(str, channels))} / 0.12)",
        "--c-border": mix(channels, 0.16),
        "--c-border-faint": mix(channels, 0.10),
        "--c-border-strong": mix(channels, 0.30),
        "--desk-taskbar-surface": mix(channels, 0.06),
        "--theme-window-border-focused": mix(channels, 0.63),
        "--theme-window-border-unfocused": mix(channels, 0.23),
        "--theme-taskbar-top": mix(channels, 0.26),
        "--theme-taskbar-bottom": accent,
        "--theme-custom-selection": f"rgb({' '.join(map(str, channels))} / 0.22)",
    }
    return (
        ":root {\n"
        + "".join(f"  {key}: {value};\n" for key, value in tokens.items())
        + "}\n"
    )


def install_tokens(folder, text):
    # Stage beside the catalog, on the same filesystem, so it only sees complete files.
    with tempfile.TemporaryDirectory(
        prefix=".workspace-colors-", dir=folder.parent.parent
    ) as tmp:
        stage = Path(tmp)
        (stage / "tokens.css").write_text(text)
        if folder.is_dir():
            os.replace(stage / "tokens.css", folder / "tokens.css")
        else:
            theme = stage / "theme"
            theme.mkdir()
            (theme / "theme.toml").write_text(MANIFEST)
            (theme / "parts.css").write_text(PARTS)
            os.replace(stage / "tokens.css", theme / "tokens.css")
            os.replace(theme, folder)


def install_original(folder):
    """Make the original palette available on first use, leaving existing themes alone."""
    if folder.exists():
        return
    folder.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=".workspace-colors-", dir=folder.parent.parent
    ) as tmp:
        stage = Path(tmp) / "theme"
        shutil.copytree(ORIGINAL_FILES, stage)
        try:
            os.rename(stage, folder)
        except FileExistsError:
            # Another installer may have created the same theme while we staged ours.
            if not folder.is_dir():
                raise


def create_app(root, studio_base="http://127.0.0.1:8000", shell=studio_request):
    app = Flask(__name__, static_folder="static")
    app.config["MAX_CONTENT_LENGTH"] = 1024
    folder = Path(root) / "themes" / CUSTOM
    lock = Lock()

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; "
            "base-uri 'none'; form-action 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def page():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    def current():
        catalog = shell(studio_base, "/api/themes")
        selected = catalog["default"] or "standard"
        theme = next((row for row in catalog["themes"] if row["id"] == selected), None)
        value = ORIGINAL_ACCENT if selected == ORIGINAL else None
        if selected == CUSTOM:
            tokens = (folder / "tokens.css").read_text()
            match = re.search(r"--theme-picked-accent: (#[0-9a-f]{6});", tokens)
            value = match[1] if match else None
        return {
            "theme": selected,
            "name": theme["name"] if theme else selected,
            "color": value,
        }

    @app.get("/api/colors")
    def get_color():
        try:
            with lock:
                return current()
        except (OSError, ValueError, KeyError):
            return {"error": "Could not read the workspace’s current color."}, 503

    @app.post("/api/colors")
    def apply_color():
        # Studio stamps its authenticated identity on both desktop and shared traffic.
        # No header is valid for a direct loopback call, where the workspace already trusts its caller.
        try:
            identity = json.loads(
                request.headers.get("X-Imbue-Identity", '{"owner":true}')
            )
        except ValueError:
            identity = None
        if not isinstance(identity, dict) or identity.get("owner") is not True:
            return {"error": "Only the workspace owner can apply colors."}, 403
        # A cross-origin page cannot set the custom header, and this app does not grant CORS.
        if request.headers.get(
            "X-Workspace-Colors"
        ) != "confirm" or request.headers.get("Sec-Fetch-Site") not in (
            None,
            "same-origin",
        ):
            return {"error": "Apply the color from Workspace Colors."}, 403
        if not request.is_json:
            return {"error": "Choose a color first."}, 415
        body = request.get_json(silent=True)
        color = body.get("color") if isinstance(body, dict) else None
        if not isinstance(color, str) or not COLOR.fullmatch(color):
            return {"error": "Enter a six-digit hex color."}, 400
        color = color.lower()
        target = ORIGINAL if color == ORIGINAL_ACCENT else CUSTOM
        with lock:
            previous_tokens = None
            try:
                install_original(folder.with_name(ORIGINAL))
                if target == CUSTOM:
                    if folder.is_dir():
                        previous_tokens = (folder / "tokens.css").read_text()
                    install_tokens(folder, theme_tokens(color))
                shell(studio_base, "/api/themes/default", {"theme": target})
                return current()
            except (OSError, ValueError, KeyError):
                # If only the reply was lost, honor the choice the shell actually saved.
                try:
                    state = current()
                    if state["theme"] == target and state["color"] == color:
                        return state
                except (OSError, ValueError, KeyError):
                    pass
                if previous_tokens is not None:
                    try:
                        install_tokens(folder, previous_tokens)
                    except OSError:
                        app.logger.exception(
                            "Could not restore the previous color tokens"
                        )
                app.logger.exception("Could not apply workspace theme %s", target)
                return {"error": "Could not apply the color. Try again."}, 503

    @app.get("/api/schema")
    def schema():
        return jsonify(
            {
                "openapi": "3.1.0",
                "info": {
                    "title": "Workspace Colors",
                    "version": "0.1.0",
                    "description": DESCRIPTION,
                },
                "paths": {
                    "/": {
                        "get": {
                            "responses": {"200": {"description": "Color picker page"}}
                        }
                    },
                    "/health": {
                        "get": {"responses": {"200": {"description": "App is up"}}}
                    },
                    "/api/schema": {
                        "get": {
                            "responses": {"200": {"description": "App API document"}}
                        }
                    },
                    "/api/colors": {
                        "get": {
                            "responses": {
                                "200": {
                                    "description": "Current workspace default theme and accent"
                                }
                            }
                        },
                        "post": {
                            "parameters": [
                                {
                                    "name": "X-Workspace-Colors",
                                    "in": "header",
                                    "required": True,
                                    "schema": {"const": "confirm"},
                                }
                            ],
                            "requestBody": {
                                "required": True,
                                "content": {
                                    "application/json": {
                                        "schema": {
                                            "type": "object",
                                            "required": ["color"],
                                            "properties": {
                                                "color": {
                                                    "type": "string",
                                                    "pattern": "^#[a-fA-F0-9]{6}$",
                                                }
                                            },
                                        }
                                    }
                                },
                            },
                            "responses": {
                                "200": {"description": "Applied theme and accent"},
                                "400": {"description": "Invalid color"},
                                "403": {
                                    "description": "Missing confirmation header or cross-origin request"
                                },
                                "415": {"description": "Expected JSON"},
                                "503": {"description": "Theme service unavailable"},
                            },
                        },
                    },
                },
            }
        )

    return app


def main():
    root = Path(os.environ.get("WORKSPACE_COLORS_ROOT", ".")).resolve()
    studio = os.environ.get("WORKSPACE_COLORS_STUDIO_URL", "http://127.0.0.1:8000")
    run_simple(
        "127.0.0.1",
        int(os.environ.get("WORKSPACE_COLORS_PORT", "8521")),
        create_app(root, studio),
        threaded=True,
    )
