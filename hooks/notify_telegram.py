#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notification hook — ping your phone when Claude is waiting on you.

Fires when Claude Code has been idle waiting for input (60s+) or is asking permission for a
tool call. Sends a short message to your own Telegram chat.

The case this exists for: once you run two or more sessions at a time (one dispatching, one
executing), you stop watching windows, and a session that quietly asked for permission
twenty minutes ago is pure dead time.

Fail-open by design: no secrets, no network, malformed input — silence and exit 0. A
notification hook must never be able to break a session.

Secrets: hooks/.env (gitignored), or plain environment variables:
    TG_BOT_TOKEN=123456:ABC...
    TG_CHAT_ID=123456789

Getting them: create a bot via @BotFather for the token; message your bot once, then read
your numeric id from https://api.telegram.org/bot<TOKEN>/getUpdates
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent / ".env"
THROTTLE_SEC = 60  # several permission prompts in a row = one ping per session per minute


def _load_env() -> dict:
    vals = {}
    try:
        if ENV_PATH.exists():
            for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    vals[k.strip()] = v.strip().strip('"').strip("'")
    except Exception:
        pass
    return vals


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}

    env = _load_env()
    token = os.environ.get("TG_BOT_TOKEN") or env.get("TG_BOT_TOKEN")
    chat_id = os.environ.get("TG_CHAT_ID") or env.get("TG_CHAT_ID")
    if not token or not chat_id:
        sys.exit(0)  # no secrets on this machine — stay quiet

    session = (data.get("session_id") or "")[:8]

    try:  # per-session throttle via a stamp file in TEMP
        tmp = os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp"
        stamp = Path(tmp) / f"claude_notify_{session or 'na'}"
        if stamp.exists() and time.time() - stamp.stat().st_mtime < THROTTLE_SEC:
            sys.exit(0)
        stamp.touch()
    except Exception:
        pass

    msg = data.get("message") or "Claude Code is waiting for you"
    cwd = os.path.basename((data.get("cwd") or "").rstrip("\\/")) or "?"
    text = f"{msg}\n{cwd} · session {session or '?'}"

    try:
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode(),
        )
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        pass  # network or TG down — a hook has no right to break the session
    sys.exit(0)


main()
