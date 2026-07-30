# What a day actually looks like

Protocols read like bureaucracy on the page. In practice the overhead is about four minutes a
day. This is the loop, concretely.

---

## Morning — the first session

You open Claude Code and say **"let's continue"**. Nothing else.

The `SessionStart` hook has already pulled the repo, and its output is sitting in context, so
the agent knows step 0 happened. It then reads: owner file, current focus, active project,
`STATE.md`, the last session log, the last 20 corrections, the inbox queue. About 15 KB.

It comes back with four lines:

```
Context restored.
Active project: acme-app
Last time:      invoice export backend + tests (all green), not deployed
Next:           deploy to staging, then the front-end download button
Unprocessed:    2 links in inbox
```

You did not explain anything. That is the entire point of the exercise.

---

## During — the control chat stays thin

A task arrives. It goes through intake before any code: goal, done-when, scope, non-scope,
forks, route. If something is ambiguous, you get a short question in prose — not a
questionnaire, only the forks that would change the route.

Then the routing decision, which is mostly one question: **can I check the result cheaply?**

- Mechanical, half a day, test-verifiable → a background worker gets it, with a TASK file.
- Small, or visual, or "why doesn't this work", or touching money → the control session does
  it by hand.

While a worker grinds, the chat is free. You keep talking, ask about something else, review a
diff. The worker's heavy context never enters your conversation — it writes its report into
the TASK file and returns three lines with a link.

That is the shape that keeps a month-long project survivable: **the control chat never gets
fat.** When it does get fat anyway, you close it and open a new one — costs half a minute,
because the state is on disk.

---

## Afternoon — "let's wrap up"

You are stepping away. You say "let's wrap up".

The hook classifies it as **intermediate** and injects the mode. Claude echoes back
*"Understood: intermediate session-end, not closing the day"*, then does three things:

1. runs the digest — git window since the last close, plus token spend — so the log is written
   from facts rather than reconstructed from memory
2. writes `SESSIONS/2026-07-30.md` and updates the NOW block in `STATE.md`
3. commits, with an explicit file list

Two minutes. `CONTEXT`, ideas and codification proposals are untouched — the day is not over.

You come back at six and say "let's continue". It reads the NOW block and today's logs only —
the light start — and you are working again in thirty seconds.

---

## Evening — "let's close the day"

Different phrase, different regex branch, different ritual. Claude echoes *"Understood:
closing the day (full ritual)"* and adds to the intermediate work:

- **distils the day's transcripts** — including parallel sessions — for things that never made
  it into a log: places you pushed back (correction candidates), decisions that never got an
  ADR, gotchas, ideas. It shows you the candidates as a list before writing any of them.
- **archives stale content** in `STATE`/`CONTEXT` — the things that are no longer true
- **refocuses the NOW block on tomorrow**
- **proposes codifications** — "you did this same thing three times today; should it be a
  skill?" Usually the answer is no. Occasionally it is the most valuable thing that happened
  all day.

Ten minutes, once a day.

---

## Where the time actually goes

| | Cost | Buys |
|---|---|---|
| Session start | ~30 s, automatic | No re-explaining. Ever. |
| Intake brief | 1–2 min on non-trivial tasks | Catches the misunderstanding before the code, not after |
| Intermediate close | ~2 min | Next session starts cold and is fine with it |
| Full day close | ~10 min, once | Stale state gets cleared; lessons get captured while you still remember them |

Net: roughly fifteen minutes a day, against re-explaining your project every morning and
re-making the same mistakes every fortnight.

---

## The failure mode to watch for

**Skipping the close for a week.** State files do not decay loudly; they decay silently. You
keep reading a `STATE.md` that describes last Tuesday, and every session start builds on a
premise that is quietly false.

If you *do* skip a week, do not try to reconstruct the history. Open `STATE.md`, throw away
what is no longer true, write an honest NOW block from where you actually are, and carry on.
The file exists to be accurate today, not to be a complete record.
