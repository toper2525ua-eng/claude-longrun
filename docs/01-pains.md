# Why it's shaped this way

Every piece in this repo exists because something broke. This document is the reasoning —
read it if you want to adapt the system rather than copy it, or if you want to argue with a
decision before adopting it.

---

## Pain 1 — the session is not the unit of work

Claude Code gives you a conversation. Your project is not a conversation; it is a thing that
exists across dozens of them. Every mechanism people invent to bridge that gap — longer
context, better memory, "just paste the summary" — is fighting the same fact: **the
conversation is disposable and the project is not.**

So stop bridging and invert it. State lives in files. The conversation is a cheap, replaceable
process that reads state at the start and writes it at the end.

The practical consequence is the one that changes how the work feels: **a bad session becomes
cheap.** Context poisoned, model going in circles, conversation grown to 200 KB — close it,
open a new one, re-orient in half a minute off the NOW block. Without written state, closing a
session means losing everything you established in it, so you keep nursing a bad conversation
instead of killing it. Everyone who has worked this way for a month recognizes that trap.

**Mechanism:** [`session-protocol`](../protocols/session-protocol.md), `STATE.md`, session logs.

---

## Pain 2 — the full ritual is too expensive to do four times a day

The first version of the session protocol had one mode. It was thorough: digest, log, state,
ideas, context, ADRs, commit. Excellent at the end of a day, absurd at 2 p.m. when you are
stepping away for lunch and will be back in an hour.

What happened in practice is what always happens with an over-heavy ritual: it got skipped.
And a skipped ritual is worse than a light one, because the state file silently goes stale
while everyone assumes it is current.

Two modes, split by an explicit phrase, with a hook to decide which one:

- **intermediate** — digest, log, NOW block, commit. Under two minutes.
- **full** — everything, plus archiving, plus distilling the day's lessons, plus refocusing
  tomorrow. Once a day.

The split needed a hook rather than a rule, because "let's wrap up" and "let's close the day"
are near-identical to a model and completely different to a human. And a second refinement
came from a live misfire: a background-task notification *quoted* the phrase "closing the day"
and switched the session into the full ritual. Hence the check in
`session_end_reminder.py` that ignores service turns and reacts only to live owner text.

**Mechanism:** `hooks/session_end_reminder.py`, `/session-close`, `/day-close`.

---

## Pain 3 — a correction you make four times is a system failure, not a model failure

Telling the model "not there, put it here" once is normal. Telling it the same thing in week
one, week two and week four means the correction never left the conversation it happened in.

The fix is a loop with two halves, and most people only build the first:

1. **Record** the correction with a *generalized rule* — not the incident, the rule.
2. **Re-read** the last N corrections at every session start.

Half two is what makes it work. A correction log nobody reads is a diary.

There is a third step for the ones that keep recurring: fold the rule into the skill that
produced the mistake. That way the learning survives the log being archived, and the skill
gets better rather than the log getting longer.

One warning from experience: **ask whether a correction is a one-off before recording it as a
rule.** Over-generalizing produces a rule that fights you three weeks later, and those are
much harder to notice than a missing rule.

**Mechanism:** [`correction-protocol`](../protocols/correction-protocol.md),
`logs/corrections.json`.

---

## Pain 4 — agents are confidently wrong exactly where verification is expensive

This is the one that cost the most to learn, twice.

Case one: an agent reported a bug reproduced in a local preview. It had not. The fix that
followed was for a bug that did not exist in the environment that mattered.

Case two: eight agents, run in parallel, jointly diagnosed a platform-specific black screen.
They agreed with each other. They were wrong. The changes had to be reverted with git.

The pattern is not "agents are unreliable". Agents are excellent at tasks where checking the
answer is cheap — a test goes green or it does not. The pattern is a **ratio**:

> **Confidence is roughly constant. Verification cost is not. Delegate where verification is
> cheap; do it yourself where verification is expensive.**

Which gives a rule of thumb you can apply in two seconds:

- Can I check this with a test or a build, in seconds? → **worker**
- Does checking mean "deploy it and look at a screenshot"? → **myself**

Visual debugging, unreproducible bugs, platform-specific rendering, and "why doesn't this
work" diagnosis all sit on the wrong side of that line. Anything touching money sits there
too, for a different reason: verification is cheap but the cost of being wrong is not.

And for the cases where the cost of being wrong is high, the answer is not more confidence
but **adversarial** checking: an agent prompted to *refute* a change, whose "I'm not sure"
counts as a fail. Plus a separate one for decisions rather than code, prompted to argue the
decision is unnecessary — including the base case of doing nothing.

**Mechanism:** [`orchestration-protocol`](../protocols/orchestration-protocol.md), section
"The boundary"; verification levels; `hooks/guard_critical.py`.

---

## Pain 5 — discipline that depends on remembering to be disciplined

Every rule in a `CLAUDE.md` is a rule the model may skip, misread, or rationalize around —
especially in a long session, especially under a persuasive user request. That is fine for
most rules. It is not fine for the two or three where the failure is silent or expensive.

Those become hooks:

| Requirement | Why it cannot be a rule |
|---|---|
| `git pull` before reading anything | The failure is **silent**. You work all session against a stale tree and find out at the commit. |
| Never edit the payout/billing file | The model can talk itself into an exception. `exit 2` cannot. |
| Correct session-end mode | The distinction is phrase-level and the model conflates it. A regex does not. |
| Ping me when you're waiting | The model does not know you walked away. |

The general form: **anything that must happen every time, or must never happen at all, is
infrastructure — not instruction.**

Note what is *not* on that list. Hooks are annoying to change and easy to over-apply. Three
or four is the right number for a project. Guarding twenty files just teaches you to disable
the guard.

**Mechanism:** [`hooks/`](../hooks/).

---

## What this does not solve

Honest limits, so you can decide whether the rest is worth adopting:

- **It does not make the model smarter.** It stops you paying for the same context and the
  same mistakes repeatedly. Genuinely novel problems are still genuinely hard.
- **It costs discipline at session boundaries.** Roughly two minutes on the way out. Skip it
  for a week and the state files lie to you, which is worse than not having them.
- **It is tuned for one owner and one codebase-plus-notes.** A team of five needs different
  answers about who owns `STATE.md` and how corrections merge — those questions are open here.
- **Some of it will not fit you.** The orchestration protocol assumes background workers are
  available and worth using. If you work alone in one session, take the session and correction
  protocols and ignore the rest; they stand on their own.
