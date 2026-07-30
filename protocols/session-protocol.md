---
type: protocol
name: session-protocol
scope: meta
read_at: session start + session end (proactive — not via the Skill tool)
---

# Session protocol — opening and closing a working session

This is a **proactive** protocol. It is not triggered by the Skill tool; the agent reads it
directly, because session start has to happen at the beginning of *every* session and the
Skill tool matches reactively on descriptions.

The reference file layout it assumes (adapt names freely, keep the roles):

```
CLAUDE.md                              rules and protocols — auto-loaded every session
OWNER.md                               who the owner is, current goals, what NOT to do
CONTEXT.md                             the current focus — changes weekly, not daily
PROJECTS.md                            index of projects, exactly one marked active
logs/corrections.json                  corrections the owner has made, newest last
projects/<slug>/STATE.md               live state of one project
projects/<slug>/SESSIONS/YYYY-MM-DD.md one log per session
projects/<slug>/DECISIONS/NNN-slug.md  ADRs
projects/<slug>/TASKS/YYYY-MM-DD-x.md  task coordination files
inbox/queue.md                         unprocessed input
```

---

## Session start

**Trigger:** start of a session / first message / "let's continue".

**Goal:** restore context in 30 seconds — where we stopped, what is active, what is in focus.

### Steps

0. **`git pull --ff-only` before reading anything.** If the repo is also written from
   another machine (a phone bot, a second laptop, CI), a stale read poisons the whole
   session. On conflict: `git pull --rebase --autostash`.
   *This is automated by the `SessionStart` hook (`hooks/session_start_pull.py`) — do it by
   hand only if the hook did not report.*
1. Read `OWNER.md` — who the owner is, active phases, goals, explicit non-goals.
2. Read `CONTEXT.md` — current focus, open questions, recent decisions.
3. *(Optional — onboarding sessions or a new tool/agent only)* Read `architecture.md`, the
   static structural model. Skip it in ordinary work; structure changes rarely.
4. Read `PROJECTS.md` — see which project is `active`.
5. Read `projects/<active>/STATE.md`.
6. Read the newest file in `projects/<active>/SESSIONS/` — last session's log.
7. Read the last 20 entries of `logs/corrections.json` — so you do not repeat a mistake the
   owner has already corrected.
8. Check `inbox/queue.md` for unprocessed input.

### Light start — second or third session of the same day

If the newest `SESSIONS/` log for the active project is from today (or less than 12 hours
old), the full protocol is waste:

0. `git pull --ff-only` (always — the hook does it)
1. `STATE.md` of the active project — the **NOW block** at the top only
2. Today's `SESSIONS/` logs (there may be several — read them all)
3. Last 20 entries of `logs/corrections.json`

`OWNER` / `architecture` / `CONTEXT` / `PROJECTS` / `queue` are **skipped** — they change
less often than once a day, and the NOW block is authoritative. Need one of them for a
specific task? Read it then, pointedly.

> Introduced after the working rhythm hit 2–3 sessions per day and the full start became
> pure repetition.

### What to report back

```
Context restored.
Active project: <slug>
Last time:      <what we did — from SESSIONS/>
Next:           <what STATE.md lists under "Next">
Unprocessed:    N items in inbox
```

### Edge cases

- **No active project** — ask "which project are we working on?" with options from `PROJECTS.md`.
- **`STATE.md` missing** — create it from the template and ask for current state.
- **A correction is relevant to today's focus** — mention it briefly ("last time you asked
  for X instead of Y — noted").

---

## Session end

**Trigger:** "let's close the session" / "save this" / "session-end" / "we're done" —
by default this is the **INTERMEDIATE** mode. The **FULL** ritual runs only on an explicit
"let's close the day" / "end of day" / "that's it for today".

The `UserPromptSubmit` hook (`hooks/session_end_reminder.py`) decides the mode
deterministically and injects the right reminder. Echo the chosen mode back to the owner
before doing anything — a one-line confirmation prevents the expensive mistake of running
the full ritual when the day is still going.

