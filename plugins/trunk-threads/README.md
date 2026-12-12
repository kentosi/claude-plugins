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
| `/trunk-view [--no-open]` | Builds a web page of the trunk and its threads (`.trunk/index.html`) and opens it. Changes nothing else. |
| `/threads [--all]` | Lists open and parked threads; `--all` includes closed ones. Changes nothing. |

These are skills that only you can start (Claude won't run them on its own),
so the short names work: `/trunk`, `/thread` and so on. The full form,
`/trunk-threads:trunk`, also works and is needed only if another command
already uses the short name.

## Also included

- **Skill `trunk-threads`:** the rules Claude follows (keep the trunk short and
  accurate, record every decision, suggest a thread for side topics).
- **SessionStart hook:** in a project with a `TRUNK.md`, tells Claude to read it
  first (and refreshes the viewer, if the project has one). In other projects it does nothing.
- **PostToolUse hook:** rebuilds the viewer after Claude edits `TRUNK.md` or a
  thread, only in projects where `/trunk-view` has been run.

## The trunk viewer

`/trunk-view` turns `TRUNK.md` and `threads/*.md` into one static page with
three columns: the trunk, the threads (active ones above closed ones), and the
selected thread in full. Thread dates come from git history. Switch between
the **Ledger** and **Warm** themes in the top-right corner; the choice is
remembered. The trunk column shows "Where we are now" and folds the rest
(requirements, decisions and so on) behind **Show more**.

- It's a plain file at `.trunk/index.html`; no server. `.trunk/` ignores itself in git.
- Once a project has the page, it rebuilds whenever Claude edits `TRUNK.md`
  or a thread, and at the start of each session. Refresh the browser to see it.
- It needs Python 3 (standard library only). The markdown is never changed.

Project-specific rules (for example, tagging decisions by platform) belong in
that project's `CLAUDE.md`.
