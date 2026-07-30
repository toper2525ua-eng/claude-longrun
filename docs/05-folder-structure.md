# Folder structure

The protocols reference files by role — "the state file", "the session log", "the corrections
log". This document is the concrete layout those roles map onto in the original, and the
reasoning behind the parts that are not arbitrary.

A ready-to-copy empty skeleton lives in [`../vault-skeleton/`](../vault-skeleton/).

---

## The layout

```
00-Inbox/                  unprocessed input — links, notes, anything not yet triaged
  queue.md                 the one file checked at session start

10-Knowledge/              durable, non-project knowledge
  INDEX.md                 generated catalogue: every note as one line
  Articles/                distilled from articles
  Videos/                  raw/ transcripts kept whole · processed/ distillations
  Tools/                   one card per tool, with backlinks to every mention
  Patterns/                reusable approaches, not tied to one project
  Domains/                 subject areas

20-Projects/               one folder per project
  <slug>/
    README.md              what this project is
    STATE.md               live state — the NOW block lives at the top
    IDEAS.md               features not being built yet
    SESSIONS/              YYYY-MM-DD.md, one per session
    DECISIONS/             NNN-slug.md — ADRs
    TASKS/                 YYYY-MM-DD-slug.md — worker coordination files

30-Daily/                  daily notes
  failures/                things that went wrong, kept deliberately

40-Questions/              cached answers to "what do I know about X"

50-Ideas/                  cross-project ideas, new products, personal
  HUB.md                   views over the idea cards
  Sandbox/                 half-formed sketches

90-System/                 the machinery
  USER.md                  who the owner is, active phases, explicit non-goals
  CONTEXT.md               the current focus — changes weekly
  PROJECTS_INDEX.md        every project, exactly one marked active
  architecture.md          the static structural model
  GLOSSARY.md              terms and abbreviations
  Logs/                    corrections.json · events.md
  Skills/                  the protocols (session, correction, orchestration)
  Templates/               STATE, session-log, ADR, TASK, and note types
  Views/                   dataview dashboards
  playbooks/               how to do recurring work in a specific codebase

_archive/                  replaced notes, dated. Never deleted.
scripts/                   automation · hooks/ subfolder for the Claude Code hooks
.claude/                   skills/ · agents/ · settings.local.json
CLAUDE.md                  rules — loaded every session
HOME.md                    the dashboard you land on
```

---

## Why numeric prefixes

The choice was between semantic names (`Inbox/`, `Knowledge/`, `Projects/`) and numeric
prefixes with a step of ten.

Semantic names sort alphabetically, which scatters them into a meaningless order —
`Daily`, `Inbox`, `Knowledge`, `Projects`, `Questions`, `System`. Nothing about that ordering
tells you what is upstream of what.

Numeric prefixes sort into the actual flow of information: **input → knowledge → work →
system**. And the step of ten leaves room to insert a folder later without renaming anything
— `15-People` slots between Knowledge and Projects, `50-Ideas` was added months in without
touching a single existing path.

The cost is longer wiki-links: `[[20-Projects/acme-app/README]]` rather than
`[[Projects/acme-app/README]]`. In practice that is invisible, because links are autocompleted.

Subfolders inside `10-Knowledge/` keep semantic names — the ordering there carries no meaning,
so a prefix would be noise.

> If you end up with ten or more top-level folders, the grouping needs rethinking rather than
> more numbers. Seven is comfortable.

---

## The parts that are load-bearing

Most of this is preference. Four things are not:

**`STATE.md` per project, with the NOW block at the top.** This is the file the session
protocol contracts against. One per project, not one global — a global state file becomes a
merge conflict the moment two projects move in the same week.

**`SESSIONS/` as dated files, never one appended log.** A single growing log cannot be read
selectively; the light start needs "today's logs" to be a cheap filesystem query, not a search
through a 5,000-line file.

**`DECISIONS/` inside the project, not centralized.** An ADR is only meaningful next to the
thing it decided about. A global `decisions/` folder turns into an archive nobody opens.

**`_archive/` instead of deletion.** Replacing a note moves the old one aside with a date.
This costs nothing and has repeatedly turned out to matter — the rejected approach is often
what you need when the accepted one fails.

---

## The index

`10-Knowledge/INDEX.md` is a generated catalogue: every knowledge note as one line with a
one-sentence description. Lookups read *that* first instead of grepping the whole base — one
file read instead of a search across hundreds.

**Generate it with a script; never maintain it by hand.** A hand-written index drifts within
two weeks, and a drifted index is worse than none, because it is trusted. The generator walks
the folders, reads frontmatter and the first line of each note, and rewrites the file. Any
manual edit is overwritten by design, and that is the correct behaviour.

---

## Adapting

Rename anything. Flatten anything. The protocols care about roles, not paths — if your
`STATE.md` is `docs/status.md`, update the read list in `CLAUDE.md` and everything still works.

Two structural warnings from experience:

- **Do not merge `SESSIONS/` into `STATE.md`.** They have opposite lifecycles: state is
  rewritten, logs are appended and never touched again. Merging them means either losing
  history or letting the state file grow until nobody reads it.
- **Do not put project state inside the code repo** if you also have a notes repo. Splitting
  state across two git histories means two `git pull`s, two chances to be stale, and eventually
  a state file that describes a commit from the other repo. Home base holds the state; code
  repos hold code.
