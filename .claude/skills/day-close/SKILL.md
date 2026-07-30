---
name: day-close
description: Use ONLY when the user explicitly closes the day: /day-close, "let's close the day", "end of day", "that's it for today".
---

# Skill: day-close

The **FULL** end-of-day ritual.

## Steps

1. **Echo the mode back to the owner:** "Understood: closing the day (full ritual)."
2. Run [`protocols/session-protocol.md`](../../../protocols/session-protocol.md), section
   **"Session end", in full (steps 0–6)**.
3. **Distil the day's transcripts** (part of step 0): go over the day's conversations —
   including parallel sessions — for things that never made it into a session log:
   correction candidates (places where the owner pushed back), decisions without an ADR,
   gotchas, ideas. Show the candidates to the owner as a list **before** writing them.
4. **Archive stale content** in `STATE` / `CONTEXT` — clear what is no longer true.
5. **Refocus the NOW block on tomorrow** — where we resume.
6. **Propose codifications** — patterns that stabilized today and are worth turning into a
   protocol, an ADR, or a correction rule. Propose sparingly; a protocol written for a
   one-off is a protocol nobody follows.

The canonical text lives in the session protocol; it is not duplicated here.
