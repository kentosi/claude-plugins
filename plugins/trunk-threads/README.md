# trunk-threads

A workflow for keeping long project conversations on track.

- **`TRUNK.md`** is the main thread: current focus, requirements, decisions,
  open questions, and an index of side threads.
- **`threads/<topic>.md`** holds one side discussion each: the question, the
  options considered, and the conclusion.

## Install

Run inside each project that should use it, then commit `.claude/settings.json`:

```
claude plugin install trunk-threads --marketplace kentosi/claude-plugins --scope project
```

Then run `/trunk-init` in that project.

## Commands

| Command | What it does |
|---|---|
| `/trunk-init [description]` | Creates `TRUNK.md` and `threads/` in a project that doesn't have them. |
| `/thread <topic>` | Parks the main thread and starts (or reopens) a side thread. |
| `/return [conclusion]` | Closes the side thread, records its decisions in the trunk, and goes back to the main thread. |
| `/trunk` | Shows where the main thread stands. Changes nothing. |
| `/threads [--all]` | Lists open and parked threads; `--all` includes closed ones. Changes nothing. |

Plugin commands are registered under the plugin's name: the full form is
`/trunk-threads:thread`, `/trunk-threads:trunk` and so on. In an interactive
session, typing `/thread` or `/trunk` autocompletes to it; in headless runs
(`claude -p`) use the full form.

## Also included

- **Skill `trunk-threads`:** the rules Claude follows (keep the trunk short and
  accurate, record every decision, suggest a thread for side topics).
- **SessionStart hook:** in a project with a `TRUNK.md`, tells Claude to read it
  first. In other projects it does nothing.

Project-specific rules (for example, tagging decisions by platform) belong in
that project's `CLAUDE.md`.
