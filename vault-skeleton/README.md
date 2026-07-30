# vault-skeleton

An empty, ready-to-copy version of the folder structure described in
[`../docs/05-folder-structure.md`](../docs/05-folder-structure.md).

```bash
cp -r vault-skeleton/. your-vault/
cd your-vault
cp ../claude-longrun/CLAUDE.md            ./CLAUDE.md
cp ../claude-longrun/protocols/*.md       ./90-System/Skills/
cp ../claude-longrun/templates/*.md       ./90-System/Templates/
cp -r ../claude-longrun/hooks             ./scripts/hooks
mkdir -p .claude/skills
cp -r ../claude-longrun/.claude/skills/*  ./.claude/skills/
```

The protocols and templates are **not** duplicated inside this skeleton on purpose — they
live in one place (`protocols/`, `templates/`) so an update never has to be made twice.
`90-System/Skills/` and `90-System/Templates/` ship empty for you to copy into.

Then fill in, in this order:

1. **`90-System/USER.md`** — who you are, what you are working on, what the agent must not do
2. **`90-System/PROJECTS_INDEX.md`** — your projects, exactly one marked `active`
3. **`20-Projects/<slug>/STATE.md`** — rename `example-project`, write the NOW block by hand once
4. **`CLAUDE.md`** — the read list, pointing at the filenames you actually kept

Everything else fills itself as you work. Delete any folder you do not need — nothing here
imports anything, and an empty folder you never open is worse than a missing one.

Empty folders carry `.gitkeep` because git does not track directories. Delete those once real
files land.
