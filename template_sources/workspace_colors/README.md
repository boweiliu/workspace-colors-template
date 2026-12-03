# Workspace Colors

Pick a palette or a custom accent and preview it on a sample desktop. Confirm changes the current workspace's default theme. Selecting Periwinkle Indigo and confirming restores the original. Desktops with their own theme choice keep it.

The app inherits Periwinkle Indigo and generates a separate theme under `themes/workspace-colors/`. On the first confirmation it supplies Periwinkle Indigo if the workspace does not already have it. It keeps existing source themes intact. Studio's local `/api/themes/default` route saves and broadcasts the selection. The generated folder contains the exact selected accent and the CSS Studio uses.

See [setup and operations](docs/setup-and-operations.md) for installing, verifying, and restoring the app.

To use a separate theme root or Studio service in a test instance, set `WORKSPACE_COLORS_ROOT`, `WORKSPACE_COLORS_PORT`, and `WORKSPACE_COLORS_STUDIO_URL` before launch. The app connects only to the configured local Studio service, and does not send user data to an outside service.
