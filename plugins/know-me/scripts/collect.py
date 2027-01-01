#!/usr/bin/env python3
"""Collect only what you typed yourself (Claude Code history + ChatGPT / claude.ai exports). Runs locally, secrets masked.

Usage: mkdir -p ~/.claude/know-me/data && python3 collect.py [export.zip|conversations.json ...] > ~/.claude/know-me/data/utterances.jsonl
It holds raw personal text: do not share it. For corrections together with what the AI had said, use start.py.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
seen = {history.INTERRUPT}


def out(src, turns):
    for role, text, day in turns:
        if role == "user" and len(text) >= 4 and text not in seen:
            seen.add(text)
            print(json.dumps({"src": src, "ts": day, "text": history.redact(text)[:3000]}, ensure_ascii=False))


for p in reversed(history.history_files()):
    out("code:" + p.parent.name[-60:], history.read_code_file(p))
for f in sys.argv[1:]:
    for turns in history.read_export(f):
        out("chat", turns)