**Goal:** save progress so the next session starts without losing context.

### Steps

0. **Run the digest and the drift check.**
   - A **session digest** — a git window since the last session end (commits across all
     repos you touched, a combined diff, dirty files) plus token spend. This is *draft
     material for steps 1–2*: do not reconstruct facts by hand, read them off the digest.
   - A **drift check** — a mechanical comparison of things that silently fall out of sync:
     `STATE` ↔ `SESSIONS`, commit sha in the NOW block, test counts, config ↔ docs,
     frontmatter, dangling TASK files. **Fix what it finds in this same session end**, not
     "later".
   - Dirty files — resolve before committing (commit them, gitignore them, or ask).

   *(Both are project-specific scripts; this repo does not ship them because they encode
   your repo layout. The protocol slot matters more than the implementation — a 40-line
   script that prints your git window already pays for itself.)*

1. **Write `projects/<active>/SESSIONS/YYYY-MM-DD.md`** from `templates/session-log.md`:
   - what we did this session
   - what is done (new items under "Done")
   - decisions made (links to new ADRs)
   - ideas that surfaced (moved to the backlog)
   - corrections from the owner (short list; the full record is in `corrections.json`)
   - what remains / the next step

2. **Update `STATE.md`:**
   - move finished items from "In progress" to "Done"
   - update "Current focus" if it moved
   - update "Next" — where the next session begins
   - add a dated line under "Recent changes"

3. **Move new ideas out.** Ideas you are not building now: a feature of the active project
   goes to that project's `IDEAS.md`; anything cross-project, a new product, or personal
   goes to a shared ideas folder as its own card.

4. **Write an ADR** if a non-trivial decision was made —
   `projects/<active>/DECISIONS/NNN-slug.md` from `templates/adr.md`. Update "Recent
   decisions" in `CONTEXT.md`.

5. **Update `CONTEXT.md`** if the focus shifted.

6. **Commit.**
   ```
   git add <explicit list of this session's files>
   git commit -m "session YYYY-MM-DD: <short description>"
   ```
   **Never `-A`.** The working tree may contain someone else's work — a background worker
   mid-flight, an editor's auto-commit, the owner's untracked scratch files. Two
   interactive sessions on one repo: each commits *its own* files as it goes, rather than
   accumulating until session end — otherwise the sessions eat each other's changes.

### Intermediate vs end of day

> "Session" ≠ "day". The word "close" *without* "day" is always intermediate.

- **Intermediate** (the day continues, there will be another session): steps 0–2 plus the
  commit — a log in `SESSIONS/` and the NOW block in `STATE`. Touch `CONTEXT`/`IDEAS` only
  if ideas genuinely appeared or the focus genuinely moved.
- **End of day** (explicit): the full ritual (0–6), plus archiving stale content in
  `STATE`/`CONTEXT`, plus focusing the NOW block on tomorrow, plus proposing codifications —
  patterns that stabilized today and should become protocols or ADRs.

Bind these to slash commands so the mode is unambiguous: `/session-close` and `/day-close`.

### What to report back

```
Session saved.
Written:  SESSIONS/YYYY-MM-DD.md
Updated:  STATE.md (+N done), CONTEXT.md
New ADRs: <if any>
Ideas:    N to backlog
Spend:    <out / fresh-in, from the digest>
Next:     <where we resume>
```

### Edge cases

- **A conversation-only session with no artifacts** — still write a log, even three lines.
- **The owner says "don't save this"** — write nothing structured, but record the fact that
  the session happened as one line in the daily note.

---

## Why this is not a Skill

`session-start` must run **proactively** at the beginning of every session — there is no
user trigger to match on. The Skill tool works reactively, on description matching, so the
agent reads this protocol from a `CLAUDE.md` instruction instead.

`session-end` could technically be a Skill (it does have trigger words), and in practice it
is exposed as `/session-close` and `/day-close`. But start and end reference each other
constantly, so the canonical text lives in one file and the skills point here.
