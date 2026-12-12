#!/bin/sh
# Remind Claude to read TRUNK.md first, but only in projects that use the workflow.
if [ -f "${CLAUDE_PROJECT_DIR:-.}/TRUNK.md" ]; then
  echo "This project uses the trunk-and-thread workflow (trunk-threads plugin)."
  echo "Read TRUNK.md before anything else, and follow the trunk-threads skill."
  # Refresh the /trunk-view page if it exists, to pick up edits made outside Claude.
  if [ -f "${CLAUDE_PROJECT_DIR:-.}/.trunk/index.html" ] && command -v python3 >/dev/null 2>&1; then
    python3 "${CLAUDE_PLUGIN_ROOT}/skills/trunk-view/build.py" --if-exists "${CLAUDE_PROJECT_DIR:-.}" >/dev/null 2>&1
  fi
fi
exit 0
