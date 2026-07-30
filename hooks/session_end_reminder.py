#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UserPromptSubmit hook — detect close-out phrasing and inject the correct mode.

The problem this solves: "let's wrap up" and "let's close the day" are different rituals —
one writes a log and a state update, the other archives stale content, distils the day's
lessons, and refocuses tomorrow. Left to the model, the two get conflated, and you either
lose the end-of-day work or pay for the full ritual four times a day.

So the mode is decided by a regex, deterministically, and the reminder lands in context
before the model starts improvising. The model still echoes the chosen mode back to the
owner — a one-line confirmation that catches the rare misfire cheaply.

Localization: the two regexes below are the only language-specific part of this repo.
Replace them with your own phrasing. The originals ran on Ukrainian triggers; a working
example is at the bottom of this file.

stdout is injected into the session context. Always exits 0.
"""
import json
import re
import sys

# TRIGGERS — when to react at all (any "wrap up / save / close" phrasing).
TRIGGERS = re.compile(
    r"\b(session[- ]end|wrap (?:this )?up|wrapping up|let'?s close|close (?:the )?session|"
    r"save (?:this|the session)|we'?re done (?:for now|here)|end of day|that'?s it for today|"
    r"call it a day)\b",
    re.IGNORECASE,
)

# DAY_RE — phrases that mean the FULL end-of-day ritual, not just an intermediate save.
# Note it matches phrases, never the bare word "day" — "we worked all day" must not trigger it.
DAY_RE = re.compile(
    r"\b(close (?:out )?(?:the )?day|closing (?:the )?day|end of day|that'?s it for today|"
    r"call it a day|done for today)\b",
    re.IGNORECASE,
)

INTERMEDIATE = (
    "[hook] MODE = INTERMEDIATE session-end (the day continues). "
    "Step 0: run the session digest + drift check, and fix what the drift check finds now. "
    "Then: a log in SESSIONS/ + the NOW block in STATE.md + a git commit with an EXPLICIT "
    "file list (never -A). "
    "Do NOT touch CONTEXT/IDEAS, do NOT run codification proposals, do NOT close the day. "
    "Echo this back to the owner first: 'Understood: intermediate session-end, not closing "
    "the day.' The full ritual runs only on an explicit end-of-day phrase."
)

FULL = (
    "[hook] MODE = FULL (closing the day). "
    "Step 0: run the session digest + drift check. "
    "Then the complete session-protocol end ritual (steps 0-6), plus: archive stale content "
    "in STATE/CONTEXT, refocus the NOW block on tomorrow, and propose codifications — "
    "patterns that stabilized today and should become protocols or ADRs. "
    "Echo this back to the owner first: 'Understood: closing the day (full ritual).'"
)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except Exception:
        sys.exit(0)

    prompt = data.get("prompt") or ""

    # Service turns (task notifications and the like) can QUOTE trigger words verbatim.
    # React only to live owner text — a background-task notification that happened to
    # contain "closing the day" once switched the whole session into the full ritual.
    if prompt.lstrip().startswith("[SYSTEM NOTIFICATION") or "<task-notification>" in prompt:
        sys.exit(0)

    if TRIGGERS.search(prompt):
        print(FULL if DAY_RE.search(prompt) else INTERMEDIATE)
    sys.exit(0)


main()

# ---------------------------------------------------------------------------
# Localization example (the original Ukrainian triggers):
#
# TRIGGERS = re.compile(
#     r"\bзакінчуєм|закінчим|закінчили|session-end|збережемо|збережи|"
#     r"закриваєм|закрий сесію|закрий день|кінець дня|на сьогодні все\b",
#     re.IGNORECASE,
# )
# DAY_RE = re.compile(
#     r"закри\w*\s+день|закрий день|кінець дня|день закри|на сьогодні все",
#     re.IGNORECASE,
# )
#
# Note how DAY_RE requires a phrase ("close ... day") rather than the word "day" alone.
# That distinction is the entire value of this hook — get it wrong and every mention of
# the word "day" triggers a twenty-minute ritual.
# ---------------------------------------------------------------------------
