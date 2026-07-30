# Adapting it to your project

Copying this verbatim will half-work. The parts that matter are the *slots*, not the specific
file names — and a few things are deliberately left for you to fill in, because they encode
your repo layout and cannot be shipped.

---

## Change freely

- **File and folder names.** `OWNER.md`, `CONTEXT.md`, `PROJECTS.md`, `projects/<slug>/` — all
  arbitrary. Keep the roles, rename at will, and update the read list in `CLAUDE.md`.
- **Language.** Everything here is English; the original runs in Ukrainian. The only
  language-coupled code is the two regexes in `session_end_reminder.py`, and there is a
  worked example at the bottom of that file.
- **Frontmatter fields.** Add what you track. `type` and `created` earn their keep; the rest
  is yours.
- **Trigger phrases.** Use whatever you actually say. The hook works because it matches *your*
  idiom — if you have to remember a magic phrase, the hook has failed.

---

## Keep, or you lose the point

**The NOW block at the top of `STATE.md`.** Three lines, written for a cold reader. This is the
single highest-leverage element in the whole system — it is what makes a fresh session cheap,
and therefore what makes killing a bad session cheap.

**The two-mode session end.** One mode collapses into either "too heavy, so skipped" or "too
light, so the day never gets closed". Both failure modes are worse than the split.

**Reading corrections at session start.** Recording without re-reading is journaling. If you
implement only half the correction loop, implement the *reading* half.

**Explicit file lists in commits, never `git add -A`.** The moment a second session, a
background worker, or an editor's auto-commit touches the same tree, `-A` merges unrelated
work into one commit. This costs an hour to unpick and happens on a Tuesday.

**The verification-cost heuristic.** Delegate where checking is cheap; do it yourself where
checking is expensive. Everything in the orchestration protocol is downstream of this one
sentence.

---

## You have to write two scripts yourself

The session-end protocol has two slots this repo cannot fill, because both encode your repo
layout. They are worth building — both paid for themselves within a week in the original —
and both are small.

### The session digest

**What it does:** prints the git window since the last session end — commits across every repo
you touched, a combined diffstat, dirty files — plus token spend if you can get at it.

**Why:** without it, the session log is written from the model's memory of the session, which
is exactly the thing you should not trust. With it, the log is written from facts. A first
version is thirty lines of `git log --since` and a `git status`.

**Sketch:**

```python
# for each repo you work in:
#   git log --since=<last session end> --oneline
#   git diff --stat <since>..HEAD
#   git status --short          -> dirty files, must be resolved before committing
# print as markdown; the agent reads it and drafts the session log from it
```

Store the last-close timestamp somewhere trivial — a dotfile, or the newest session log's date.

### The drift check

**What it does:** mechanically compares things that silently fall out of sync, and prints
findings.

**Why:** state files rot quietly. A NOW block claiming sha `abc123` when HEAD is forty commits
ahead is worse than no NOW block, because it is believed.

**Checks worth having, roughly in order of value:**

| Check | Catches |
|---|---|
| sha in the NOW block vs actual HEAD | the classic stale-state failure |
| newest `SESSIONS/` date vs last commit date | a session that was never closed |
| test count in docs vs actual test count | documentation drifting from reality |
| config values quoted in docs vs the config file | the second most common drift |
| frontmatter present and well-formed | notes that will not be found later |
| TASK files stuck in `running` for days | work that quietly died |

Run both at session end, step 0. **Fix what the drift check finds in that same session end** —
a drift report you defer is a drift report you will read three more times before acting on it.

---

## If you are on a team

The honest answer is that this is built for one owner, and two questions are genuinely open:

- **Who owns `STATE.md`?** Concurrent edits to a single state file across people is a merge
  conflict generator. Per-person state files with a shared index is the obvious first attempt.
- **How do corrections merge?** A correction is a rule about how the agent should behave with
  *you*. Whether those are personal or shared is a real design decision, not an implementation
  detail, and the answer probably differs per category — `naming` is shared, `format` is
  personal.

If you solve either well, that is the most interesting possible PR to this repo.

---

## Adopt in this order

Do not take all of it at once. Each step is useful alone, and each one makes the next one
obviously worth doing:

1. **`STATE.md` with a NOW block** + the `SessionStart` pull hook. Closes the biggest pain for
   the least work.
2. **Session logs + the two-mode close.** Now sessions chain instead of restarting.
3. **The correction loop.** Now it stops repeating mistakes.
4. **ADRs.** Now decisions stop getting silently re-litigated.
5. **Orchestration and the verification levels.** Only once you are actually delegating to
   background workers — before that it is ceremony without a purpose.
