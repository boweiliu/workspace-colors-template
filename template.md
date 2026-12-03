---
title: "Workspace Colors"
description: "Preview and apply accent colors to a Studio workspace."
thumbnail: "template.svg"
version: v1
format: v2
---

# Workspace Colors

This file is the manifest for the **Workspace Colors** template (slug:
`workspace-colors`). It is the one document a future agent reads to understand,
present, and adapt this template. If you are an agent in a workspace that was
created from this template, this file is your script: read all of it, then
follow "How to adapt it" below.

## What it is

Preview and apply accent colors to a Studio workspace.

Workspace Colors offers four presets and a custom accent picker. It shows a miniature workspace as you choose and applies the color live when you confirm. It tints Studio's frame, taskbar, and theme-aware apps such as Chat.

## How it works

The snapshot includes these paths (each is a repo-root-relative path copied
from the original agent onto a clean default-workspace-template base):

- `template_sources/workspace_colors`
- `system/scripts/workspace_bare_scripts/boot_workspace_colors.py`
- `system/supervisord.conf.d/workspace-colors.conf`
- `.gitignore`
- `LICENSE`

The source bundle contains the installer inputs, swatches, app code, docs, and tests. The supervisor's `workspace-colors` program runs the bootstrap script, which provisions an independent app checkout, registers its loopback port (8521), and launches the web app. The app writes validated theme files only after Confirm and asks Studio to make the new theme the default. The ignore rule excludes generated custom palette files from workspace history. The template additions use the MIT license. The stock workspace retains its existing notices.

## Recipe

This template is version `v1`. It is not a fork of the
workspace it came from -- it is DERIVED from it by a recipe: include these
paths, leave these out, apply these published-version rules. An update re-runs
the recipe against the current workspace and publishes the result as the next
version, so anything excluded stays excluded even though it still exists in the
source workspace.

The recipe is machine-read, so it lives in the sibling
[`template.toml`](template.toml) -- its `[recipe]` table -- along with
the structured requirements and the environment this template needs
installed. That file is authoritative for all of it; this one holds the prose.

## Requirements

Everything the adopting agent must deal with before this template is really
theirs. Two kinds of entry, handled at different times:

- **Activation** -- what must be SET UP before anything runs, in the
  machine-readable `requires_` forms below. The adopting agent acts on these
  ITSELF, first, before asking anything.
- **Adaptation** -- what must be DECIDED or REWIRED, in prose. Worked through
  interactively with the user, after activation.


No requirements -- runs as published, with no external permissions or secrets.

## Environment

What this template needs INSTALLED, beyond what the template already has.
Declared in `template.toml`'s `[environment]` table; an adopting agent
converges it at ITS OWN pinned apt snapshot timestamp, so package versions come
out consistent with the rest of that agent's environment rather than frozen to
whatever this publisher happened to have.

Nothing extra -- runs on the stock workspace environment.

## How to adapt it

On first boot, the template performs the separate app install automatically:

1. Copy the public app bundle from `template_sources/workspace_colors` into `.external_worktrees/workspace-colors`. Do not copy a Git directory or import template history.
2. Initialize the app checkout with `git init -b main` and save its source in the first commit. This becomes the only active app code.
3. If the adopter wants a private GitHub backup, create a private repo owned by them and connect the app checkout to it. A local install needs no account.
4. Install the editable checkout with `uv tool install -e .external_worktrees/workspace-colors`. Register the app through its manifest and run it using the provided supervisor program.
5. The template carries the source bundle under `template_sources/` for future fresh boots. There is no app code under `system/apps/` to remove.
6. Verify that the app checkout has its own history and the health route on port 8521 answers. Open the picker in Studio. Leave the adopter's current theme in place until they click Confirm.

To adjust or troubleshoot the installed app, follow [Setup and operations](template_sources/workspace_colors/docs/setup-and-operations.md). Desktops with their own theme are unaffected by the workspace default.

## Publication history

This template's changelog: what each published version changed. The PUBLISHER
appends one entry per version (newest last); earlier entries are never rewritten.
This is distinct from "Adaptation history" below, which is the ADOPTERS' log.

### v1 (2026-12-03) -- Publish the color picker, live theme application, and standalone installer.

## Adaptation history

Each agent that adapts this template appends one dated entry below. Earlier
entries are never rewritten.
