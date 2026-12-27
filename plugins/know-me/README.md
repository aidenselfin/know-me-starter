# know-me

Helps Claude read **your intent** and get less wrong over time. know-me starts from a small set of working rules that hold for most people, recalls only the notes about you that matter for the request, and offers skills that interview you and rewrite those notes when Claude misreads you. Plain Markdown plus two short Python scripts: no server, no hooks, no database, no packages, no network calls.

Full docs, Korean README and source: <https://github.com/aidenselfin/know-me-starter>

## Install and start

```
/plugin marketplace add aidenselfin/know-me-starter@directory
/plugin install know-me@know-me-starter
```

Requires Claude Code and `python3`. Then run `/know-me:model-me` for a 3-question, 2-minute quick start. After that, just talk to Claude: it calls `recall-me` when an answer depends on you.

## Skills

| Skill | Use it to |
|---|---|
| `/know-me:recall-me` | Load your rules and the notes related to this request (Claude also calls it by itself) |
| `/know-me:model-me` | Be interviewed so Claude learns how you decide |
| `/know-me:tune-me` | Apply a correction ("that's not what I meant") or new data |
| `/know-me:interview-me` | Pin down what you want before building something |
| `/know-me:aha` | Get the angle you were not standing at |
| `/know-me:co-write` | Write long pieces in your voice without invented experiences |
| `/know-me:reader-check` | Read a draft as the reader and cut what loses them |
| `/know-me:study` | Learn something instead of being handed the answer |

## What runs, what it reads and writes

The plugin has no hooks and no background process. Two scripts run only when a skill asks Claude to run them, under your normal permission prompts.

| Script | Run by | Reads | Writes |
|---|---|---|---|
| `scripts/recall.py` | `recall-me`, `model-me`, `tune-me` | `~/.claude/know-me/me/` and one short line about your request | first run: copies `templates/` into `~/.claude/know-me/`; `state.json` there; after a plugin update, refreshes template files you never edited |
| `scripts/collect.py` | `tune-me`, only when you ask it to import your own past messages | your local Claude Code history and any export file you name | nothing itself; the skill saves its output to `~/.claude/know-me/data/` |

- **Network:** none. The scripts never open a connection. What they print becomes part of your conversation and goes to your model provider like any other text.
- **Your data:** plain text in `~/.claude/know-me/` (follows `CLAUDE_CONFIG_DIR`; override with `KNOW_ME_HOME`). It is outside the plugin folder, so updates never overwrite it and uninstalling leaves it in place. Delete the folder to remove everything.
- **Optional always-on rules:** the quick start asks whether to add one line, `@~/.claude/know-me/me/core.md`, to your `~/.claude/CLAUDE.md`. It is added only if you say yes. Delete the line to turn it off.

Don't store passwords, keys, ID numbers or other people's private details in your profile.

## License

[MIT](LICENSE)
