---
name: threads
description: List open and parked side threads (--all to include closed)
argument-hint: "[--all]"
disable-model-invocation: true
---

List side threads. Do not change any files. Arguments: $ARGUMENTS

1. Read the `Status:` line of every `threads/*.md` file, and the **Threads**
   section of `TRUNK.md` for each one's one-line conclusion.
2. Decide what to show:
   - By default, show only threads that are not closed (open and parked).
   - If the arguments include `--all`, show every thread, closed ones included.
3. Reply with one compact table, grouped in this order: open, parked, closed.
   Columns: Thread (slug), Status, Summary (the trunk's one-line conclusion,
   or the thread's Question if it has no conclusion yet). If nothing matches,
   say so in one line instead of showing an empty table.
4. If a thread file's status and its trunk line disagree, or a thread file has
   no trunk line, add one line noting it. Check every thread, even ones the
   table leaves out.
5. End with one line: how many are open and parked. Without `--all`, also say
   how many closed threads were hidden and that `/threads --all` shows them.
   Mention that `/thread <topic>` reopens a parked or closed thread.
