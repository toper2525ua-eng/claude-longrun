---
type: state
project: {{slug}}
updated: {{YYYY-MM-DD}}
---

# STATE — {{project name}}

> Updated at the end of every session. This file is the contract between sessions: if it is
> accurate, a fresh session re-orients in half a minute. If it drifts, everything downstream
> of it is wrong.

## NOW

_The single most important block. Three lines maximum, written for a cold reader:_
_what we are doing right now, on which branch/sha, and what the immediate next action is._
_A fresh session reads this first — and on a light start, reads only this._

- **Doing:** ...
- **At:** `branch` @ `sha` — ...
- **Next action:** ...

## Current focus

_What is in flight. 1–3 items, no more. If you have five, you have no focus._

## Done

- ...

## In progress

- ...

## Next

- ...

## Blocked

- Blocked: reason, and what would unblock it

## Recent changes

_Short entries, newest first. This is the human-readable history between session logs._

- **{{YYYY-MM-DD}}** — ...

## Open questions

- ...

## Metrics (optional)

_If the project has quantitative goals, track them here so the number is in one place._
