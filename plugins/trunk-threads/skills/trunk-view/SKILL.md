---
name: trunk-view
description: Open a web page showing the trunk and its threads side by side
argument-hint: "[--no-open]"
disable-model-invocation: true
---

Build and open the trunk viewer for this project. Arguments: $ARGUMENTS

1. If the project has no `TRUNK.md`, say so in one line, suggest `/trunk-init`, and stop.
2. Run the build script that sits next to this file (in this skill's base directory),
   passing the project root:

   ```
   python3 "<this skill's base directory>/build.py" "<project root>"
   ```

   It reads `TRUNK.md` and `threads/*.md` (never changes them) and writes
   `.trunk/index.html`, printing its path. `.trunk/` ignores itself in git.
   If `python3` is missing, say the viewer needs Python 3 and stop.
3. Unless the arguments include `--no-open`, open the page in the browser:
   `open` on macOS, `xdg-open` on Linux, `start ""` on Windows.
4. Reply in two lines or fewer: the page's path, and that it rebuilds itself
   whenever Claude edits `TRUNK.md` or a thread, so a browser refresh shows
   the latest.
