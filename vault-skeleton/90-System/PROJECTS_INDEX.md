---
type: system
updated: YYYY-MM-DD
---

# Projects

Exactly **one** project is `active` at a time. The session protocol reads this to know whose
`STATE.md` to load — two active projects means the start step is ambiguous and you get asked
every morning.

| Project | Status | What it is | State |
|---|---|---|---|
| `example-project` | active | _one line_ | [STATE](../20-Projects/example-project/STATE.md) |
| | paused | | |
| | done | | |

**Status values:** `active` · `paused` · `done` · `abandoned`

Keep `abandoned` rows. A project you stopped is information — usually the useful kind, and
the row costs one line.
