# claude-longrun

**An operating manual for running Claude Code on the same project for months, not sessions.**

Claude Code is excellent for an afternoon. The problems start in week three: the model
forgets why you chose Postgres over SQLite, re-suggests the approach you rejected twice,
edits the one file that must never be touched, and every new session begins with you
re-explaining your own project.

None of that is a model problem. It's a *process* problem — and process is something you
can put in files.

This repo is the process: protocols, skills, hooks and templates extracted from a working
setup that has run continuously across a knowledge base and several code projects. It is
deliberately small — around 1,500 lines of markdown and four short Python hooks. There is
nothing to install, no dependency, no framework. You copy files into your project and
Claude starts behaving differently.

---

## The five pains, and what closes them

| # | The pain | What closes it |
|---|---|---|
| 1 | **Every session starts from zero.** You paste the same context again and again. | [`session-protocol`](protocols/session-protocol.md) — a fixed read-order at session start: who/what/where, active project state, last session log, recent corrections. ~15 KB, 30 seconds, done. |
| 2 | **Progress evaporates between sessions.** You remember "we did something with auth", not what or why. | Same protocol, other end: every session closes into a dated log + an updated `STATE.md`. The next session reads them instead of asking you. |
| 3 | **The model repeats mistakes you already corrected.** You say "not there, put it here" for the fourth time. | [`correction-protocol`](protocols/correction-protocol.md) — corrections get written to a JSON log with a generalized rule, and persistent ones get folded back into the skill that caused them. The model reads the last 20 at every start. |
| 4 | **Confident, wrong answers cost you a rollback.** Especially on visual bugs and anything involving money. | [`orchestration-protocol`](protocols/orchestration-protocol.md) — an explicit boundary for what an agent may do (objective pass criterion) versus what you do by hand, plus three verification levels and a `guard_critical.py` hook that *physically blocks* edits to files you name. |
| 5 | **Discipline depends on the model remembering to be disciplined.** Which it doesn't, reliably. | [Hooks](hooks/). `git pull` on session start happens whether or not the model remembers. Session-end reminders fire from a regex, not from good intentions. |

---

## Quick start (~15 minutes)

```bash
git clone https://github.com/toper2525ua-eng/claude-longrun.git
```

**Starting from scratch?** Copy the whole structure and skip to step 2:

```bash
cp -r claude-longrun/vault-skeleton/. your-vault/
```

See [`vault-skeleton/README.md`](vault-skeleton/README.md) for what to fill in and in which
order. **Adding this to an existing project?** Carry on below.

**1. Copy the pieces you want.**

```bash
cp -r claude-longrun/protocols   your-project/protocols
cp -r claude-longrun/templates   your-project/templates
cp -r claude-longrun/hooks       your-project/hooks
cp -r claude-longrun/.claude/skills/* your-project/.claude/skills/
```

**2. Write your `CLAUDE.md`.** Start from [`CLAUDE.md`](CLAUDE.md) in this repo — it is a
working template, not an example. Fill in the three blanks: your project's language, your
active project pointer, and your session-start read list.

**3. Wire the hooks.** Copy [`.claude/settings.example.json`](.claude/settings.example.json)
to your project's `.claude/settings.local.json` and replace `<PROJECT_ROOT>` with an
absolute path. Verify:

```bash
python hooks/session_start_pull.py
```

You should see a one-line report about `git pull`. That line lands in Claude's context at
every session start — which is the whole point.

**4. Create the two state files.**

```bash
cp templates/STATE.md your-project/STATE.md
echo '[]' > your-project/logs/corrections.json
```

**5. Start a session and say "let's continue".** If the protocol is wired correctly,
Claude reads state before it asks you anything.

Full walkthrough with the reasoning behind each step: [`docs/02-install.md`](docs/02-install.md).

---

## What's inside

```
protocols/          The three canonical documents. Read these first.
  session-protocol.md       start and end of a working session
  correction-protocol.md    how the model learns from your corrections
  orchestration-protocol.md control session ↔ background workers, verification levels

.claude/skills/     Slash commands that invoke the protocols
  session-close/            /session-close — intermediate save, day continues
  day-close/                /day-close     — full end-of-day ritual

hooks/              Determinism. Four short Python scripts, no dependencies.
  session_start_pull.py     git pull before anything is read
  session_end_reminder.py   detects close-out phrasing, injects the right mode
  guard_critical.py         hard-blocks edits to files you declare untouchable
  notify_telegram.py        pings your phone when Claude is waiting on you

templates/          STATE.md, session-log.md, adr.md, task.md, corrections.json

vault-skeleton/     The whole folder structure, empty and ready to copy

docs/
  01-pains.md              why each piece exists — the failure behind it
  02-install.md            15 minutes, step by step
  03-daily-loop.md         what a day actually looks like
  04-adapt.md              what to change, what to keep, what to write yourself
  05-folder-structure.md   the layout, and why numeric prefixes
  06-obsidian.md           running it in Obsidian: plugins, wiki-links, sync

CLAUDE.md           A working root CLAUDE.md you can fill in
```

---

## The two ideas that matter most

**State lives in files, not in context.** A session is disposable; `STATE.md` and the
session logs are not. When a conversation gets long or goes sideways, you close it and
open a fresh one — re-orientation costs about 15 KB and half a minute, because the state
was written down. This is the single change that makes month-long projects survivable.

**Discipline that depends on memory isn't discipline.** Anything that must happen every
time becomes a hook. `git pull` at session start is not a step in a checklist the model
might skip — it is a `SessionStart` hook that already ran before the model read anything.
The critical-file guard is not a rule in `CLAUDE.md` the model might rationalize around —
it is a `PreToolUse` hook that exits 2 and kills the tool call.

---

## What this is not

- **Not a framework.** Nothing imports anything. Delete half of it and the rest works.
- **Not a prompt collection.** The value is in the protocols and the boundaries, not in
  clever phrasing.
- **Not multi-agent maximalism.** The orchestration protocol spends most of its length on
  where agents *stop* being useful — visual debugging, unreproducible bugs, anything where
  verifying the answer costs more than producing it.
- **Not language-locked, but written by a non-English-first team.** Trigger words in
  `session_end_reminder.py` ship as English defaults with a documented localization block;
  the original runs on Ukrainian triggers.

---

## Status

Extracted and generalized from a private vault that has been in daily use for months. The
protocols here are the ones that survived contact with real work — several of them exist
because a specific failure cost a rollback, and the document says so.

Updated as new pains get closed. Issues and PRs welcome, especially "this broke on my
setup" reports.

## License

MIT — see [LICENSE](LICENSE).
