---
name: trunk-threads
description: Rules for the trunk-and-thread workflow. Use in any project that has a TRUNK.md file, at the start of a session, whenever a decision is made, and when the conversation drifts into a side topic.
---

# Trunk-and-thread workflow

The project keeps the main conversation in `TRUNK.md` so side discussions never
bury it. ("Branch" is reserved for git branches.)

- **`TRUNK.md`** is the main thread: current focus, requirements, decisions,
  open questions, and an index of side threads. Keep it short. It is a
  summary, not a transcript.
- **`threads/<topic>.md`** holds one side thread each: the question,
  the options considered, and the conclusion.
- **`/thread <topic>`** starts a side thread. **`/return`** closes it,
  folds the conclusion back into the trunk, and re-anchors on the main thread.
  **`/trunk`** shows where the main thread stands. **`/threads`** lists open
  and parked side threads (`--all` includes closed ones).
- **`/trunk-init`** sets the workflow up in a project that doesn't have it yet.
- **`/trunk-view`** builds a web page of the trunk and threads (`.trunk/index.html`).
  A hook keeps it up to date, so never edit that file by hand.

## Rules for Claude

- At the start of a session, read `TRUNK.md` before anything else.
- When a decision is made in conversation, even outside a thread, add it to
  **Decisions** in `TRUNK.md` (`decision — why — (thread link or "main thread")`).
- Always keep **Where we are now** accurate. It should take under 15 seconds
  to read.
- If the user drifts into a sizeable side topic without using `/thread`,
  suggest starting a thread for it.
- Follow any extra project-specific rules in the project's `CLAUDE.md`.
