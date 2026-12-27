#!/usr/bin/env python3
"""Collect only what you typed yourself (Claude Code history + claude.ai export). Runs locally.

Usage: mkdir -p ~/.claude/know-me/data && python3 collect.py [conversations.json ...] > ~/.claude/know-me/data/utterances.jsonl
It holds raw personal text: do not share it.
"""
import glob, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
HOME_PREFIX = re.sub(r"[^A-Za-z0-9]", "-", os.path.expanduser("~"))  # how Claude Code names project dirs


def text_of(c):
    if isinstance(c, str):
        return c
    if any(b.get("type") == "tool_result" for b in c):
        return ""
    return "\n".join(b.get("text", "") for b in c if b.get("type") == "text")


seen = set()


def out(src, ts, t):
    t = t.strip()
    if len(t) < 4 or t.startswith("<") or "[Request interrupted" in t or t in seen:
        return
    seen.add(t)
    print(json.dumps({"src": src, "ts": ts, "text": t[:3000]}, ensure_ascii=False))


# 1) Claude Code / Desktop "Code" tab (sub-agent and temp-dir sessions excluded)
for p in sorted(glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))):
    proj = os.path.basename(os.path.dirname(p))
    if "claude-mem-observer" in proj or "-var-folders-" in proj:
        continue
    with open(p, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain") or d.get("userType") not in (None, "external"):
                continue
            out("code:" + proj.replace(HOME_PREFIX, "~")[:60], d.get("timestamp"), text_of(d["message"]["content"]))

# 2) claude.ai export (conversations.json)
for f in sys.argv[1:]:
    with open(f, encoding="utf-8") as fh:
        for conv in json.load(fh):
            for m in conv.get("chat_messages", []):
                if m.get("sender") == "human":
                    t = m.get("text") or text_of(m.get("content", []))
                    out("chat:" + (conv.get("name") or "")[:40], m.get("created_at"), t)
