# know-me-starter

[한국어](README.ko.md)

A small file-based harness that makes your AI coding agent read **your intent**, and get less wrong over time. Plain Markdown plus two Python scripts. No server, no database, no packages.

## 3-minute quickstart

Requirements: [Claude Code](https://claude.com/claude-code) (CLI or desktop) and `python3`.

1. Get this folder (clone or download) and open Claude Code **inside it**. Approve the hook if asked.
2. Want English? Do this first: `cp -r en/me/* me/` (it overwrites `me/`, so run it before the files hold anything of yours). `me/` is Korean by default.
3. Just ask something. The defaults already apply.
4. When you have 10–30 minutes, type `/model-me`. It interviews you one question at a time and turns the defaults into *your* rules. Stop any time.

Check the hook: `python3 tools/recall.py "the same bug showed up again"` (after step 2; before it, try a Korean sentence).

## Why smart defaults?

An empty "about me" template asks you to write rules before you know what they should be, so it stays empty. A copy of someone else's profile is wrong in ways you can't see. This starter sits between:

- **Working rules** that hold for most people: search before answering changeable facts, verify before saying "done", don't ask what can be decided, no flattery.
- **15 starter propositions** at confidence `0.6`, tagged `#default`. Low enough to be treated as hypotheses, useful on day one.
- **An intent dictionary**: what "is there another way?" or "just do it" usually asks for.

Every default is yours to overwrite. Confirmed ones rise to 0.9 and lose the tag; wrong ones get rewritten or deleted.

## How the loop works

```
ask → hook attaches related propositions → answer
                                            ↓ wrong? "that's not what I meant"
        /tune-me rewrites the rule  ←  me/misreads.md gets one line
```

A contradicted rule is not just down-weighted: it is rewritten **with a condition** ("A when X, B when Y") and the old sentence is kept.

| Path | Role |
|---|---|
| `CLAUDE.md` / `AGENTS.md` | Entry points (Claude Code / other agents) |
| `me/purpose.md`, `reading.md`, `core.md` | Always loaded: goal, working protocol, key judgments |
| `me/intent-dictionary.md` | Always loaded: phrasing → intended answer |
| `me/propositions.md` | Who you are, one line each; only related lines are loaded |
| `me/memory.md`, `me/now.md` | Facts (on demand), today's situation (attached for 24h) |
| `me/misreads.md` | Log of misreadings |
| `tools/recall.py` | Prompt hook (`--test` for a self-check) |
| `tools/collect.py` | Optional: gather your own past messages for `/tune-me` |

| Skill | Use it to |
|---|---|
| `/model-me` | Be interviewed so the model learns how you decide |
| `/tune-me` | Apply corrections and new data |
| `/interview-me` | Pin down what you want before building something |
| `/study` | Learn something instead of being handed the answer |

`model-me`, `tune-me` and `study` are written in Korean; they instruct the agent to talk in your language.

## Korean / English

Korean is the default. English versions of every `me/` file live in `en/me/`:

```bash
cp -r en/me/* me/     # switch to English (overwrites me/)
git checkout -- me/   # back to the shipped Korean files (discards your changes)
```

## Other agents

Point your agent at `AGENTS.md`. The automatic hook and slash commands are Claude Code features; elsewhere the agent runs `recall.py` and reads the skill files as instructed.

## Use it in every project (optional)

Add to `~/.claude/CLAUDE.md`, adjusting the path:

```markdown
@~/know-me-starter/me/purpose.md
@~/know-me-starter/me/reading.md
@~/know-me-starter/me/core.md
@~/know-me-starter/me/intent-dictionary.md
In the files above, `me/` and `tools/` mean the folders inside ~/know-me-starter.
```

Add the `UserPromptSubmit` hook from `.claude/settings.json` to `~/.claude/settings.json`, replacing `$CLAUDE_PROJECT_DIR` with the absolute path. Copy or symlink `.claude/skills/*` into `~/.claude/skills/`.

## Privacy

- Your profile is plain text in this folder. The scripts make no network calls. What the agent loads is sent to your model provider like any other prompt.
- **`me/` is tracked by git.** Once it describes you, do not push it to a public repository. Remove the remote (`git remote remove origin`) or use a private one.
- `data/`, `learning/` and `me/archive/` are git-ignored.
- Don't store passwords, keys, ID numbers, other people's names, or health/financial details.

## Credits

- `interview-me` skill: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT), unmodified.
- Ideas behind `model-me`: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), [personal-context-portfolio](https://github.com/nlwhittemore/personal-context-portfolio), the Critical Decision Method (Klein et al.) and the Repertory Grid (Kelly).
- Confidence-scored propositions: inspired by the GUM (General User Models) research.

## License

[MIT](LICENSE). To turn it off, delete `CLAUDE.md` and `.claude/settings.json`.
