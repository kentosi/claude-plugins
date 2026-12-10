---
name: trunk-init
description: Set up the trunk-and-thread workflow (TRUNK.md and threads/) in this project
argument-hint: [optional one-line project description]
disable-model-invocation: true
---

Set up the trunk-and-thread workflow in this project. Extra input: $ARGUMENTS

1. If `TRUNK.md` already exists, change nothing: say so in one line and suggest `/trunk`.
2. Otherwise create `TRUNK.md`. Use the project's name, and a one-line description
   taken from the input above, or from the project's `CLAUDE.md` or README:

   ```
   # <Project name> — Trunk

   <One-line description.> This file is the main thread of the project:
   read **Where we are now** first whenever you come back from a side thread.

   ## Where we are now
   - **Focus:** <what the project is doing right now>
   - **Next step:** <the next concrete step>
   - **Parked while in a thread:** —

   ## Requirements

   ## Decisions
   <!-- One line each: decision — why — (thread link) -->

   ## Open questions

   ## Threads
   <!-- [open] / [parked] / [closed] topic — one-line conclusion → threads/<topic>.md -->
   ```

   Fill **Focus**, **Next step** and **Requirements** from what the project's
   files and this conversation already say; leave a section empty rather than guess.
3. Create an empty `threads/` directory containing a `.gitkeep` file.
4. Add this section to the project's `CLAUDE.md`, creating the file if there is
   none. Skip it if the file already mentions `TRUNK.md`:

   ```
   ## Trunk-and-thread workflow

   `TRUNK.md` is the project's main thread and `threads/` holds side threads.
   The commands and rules come from the `trunk-threads` plugin: `/trunk`,
   `/thread <topic>`, `/return`, `/threads`.
   ```

5. Reply in three lines or fewer: what was created, and that `/thread <topic>`
   starts a side thread.
