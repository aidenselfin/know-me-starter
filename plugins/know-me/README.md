# know-me

Makes Claude read **your intent** and get less wrong over time. know-me finds the moments you told Claude "no, that's not it" in past conversations (only after you agree), lets you pick which rules are right, and shows a blind before/after on your own question. It also gives Claude a small set of working rules that hold for most people and recalls only the notes about you that matter for each prompt. Plain Markdown plus short Python scripts: no server, no database, no packages.

Full docs, Korean README and source: <https://github.com/aidenselfin/know-me-starter>

## Install

```
/plugin marketplace add aidenselfin/know-me-starter
/plugin install know-me@know-me-starter
```

Requires Claude Code 2.1.275+ and `python3`. Then run `/know-me:start`, or just talk: the start card appears once after your first answer. You write nothing. Agree or decline, pick the rules that are right, pick the better of two answers.

## Skills

| Skill | Use it to |
|---|---|
| `/know-me:start` | Start, start over, import ChatGPT or claude.ai history, erase |
| `/know-me:model-me` | Be interviewed so Claude learns how you decide |
| `/know-me:tune-me` | Apply a correction ("that's not what I meant") or new data |
| `/know-me:interview-me` | Pin down what you want before building something |
| `/know-me:aha` | Get the angle you were not standing at |
| `/know-me:co-write` | Write long pieces in your voice without invented experiences |
| `/know-me:reader-check` | Read a draft as the reader and cut what loses them |
| `/know-me:study` | Learn something instead of being handed the answer |

## What runs, what it reads and writes

| Hook | Runs | Reads | Writes |
|---|---|---|---|
| `SessionStart` | `scripts/recall.py --session-start` | `~/.claude/know-me/me/{purpose,reading,core,intent-dictionary}.md` | a session marker in `~/.claude/know-me/.sessions/`; after a plugin update, refreshes template files you never edited |
| `UserPromptSubmit` | `scripts/recall.py` | your prompt, `~/.claude/know-me/me/propositions.md`, `now.md`; number and size of past conversation files; once you have started and your message corrects Claude, the end of this session's transcript | first run: copies `templates/` into `~/.claude/know-me/`; `state.json` (holds your first question, secrets masked, until the comparison is done) and session markers there; `data/moments.jsonl` (the correction, your question, the end of the answer) |
| `PreToolUse` on `AskUserQuestion` | `scripts/start.py --pre` | know-me cards only: the card, `data/moments.jsonl` | `state.json` |
| `PostToolUse` on `AskUserQuestion` | `scripts/start.py --post` | know-me cards only: your answer; **after you agree**, up to the 200 newest conversations in `~/.claude/projects/` | `data/moments.jsonl`, `data/proof.jsonl`, confirmed rules in `me/propositions.md`; runs `claude -p` twice for the comparison |
| `Stop` | `scripts/search_gate.py` | this session's transcript (to count searches and opened pages) | nothing |

- **Network:** the scripts open no connection themselves. What the hooks print is added to your prompt and goes to your model provider like any other text: after you agree, that includes at most 16 short excerpts of past conversations with secrets masked. The comparison calls your own `claude` command twice (your plan, your provider).
- **Masking** goes by shape (keys, passwords, emails, phone and ID numbers) and can miss some.
- **Erase:** say "forget everything in know-me", or run `scripts/start.py forget` (`--all` for the whole profile).
- **Your data:** plain text in `~/.claude/know-me/` (follows `CLAUDE_CONFIG_DIR`; override with `KNOW_ME_HOME`). It is outside the plugin folder, so updates never overwrite it and uninstalling leaves it in place. Delete the folder to remove everything.
- **Stop hook:** if a question needs outside facts but nothing was opened this turn, it asks Claude once to search and read sources before answering. At most once per turn.
- `scripts/collect.py` runs only when you ask `/know-me:tune-me` to import your own past messages. It reads local files and prints to stdout.

Don't store passwords, keys, ID numbers or other people's private details in your profile.

## License

[MIT](LICENSE)
