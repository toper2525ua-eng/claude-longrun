---
type: protocol
name: orchestration-protocol
scope: ways-of-working
tags: [orchestration, workflow, verification, context-hygiene, task-intake]
---

# Orchestration protocol — control session ↔ background workers

> The control session **directs**, background workers **execute**. Goals: the owner never
> waits, context is spent deliberately, and the boundary of what an agent may be trusted
> with is written down rather than rediscovered.

Most of this document is about where delegation *stops* being useful. That emphasis is
deliberate and expensive to have learned.

## Roles

- **Control session** (owner ↔ agent) — kept **light**. Direction, clarification, decisions,
  summaries. Heavy work does not happen here.
- **Worker** (background agent) — executes one concrete task, self-checks, and **writes a
  report to a file**. Its heavy context never enters the control chat.

## Intake — receiving a task (before any work)

A request from the owner is turned into a five-field brief:

| Field | Meaning |
|---|---|
| **Goal** | one sentence — what changes for the user or the system |
| **Done when** | a checkable criterion: test green / field present in state / owner sees X |
| **Scope / non-scope** | what we touch; what we explicitly do not |
| **Forks** | max 2–3 questions to the owner, **in prose**, and only ones that change the route or the result |
| **Route** | myself / worker(s) with a playbook / by hand without agents (see "The boundary") |

Ask only what is missing to choose a route — this is not a questionnaire. Once the brief is
confirmed, it goes into a TASK file and work begins. The chat stays a thin dispatcher.

### Clarify scan — an explicit step before confirming the brief

A separate named step between "heard the task" and "brief ready". Four classes of ambiguity,
each one derived from a real correction:

1. **Mode:** does the task cross the line between meta-system work and a real product
   feature? Name the fork on its own line and wait for a choice.
2. **Trap words in UX** ("centered", "between the blocks", "like it was") → give options or
   an ASCII sketch *before* writing code.
3. **Two readings of scope:** the phrasing reads both narrowly and broadly (one button ↔ the
   whole screen)? Name what you chose *and* what you rejected.
4. **Is "done when" measurable?** "nicer / better / the way it should be" → ask for
   specifics, or propose your own criterion for confirmation.

Two rules for the scan: (a) if you find no forks, **say so explicitly** — the scan must
visibly happen rather than be silently skipped; (b) the owner's answers get written into the
brief/TASK file, not left in chat.

### Expect-trouble brief — mandatory for high-risk tasks

A task classified **high-risk** (money / data migrations / security) extends the intake
brief with a table of anticipated failures. This applies regardless of who executes — worker
or control by hand. Ordinary tasks skip it.

| Step (≤5) | Success signal — what I will SEE | Most likely SILENT failure → counter-move | Tripwire: stop and flag if… |
|---|---|---|---|

Rules:

- **The success signal must be observable** — a named test green, a line in the ledger, a
  log entry. "It works" is not a signal.
- **If you cannot name the most likely failure of a step, the step lacks facts.** Go read
  the code at `file:line` before starting. A guess here is the whole problem in miniature.
- **A tripwire firing means STOP and report.** Not "let me try one more thing".
- The brief goes into the TASK file and, together with the diff, becomes the input to the
  skeptic — whose job is to refute the counter-moves you claimed.

## Handing a task to another session

When another session executes, the brief is issued as a **copy-paste-ready prompt in a
single code block**. Requirements:

- **Self-contained** — it must survive a clean window: no references to "as we discussed",
  everything needed is inside.
- **Facts gathered before the prompt is written**, not guessed: code map → config/docs →
  grep → `file:line`; where possible, production evidence via read-only tooling.
- **Structure:** context + facts (`file:line`) · task · scope/non-scope · **forks for the
  owner, in prose, before any code**, with a recommendation · adversarial tests · a
  hand-off checklist · a requirement that the report include a **git inventory** (explicit
  `add`, never `-A`).
- **Financial numbers always carry check-sums computed programmatically by the project's own
  code.** Manual arithmetic lies: in one live case a hand-summed balance was off by tens of
  thousands of units — caught by a programmatic check *before* delegation, which is the only
  reason it is an anecdote rather than an incident.
