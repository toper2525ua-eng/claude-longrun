#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SessionStart hook — pull the repo before the agent reads anything.

Why this is a hook and not a line in CLAUDE.md: step 0 of the session protocol must happen
every single time. If the repo is also written from another machine (a phone bot, a second
laptop, CI), reading a stale tree poisons the entire session — and the failure is silent.
A checklist item the model might skip is not good enough for that.

This hook's stdout is injected into the session context, so the agent can see that step 0
already happened.

Config: set LONGRUN_ROOT to the repo you want pulled. Defaults to the hook's own repo
(two levels up from this file), which is correct when hooks/ sits at the project root.

Never blocks the session: any failure prints an advisory line and exits 0.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("LONGRUN_ROOT") or str(Path(__file__).resolve().parents[1])
TIMEOUT_SEC = 40


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        r = subprocess.run(
            ["git", "-C", ROOT, "pull", "--ff-only"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=TIMEOUT_SEC,
        )
        out = (r.stdout or "").strip()
        if r.returncode == 0:
            if "Already up to date" in out:
                msg = "already up to date"
            else:
                msg = f"updated: {out.splitlines()[-1] if out else 'ok'}"
            print(f"[hook SessionStart] git pull ok — {msg}. Step 0 of the session protocol is done.")
        else:
            err = (r.stderr or "").strip()[:200]
            print(
                f"[hook SessionStart] git pull FAILED (`{err}`) — "
                "run `git pull --rebase --autostash` by hand before reading project state."
            )
    except Exception as e:  # git missing, timeout, not a repo — never break the session
        print(f"[hook SessionStart] git pull did not run ({e}) — do step 0 manually.")
    sys.exit(0)


main()
