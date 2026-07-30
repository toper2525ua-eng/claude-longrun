#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PreToolUse hook — hard-block edits to files you declare untouchable.

exit 2 = the tool call is blocked; stderr is shown to the agent.

Why a hook rather than a rule in CLAUDE.md: a rule is something the model can reason its way
around ("the owner clearly wants this changed, so the rule must not apply here"). A
PreToolUse hook is not negotiable — the Edit never happens. Use it for the two or three files
where a wrong edit is genuinely expensive: payout/billing logic, migration runners, a
production credentials loader.

Config: set LONGRUN_GUARDED to a comma-separated list of path suffixes, e.g.

    LONGRUN_GUARDED="game/payout.py,db/migrate.py"

Matching is case-insensitive on the normalized (forward-slash) path, so a suffix like
"game/payout.py" blocks any absolute path ending in it.

Deliberate escape hatch: if the owner explicitly wants one of these files changed, they
temporarily remove the guard from settings and put it back afterwards. The friction is the
feature.
"""
import json
import os
import sys

DEFAULT_GUARDED = ()  # ship empty — an unconfigured guard should block nothing
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def guarded_suffixes() -> tuple:
    raw = os.environ.get("LONGRUN_GUARDED", "")
    items = tuple(s.strip().replace("\\", "/").lower() for s in raw.split(",") if s.strip())
    return items or DEFAULT_GUARDED


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except Exception:
        sys.exit(0)  # unparseable input — do not block

    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    path = str(ti.get("file_path") or ti.get("notebook_path") or "")
    norm = path.replace("\\", "/").lower()

    suffixes = guarded_suffixes()
    hit = next((s for s in suffixes if s in norm), None)

    if tool in WRITE_TOOLS and hit:
        sys.stderr.write(
            f"BLOCKED by guard_critical hook: `{hit}` is on the critical-file list — "
            "edits are disabled at the tool level, not by convention. "
            "If the owner explicitly asked for this change, they must temporarily remove the "
            "entry from LONGRUN_GUARDED in .claude/settings.local.json and restore it after."
        )
        sys.exit(2)
    sys.exit(0)


main()
