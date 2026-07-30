# Running this in Obsidian

Nothing here requires Obsidian — it is all plain markdown in a git repo, and it works fine
from any editor. But the original runs in Obsidian, and the combination is genuinely better
than either half: **the agent writes the files, you read and navigate them.**

This document is the setup that combination needs.

---

## Why the pairing works

Claude Code is excellent at writing structured markdown and terrible at showing you the shape
of what it wrote. Obsidian is the reverse. The division of labour that falls out:

| | Agent | You, in Obsidian |
|---|---|---|
| Session logs | writes | reads, skims history |
| `STATE.md` | rewrites at session end | glances at the NOW block |
| Notes and ADRs | creates, cross-links | navigates the graph, spots gaps |
| Index | regenerates | searches |
| Backlinks | maintains via wiki-links | *sees* them — the part terminal output cannot give you |

The one thing worth being explicit about: **the vault is optimized for the agent, not for
you.** That inverts a few normal Obsidian instincts, and the visualization convention in
`CLAUDE.md` is the clearest example — Mermaid over Excalidraw, because the agent reads *and
writes* Mermaid fluently while drawing formats are effectively write-only for it.

---

## Plugins that carry weight

Ordered by how much they matter to this system specifically, not by general popularity.

**Git** (by Vinzent03 — listed in Community plugins as just "Git")
The load-bearing one. Auto-commits the vault on an interval and pulls on startup, so the
agent's `git pull` at session start actually finds something, and your phone edits reach the
laptop. Without it you are committing by hand, which means you eventually stop.

> Set the auto-commit interval to ~10 minutes. Note the interaction with the orchestration
> protocol: an auto-commit can land *while a background worker is mid-edit*, which is exactly
> why commits use explicit file lists and never `git add -A`.

**Dataview**
Turns the structure into live views without any script: TASK files still `running`, projects
whose newest session log is over a week old, all `blocked-by: []` tasks that are ready. This
is where `90-System/Views/` earns its place. A drift check catches errors; dataview shows you
the shape.

**Templater**
Applies `templates/` with real dates filled in. The agent writes from templates too, but
when *you* create a note by hand you want the same frontmatter, or the note becomes invisible
to every query that filters on `type`.

**QuickAdd**
Capture without navigating. "Idea → card in `50-Ideas/` with `status: spark`" as one hotkey.
The minimum-capture rule in the protocols only works if capture is genuinely instant.

**Omnisearch**
Full-text search that tolerates typos and inflection. Useful in a base with mixed-language
content, where the built-in search misses.

**Breadcrumbs** and **Strange New Worlds**
Navigation over the link structure, and inline backlink counts — you see that a note is
referenced from six places without opening the backlinks pane. Both make the cross-linking
discipline visible, which is what makes you keep doing it.

**Find unlinked files**
Hygiene. Orphans are usually notes the agent created and never linked from an index — a
signal that a skill has a gap, not just a stray file.

**Homepage**
Opens `HOME.md` on launch instead of whatever you had open last. A small thing that
consistently orients you faster.

**Auto Note Mover**
Routes notes into folders by frontmatter or tag. Useful once inbox volume is real; skip it
until then.

---

## Wiki-links vs markdown links

The vault uses `[[wiki-links]]`. They are shorter, autocomplete well, and Obsidian keeps them
intact when files move.

**The tradeoff to know before committing to them:** wiki-links are an Obsidian convention.
They render as literal text on GitHub and in most other markdown viewers. That is fine for a
private vault and wrong for a public repo — which is exactly why this repo uses relative
markdown links throughout, even though its source used wiki-links.

If you plan to publish parts of your vault, decide early. Converting later is mechanical but
touches every file.

---

## Frontmatter is the query layer

Every note starts with YAML. Minimum:

```yaml
---
type: video|article|tool|project|adr|session|question|idea
created: 2026-07-30
tags: [tags]
---
```

`type` is what every dataview query filters on. A note without it is not "less organized" —
it is *invisible* to every view you have built. The drift check should verify frontmatter
exists and parses; it is the cheapest check with the highest catch rate.

---

## Sync across devices

Everything downstream — the agent's `git pull` at session start, the session logs chaining
across days — assumes the repo is current. If sync is unreliable, the whole system quietly
degrades into "state files that describe last Tuesday".

**The minimum that works:** Obsidian Git with auto-commit and auto-pull on every machine you
use, against any hosted git remote. That covers a laptop-and-desktop setup completely.

**If you also capture from a phone**, the options are a mobile git client, or an always-on
machine holding the origin with a chat bot committing straight into the repo. The second is
considerably more infrastructure than most people need — worth it only once phone capture is
something you actually do daily.

---

## What to ignore in git

```gitignore
.obsidian/workspace.json     # which panes you had open — changes constantly, means nothing
.obsidian/graph.json         # graph view camera position
.trash/
```

Keep the rest of `.obsidian/` **in** git. Plugin configuration and hotkeys are worth having on
a new machine, and they change rarely enough not to be noise.
