---
name: session-close
description: Use when the user invokes /session-close or says "let's close the session" / "save this" / "session-end" WITHOUT explicitly closing the day. Runs the INTERMEDIATE session end.
---

# Skill: session-close

**INTERMEDIATE session end** — the day continues, there will be another session.

## Steps

1. **Echo the mode back to the owner:** "Understood: intermediate session-end, not closing
   the day." This one line is what catches a misread trigger before twenty minutes of ritual.
2. Run [`protocols/session-protocol.md`](../../../protocols/session-protocol.md), section
   **"Session end", steps 0–2**:
   - step 0 — session digest + drift check; fix what the drift check finds now
   - step 1 — a log in `SESSIONS/YYYY-MM-DD.md`
   - step 2 — the NOW block in `STATE.md`
3. **Commit with an explicit file list** (never `-A`).

> INTERMEDIATE mode: do **not** touch `CONTEXT` / `IDEAS`, do **not** propose codifications,
> do **not** close the day. The full ritual runs only on an explicit end-of-day phrase —
> that is the `/day-close` skill.

The canonical text lives in the session protocol; it is not duplicated here.
