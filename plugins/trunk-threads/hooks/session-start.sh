#!/bin/sh
# Remind Claude to read TRUNK.md first, but only in projects that use the workflow.
if [ -f "${CLAUDE_PROJECT_DIR:-.}/TRUNK.md" ]; then
  echo "This project uses the trunk-and-thread workflow (trunk-threads plugin)."
  echo "Read TRUNK.md before anything else, and follow the trunk-threads skill."
fi
exit 0
