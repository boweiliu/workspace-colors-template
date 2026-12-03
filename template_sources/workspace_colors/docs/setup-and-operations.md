# Setup and operations

Workspace Colors needs a Studio workspace and a free port, 8521 by default. It uses Studio's local theme settings. It needs no external account or service credentials after installation.

1. Put the dedicated app checkout at `.external_worktrees/workspace-colors` in the workspace.
2. Run `uv tool install -e .external_worktrees/workspace-colors` from the workspace root.
3. Copy `deploy/workspace-colors.conf` from the app checkout to `system/supervisord.conf.d/workspace-colors.conf`.
4. Run `supervisorctl reread` and `supervisorctl update workspace-colors`. Check `curl -fsS http://127.0.0.1:8521/health`.
5. Open **Workspace Colors** in Studio. Pick a color and click **Confirm**. On a fresh workspace, nothing is selected or changed by the installer. To return to the original blue, choose **Periwinkle Indigo** and confirm. To return to the Studio default, select **Standard** in Desktop settings.

To restart after a code change, use Studio's app controls or the workspace's `verify_app.py workspace-colors --restart` flow. Logs are at `/var/log/supervisor/workspace-colors-stderr.log`. If the health route does not answer, check for a port conflict and confirm the executable is installed at the path in the service file. If the page can read colors but cannot apply one, check that Studio's theme picker is working and that the caller owns the workspace.

The picker saves the selected custom accent in the generated theme CSS. It never writes to the original theme if one already exists. The shell saves and broadcasts the active default. Desktops with an explicit theme override and the interior of apps that keep their own colors are outside the default theme's scope.

From the workspace root, run `PYTHONPATH=.external_worktrees/workspace-colors/src uv run --no-sync pytest .external_worktrees/workspace-colors/tests`. The app uses a temporary theme directory and a fake Studio endpoint in these checks. The browser smoke check used Studio's real theme reader against a temporary catalog and verified the current preset could be reapplied in the running workspace.
