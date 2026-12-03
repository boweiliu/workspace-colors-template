<p align="center">
  <img alt="Workspace Colors" src="template.svg" width="480">
</p>

# Workspace Colors

<p align="center">
  <a href="https://studio.imbue.com/open?git_url=https://github.com/boweiliu/workspace-colors-template"><img alt="Open in Imbue Studio" height="64" src="https://img.shields.io/badge/Open%20in%20Imbue%20Studio-D8D1C0?style=for-the-badge"></a>
</p>

Didn't work? Create a Studio workspace and paste this to your agent:
` /use-template https://github.com/boweiliu/workspace-colors-template`

## Why you care

Preview and apply accent colors to a Studio workspace.

Pick a Studio accent without editing theme files. See how it looks on chat, window borders, and the taskbar before applying it.

## How to use it

1. Open **Workspace Colors** in Studio.
2. Choose a palette or pick a custom accent. The preview changes as you go.
3. Click **Confirm** to apply the color live to surfaces that follow the workspace theme. Choose **Periwinkle Indigo** to return to the original blue, or **Standard** in Desktop settings to return to Studio's default.

The first boot copies the bundled app into `.external_worktrees/workspace-colors`, creates a separate Git history, installs the tool, and registers the window. It does not choose a theme for you. The install is local and needs no GitHub account. If you want your own private remote for the app, connect that separate checkout to it after installing. The bundled source stays in this template so new workspaces can boot without access to someone else's account. See [Setup and operations](template_sources/workspace_colors/docs/setup-and-operations.md) for a manual install and troubleshooting.

## Ideas for making it yours

- Replace the blue presets with palettes that match your wallpaper.
- Change how lightly the accent tints chat and the taskbar.
- Add a palette for a separate desktop so it keeps its own look.

## What this is

This repository is a published **Imbue Studio template**: a clean, bootable
snapshot of what an agent built, ready to adapt into your own. It is NOT the
generic workspace template -- it is this specific project.

[`template.md`](template.md) is the full manifest -- what it is, how it
works, what it needs to run, and what to adapt -- with the
machine-readable half (recipe, requirements, and the environment it needs
installed) in [`template.toml`](template.toml).
