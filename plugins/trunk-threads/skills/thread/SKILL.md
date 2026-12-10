---
name: thread
description: Start a side thread without losing the main thread
argument-hint: <topic>
disable-model-invocation: true
---

The user wants to step off the main thread to discuss: **$ARGUMENTS**

1. Read `TRUNK.md`.
2. Derive a short kebab-case slug from the topic (e.g. `data-storage`).
3. In `TRUNK.md`:
   - Set **Parked while in a thread** under "Where we are now" to one line
     describing exactly what we were doing on the main thread and the next step,
     so it can be resumed later.
   - Add `- [open] <Topic> → threads/<slug>.md` under **Threads**.
4. Create `threads/<slug>.md`:

   ```
   # Thread: <Topic>
   Status: open
   Opened from: <the parked main-thread focus>

   ## Question
   <what we are trying to decide or learn>

   ## Options considered

   ## Notes

   ## Conclusion
   _Pending._
   ```

   If the file already exists, reopen it (set Status: open) rather than overwrite.
5. Reply in two or three lines: confirm the thread, restate the question, then
   begin the side discussion. While in the thread, record key options and notes
   in the thread file as they come up.
