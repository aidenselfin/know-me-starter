# know-me

Helps Claude read **your intent** and get less wrong over time. know-me starts from a small set of working rules that hold for most people, recalls only the notes about you that matter for the request, and offers skills that interview you and rewrite those notes when Claude misreads you. It is plain Markdown: no scripts, no hooks, no server, no packages.

Full docs, Korean README and source: <https://github.com/aidenselfin/know-me-starter>

## Install and start

```
/plugin marketplace add aidenselfin/know-me-starter@directory
/plugin install know-me@know-me-starter
```

Then run `/know-me:model-me` for a 3-question, 2-minute quick start. After that, just talk to Claude: it calls `recall-me` when an answer depends on you.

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

## What it reads and writes

The plugin contains only instructions for Claude. It runs no code of its own. Claude reads and writes the files below with its normal tools, under your normal permission prompts.

| Skill | Reads | Writes |
|---|---|---|
| `recall-me` | `~/know-me/me/`, or the plugin's default rules if you have no profile yet | nothing |
| `model-me` | the same folder | your answers and the notes made from them, in `~/know-me/` |
| `tune-me` | the same folder, and any file of your own messages that you point it to | the notes you approve, in `~/know-me/` |
| `co-write` | your writing rules in the same folder | drafts and the writing rules learned from your edits, in `~/know-me/` |
| `aha` | the same folder | a short line on which angle helped, in `~/know-me/data/` |
| `study` | `~/know-me/learning/` | what you have not understood yet, in the same folder |

- **Network:** the plugin has no server and sends nothing anywhere itself. What Claude reads becomes part of your conversation, like any other text. The working rules do ask Claude to search the web when an answer depends on facts that change.
- **Your data:** plain text in `~/know-me/`, outside the plugin folder. Updates never overwrite it and uninstalling leaves it in place. Delete the folder to remove everything.
- **Optional always-on rules:** the quick start asks whether to add one line, `@~/know-me/me/core.md`, to your `~/.claude/CLAUDE.md`. It is added only if you say yes. Delete the line to turn it off.

Don't store passwords, keys, ID numbers or other people's private details in your profile.

## Privacy

[Privacy](https://github.com/aidenselfin/know-me-starter/blob/directory/plugins/know-me/PRIVACY.md): what is stored, where, and how to delete it.

## License

[MIT](LICENSE)
