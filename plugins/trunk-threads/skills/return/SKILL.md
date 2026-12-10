---
name: return
description: Close the current side thread and return to the main thread
argument-hint: [optional final conclusion]
disable-model-invocation: true
---

The user is finished with the current side thread. Extra input: $ARGUMENTS

1. Read `TRUNK.md` and find the `[open]` thread (if several, use the most
   recently discussed one; if unclear, ask which).
2. In `threads/<slug>.md`:
   - Write the **Conclusion**: the decision and the main reasons, in a few lines.
     Use the user's input above if given; otherwise derive it from the conversation.
   - Fill in **Options considered** if it is still empty.
   - Set `Status: closed`.
   - If there was no real conclusion, say so and set `Status: parked` instead.
3. In `TRUNK.md`:
   - Change the thread line to `[closed] <Topic> — <one-line conclusion> → threads/<slug>.md`.
   - Add each decision to **Decisions** (`decision — why — (threads/<slug>.md)`).
   - Update **Requirements** and **Open questions** if the thread affected them.
   - Move the **Parked while in a thread** text back into **Focus** / **Next step**,
     adjusted for what the thread decided, and reset Parked to `—`.
4. Reply with a short re-anchor, nothing more:

   ```
   ↩ Back on the trunk
   Learned: <one or two bullets from the thread>
   We were: <the parked focus>
   Next:    <next step>
   ```

   Then continue the main conversation from that point.