- After "deployed", an **independent verification pass**: diff against scope · own test run ·
  CI on the head sha · health endpoint · production logs · a read-only database slice. A
  forwarded report from another session is a *trigger* for verification, not a substitute.

## Routing — who gets which task

- **Control does it itself:** small things (~≤30 min, 1–2 files), hot fixes, and everything
  inside the "by hand" boundary below. **Money is an exception to the size rule:** anything
  touching payout logic or monetary formulas is done by control, regardless of size.
- **One worker:** mechanical or structured single-layer work, **from ~30 minutes to half a
  day**, with an objective pass criterion (test / compile). Grey cases ("I'd enjoy doing
  this myself", "this is core") → decide **in favour of the worker**; control stays light.
  A cold agent will happily route a four-hour task into "do it myself".
- **Several workers in parallel:** only when the pieces are in different layers and **do not
  touch the same files** — separate them by file during decomposition. Parallel code workers
  each get their own git worktree; control does the merge. **Agent count comes from the
  structure of the task, not from a quota.**
- Orchestration is **flat**: control → workers. A worker does not spawn its own agents.
- **Token sensitivity:** every worker pays its own orientation cost (~15–40 KB of reading).
  Small things are cheaper in the control chat.

## TASK file — the coordination point (reports do not go to chat)

`projects/<project>/TASKS/YYYY-MM-DD-<slug>.md`, status in frontmatter:
`intake → running → review → done`.

- **Control creates:** the brief, a decomposition table (piece · executor · playbook ·
  files), and an empty anchor `<!-- report:<agent-slug> -->` per worker.
- **Each worker writes into its own anchor:** what it did · self-check against the playbook ·
  the actual test count · open questions for the owner. Into chat it returns 2–3 lines and a
  link.
- **Verification and control's decision** also go into the file. Full audit trail, light chat.
- At session end each TASK of the day is one line in the session log.
- Guardrail: two workers never write to the same code file and never edit another's anchor.

## Verification — three levels

1. **Free (always):** the worker's own checklist pass plus tests / compilation / syntax check.
2. **Review gate (always):** control reads the diff and the report before deploying.
3. **Skeptic (selective):** a read-only agent, **only** for money / migrations / security.
   Its prompt is "try to **refute** this / try to break it" — never "confirm this". If the
   skeptic is unsure, treat it as **not passed**. The skeptic has no write tools; control
   transcribes the verdict.

**Visual output is verified by the owner**, not by an agent. Confidently-wrong agent
diagnosis has already cost a rollback more than once.

### GO report: Verified vs Assumed

Any request for a go-ahead on a gated task contains:

- **Verified:** each item = WHAT + HOW it was checked (command, test, log line, screenshot).
- **Assumed:** each item = WHAT + WHY it seems safe + what would disprove it. An empty
  Assumed section means "I didn't look", not "everything is verified".
- **Tripwires:** none fired / X fired → how it was resolved.
- Banned without a matching Verified item: "should work", "it started", "looks fine".

### Contrarian round for decisions

A non-trivial ADR (architecture, a new mechanism, a change to a protocol) goes through **one
adversarial round before acceptance**: a read-only agent receives the draft and argues that
the decision is bad or unnecessary. Four lines of attack: what it does *not* solve · what
breaks in a month or two · what existing thing does this more cheaply · the cost of the base
case, doing nothing. The verdict (DO / DON'T / DIFFERENTLY) becomes a line in the ADR.
Small, obvious decisions skip the round — same logic as the risk tiers: ritual only where the
cost of being wrong is high.

The skeptic attacks **code**; the contrarian attacks **decisions**.

## The boundary — what a worker may do, and what it may not

> Codified from empirical failure: workers **twice** produced confident, wrong diagnoses that
> cost a rollback. Once by insisting a local preview reproduced a bug it did not; once when
> eight agents jointly misdiagnosed a platform-specific black screen and the fix had to be
> reverted with git.

- ✅ **To a worker — tasks with an OBJECTIVE pass criterion:** large mechanical assemblies,
  refactors, structured front-end work against a playbook, code generation that must pass a
  test or compile. Checking the verdict is cheap and unambiguous.
- ❌ **Control, by hand (never a worker):** visual debugging, unreproducible or
  platform-specific or compositing bugs, and any "why doesn't this work" diagnosis. The
  agent gives a **confident but wrong** answer while verification is expensive (deploy, then
  look at a photo) — worst possible ratio. Method instead: backend logs (not on-screen
  overlays) + a fast `git` revert to the last known good + reuse of a component already
  proven, rather than inventing a new one.
- **Rule of thumb:** if you can check the worker's verdict with a test or a build in
  seconds → worker. If checking means "deploy it and look at a screenshot" → do it yourself.

## Worker guardrails — runtime

> Decomposition rules (separate files, worktrees, anchors) are above. These four are things
> that must happen *during* work, each one from a failure that actually occurred.

1. **Live tree during a commit.** While a worker is running in a repo, control does **not**
   commit to that repo. Commit only once the worker has finished or been stopped, or if it
   works in a worktree. Feature commits use an **explicit file list from the TASK scope,
   never `git add -A`** — the tree may contain a worker in flight, an editor's auto-commit,
   or the owner's untracked files. *Live case: `add -A` merged two unrelated workstreams
   into one commit and had to be unpicked with `reset --soft`.*
2. **Foreign changes are inventory, not cleanup.** A worker that sees unrelated changes in
   `git status` at startup does **not** touch them and does **not** "tidy up" — it names
   them in its report. Control decides their fate separately.
3. **Runaway scope.** The brief always contains a non-scope; the worker's report must contain
   a git inventory of files touched. At review, control compares `git status`/diffstat
   against the TASK scope. A file outside scope is a review finding — revert it or open a
   separate TASK, not "well, it's already done". A second worker starts only after checking
   for overlap in the `files` column; unavoidable overlap → run sequentially or use worktrees.
4. **A bad deploy is stabilized BEFORE it is diagnosed.** `git revert` → push → the same
   CI + health check → then read logs and inspect state. Find the cause *after* returning to
   a working state, by binary toggling, not by deduction from a stack trace.

## The cycle

1. Owner gives direction → **intake brief** → unclear points asked in prose, forks named as
   options.
2. Brief confirmed → **TASK file** (brief + decomposition + report anchors) → **workers
   launched in the background**.
3. While workers grind, **the control chat is free**: the owner writes, the agent answers,
   progress is polled, clarifications are sent, a bad run is stopped and relaunched. The
   owner never waits half an hour.
4. Worker finishes → **report into its anchor**, 2–3 lines into chat → verification by level
   → control summarizes for the owner with a link.
5. **Deploy:** while the setup is new, the worker writes code and self-checks but **control
   deploys** (review gate). Once it stabilizes, workers deploy themselves.

## System scaffolding (hooks)

Deterministic discipline that does not depend on the model remembering — see
[`../hooks/`](../hooks/):

- **SessionStart** runs `git pull` itself. Step 0 is no longer a matter of memory.
- **PreToolUse** physically blocks edits to declared critical files (exit 2).
- **UserPromptSubmit** detects session-end phrasing and injects the correct mode.
- **Notification** pings the owner's phone when Claude is waiting for input or asking for a
  permission — relevant once you juggle two or more sessions and stop watching windows.

## Context hygiene

- Heavy working context stays **in the worker**; only the summary enters the control chat.
- Control chat has grown large, or the work moved to a new logical block → **close it, open a
  fresh session.** Re-orientation costs ~15 KB and three files via the NOW block. Details of
  the past live in `SESSIONS/` and are not dragged along by default.

## End of day is manual

The owner says "let's close the day". The canonical step list is in
[`session-protocol`](session-protocol.md) — not duplicated here.

## Learning from real work

- **Inline:** doing the same thing a second or third time → propose codifying it into a skill
  or a doc.
- **End of day:** a scan for "what repeated → 1–2 candidates".
- Codify **sparingly** — only what actually recurs. A protocol written for a hypothetical is
  a protocol nobody follows.
