# Install

Fifteen minutes, no dependencies beyond Python 3 (which you have) and git. Nothing here
imports anything — every step is independently useful, so stop wherever it stops paying off.

---

## 0. Decide where this lives

Two working shapes:

**A — one repo, notes and code together.** Simplest. Good when the project *is* the notes,
or when the codebase is small enough that a `projects/` folder alongside it is not weird.

**B — a "home base" repo plus separate code repos.** You always open Claude Code from the home
base; the code repos are wired in through `additionalDirectories`. This is what the original
runs, with three code repos hanging off one base. It keeps project state, decisions and
session history in one place while code stays in its own repo with its own history.

If you pick B, read the last section of [`../CLAUDE.md`](../CLAUDE.md) — there is one
non-obvious trap: `additionalDirectories` grants **file access only**. It does *not* load the
other repo's `CLAUDE.md` or its skills. The external entrypoint has to be read explicitly, or
you will be working in that codebase without any of its rules loaded.

---

## 1. Copy the files

```bash
cp -r claude-longrun/protocols   your-project/protocols
cp -r claude-longrun/templates   your-project/templates
cp -r claude-longrun/hooks       your-project/hooks
mkdir -p your-project/.claude/skills
cp -r claude-longrun/.claude/skills/* your-project/.claude/skills/
```

---

## 2. Write your `CLAUDE.md`

Start from [`../CLAUDE.md`](../CLAUDE.md). Three things must be filled in:

- **your communication language** (one line, it matters more than you'd think)
- **where the active project is declared** — a `PROJECTS.md`, or just a line in `OWNER.md` if
  you have one project
- **the session-start read list** — the actual filenames in *your* layout

Keep it under ~200 lines. This file is paid for on every session; anything longer than a rule
should be a pointer to a file that gets read on demand.

**The one thing not to skip:** the session-start and session-end sections. They are what make
the protocols run at all — the rest of the file is preference.

---

## 3. Create the state files

```bash
mkdir -p your-project/projects/<slug>/{SESSIONS,DECISIONS,TASKS} your-project/logs
cp claude-longrun/templates/STATE.md your-project/projects/<slug>/STATE.md
echo '[]' > your-project/logs/corrections.json
```

Fill in the **NOW block** of `STATE.md` by hand, once. Three lines: what you are doing, which
branch and sha, what the next action is. After that it maintains itself at session end.

---

## 4. Wire the hooks

Copy [`../.claude/settings.example.json`](../.claude/settings.example.json) to
`your-project/.claude/settings.local.json` and replace every `<PROJECT_ROOT>` with an absolute
path.

`settings.local.json` is gitignored by convention — which is what you want. Hook *paths* are
machine-specific; hook *scripts* are not, and those live in `hooks/` under version control.
A new machine means recreating one JSON file, not rebuilding the system.

Test the one that matters:

```bash
python hooks/session_start_pull.py
```

Expected: one line reporting the `git pull` result. That exact line will land in Claude's
context at every session start.

The other three take stdin from Claude Code, so testing them means starting a session:

- `session_end_reminder.py` — say "let's wrap up" and check that Claude echoes back
  *intermediate* mode.
- `guard_critical.py` — see step 5.
- `notify_telegram.py` — see step 6 (optional).

### Windows notes

Forward slashes inside the `python "..."` argument work fine. Quote any path with spaces. If
`python` is not on PATH for the hook process, use the absolute interpreter path.

---

## 5. Choose your guarded files

Set `LONGRUN_GUARDED` in `settings.local.json` to a comma-separated list of path suffixes:

```json
"env": {
  "LONGRUN_GUARDED": "game/payout.py,db/migrate.py"
}
```

Anything on this list becomes impossible to edit through Claude — the tool call is killed
before it runs.

**Pick two or three.** The right candidates are files where a wrong edit is expensive *and*
the mistake would be quiet: payout and billing logic, migration runners, a production
credential loader. Guard twenty files and you will spend your time disabling the guard, which
teaches you to disable it reflexively — the exact habit the hook exists to prevent.

Verify it fires: ask Claude to add a comment to a guarded file. You should see the block
message rather than an edit.

---

## 6. Telegram notifications (optional)

Worth it once you run two or more sessions at a time and stop watching windows.

1. Create a bot: message `@BotFather`, `/newbot`, keep the token.
2. Message your new bot once, then open
   `https://api.telegram.org/bot<TOKEN>/getUpdates` and read your numeric chat id.
3. Write `hooks/.env` (already gitignored):

```
TG_BOT_TOKEN=123456:ABC...
TG_CHAT_ID=123456789
```

The hook is fail-open: no secrets, no network, bad input — silence and exit 0. It cannot
break a session, which is the only acceptable behaviour for a notification hook.

---

## 7. First real session

Open Claude Code in your project and say **"let's continue"**.

If it is wired correctly, Claude reads state *before* it asks you anything, and comes back
with something like:

```
Context restored.
Active project: <slug>
Last time:      <from the session log>
Next:           <from STATE.md>
```

Then work as usual, and at the end say **"let's wrap up"**. Check three things:

1. Claude echoed back **intermediate** mode (not the full ritual)
2. a session log appeared under `SESSIONS/`
3. the NOW block in `STATE.md` reflects where you actually stopped

If all three are true, the loop is closed and the system is running.

---

## What to skip

You do not have to adopt all of it, and adopting all of it on day one is a bad idea.

- **Only work solo in one session?** Take the session and correction protocols. Skip
  orchestration entirely.
- **No background workers?** Skip `templates/task.md` and the TASK-file machinery.
- **No money or migrations in the project?** Skip the skeptic level and the expect-trouble
  table. Keep the review gate.
- **Not writing ADRs yet?** Start anyway, but only for decisions you can imagine
  re-litigating. Two per month is a healthy rate; twenty is theatre.

The minimum useful subset is genuinely small: `STATE.md` with a NOW block, a session log per
session, the `SessionStart` pull hook. That alone closes pains 1 and 5.
