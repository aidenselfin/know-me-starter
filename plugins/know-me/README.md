# know-me

Makes Claude read **your intent** and get less wrong over time. know-me gives Claude a small set of working rules that hold for most people, recalls only the notes about you that matter for each prompt, and offers skills that interview you and rewrite those notes when Claude misreads you. Plain Markdown plus three short Python scripts: no server, no database, no packages, no network calls.

Full docs, Korean README and source: <https://github.com/aidenselfin/know-me-starter>

## Install

```
/plugin marketplace add aidenselfin/know-me-starter
/plugin install know-me@know-me-starter
```

Requires Claude Code 2.1.275+ and `python3`. Then just talk to Claude. On the first session it offers a 3-question, 2-minute quick start (`/know-me:model-me`).

## Skills

| Skill | Use it to |
|---|---|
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
| `UserPromptSubmit` | `scripts/recall.py` | your prompt, `~/.claude/know-me/me/propositions.md`, `now.md` | first run: copies `templates/` into `~/.claude/know-me/`; `state.json` and the session marker there |
| `Stop` | `scripts/search_gate.py` | this session's transcript (to count searches and opened pages) | nothing |

- **Network:** none. The scripts never open a connection. What the hooks print is added to your prompt and goes to your model provider like any other text.
- **Your data:** plain text in `~/.claude/know-me/` (follows `CLAUDE_CONFIG_DIR`; override with `KNOW_ME_HOME`). It is outside the plugin folder, so updates never overwrite it and uninstalling leaves it in place. Delete the folder to remove everything.
- **Stop hook:** if a question needs outside facts but nothing was opened this turn, it asks Claude once to search and read sources before answering. At most once per turn.
- `scripts/collect.py` runs only when you ask `/know-me:tune-me` to import your own past messages. It reads local files and prints to stdout.

Don't store passwords, keys, ID numbers or other people's private details in your profile.

## License

[MIT](LICENSE)
