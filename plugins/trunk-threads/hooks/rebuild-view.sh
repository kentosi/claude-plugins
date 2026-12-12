#!/bin/sh
# After Claude edits TRUNK.md or threads/*.md, rebuild .trunk/index.html,
# but only in projects where /trunk-view has been run. Never blocks or fails.
command -v python3 >/dev/null 2>&1 || exit 0
python3 "${CLAUDE_PLUGIN_ROOT}/skills/trunk-view/build.py" --hook >/dev/null 2>&1
exit 0
