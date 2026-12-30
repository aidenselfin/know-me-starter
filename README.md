# know-me

[한국어](README.ko.md)

A Claude Code plugin that makes Claude read **your intent** and get less wrong over time. Always-on working rules, a hook that recalls only the propositions about you that matter for each prompt, and skills that interview you and tune the profile. Markdown plus two small Python scripts. No server, no database, no packages. It runs on your own Claude subscription.

Want only the thinking and writing skills, with nothing stored? See [second-angle](plugins/second-angle/README.md) in this repository.

## Install (2 lines)

Requirements: [Claude Code](https://claude.com/claude-code) 2.1.275+ (CLI or desktop) and `python3`.

```
/plugin marketplace add aidenselfin/know-me-starter
/plugin install know-me@know-me-starter
```

Then just talk to Claude. The defaults apply from the first message, and on the first session Claude offers a **3-question, 2-minute quick start** (`/know-me:model-me`) that turns the defaults into *your* rules. Say no and it stops asking after a few sessions. Interviews can be stopped any time.

## Where your data lives

Your profile is created on first use in **`~/.claude/know-me/`** (`me/` rules and propositions, `data/` logs, `learning/` notes), in Korean or English depending on your first message. It is outside the plugin folder, so **plugin updates never overwrite it** and uninstalling the plugin leaves it in place. A rule file you never edited is refreshed to the newest default on update; one you edited is left alone. Change the location with the `KNOW_ME_HOME` environment variable. Switch the language of unedited files: `python3 <plugin>/scripts/recall.py --lang en`.

## Why smart defaults?

An empty "about me" template asks you to write rules before you know what they should be, so it stays empty. A copy of someone else's profile is wrong in ways you can't see. This sits between:

- **Working rules** that hold for most people: search before answering changeable facts, verify before saying "done", don't ask what can be decided, no flattery.
- **15 starter propositions** at confidence `0.6`, tagged `#default`. Low enough to be treated as hypotheses, useful on day one.
- **An intent dictionary**: what "is there another way?" or "just do it" usually asks for.

Every default is yours to overwrite. Confirmed ones rise to 0.9 and lose the tag; wrong ones get rewritten or deleted.

## How the loop works

```
ask → hook attaches related propositions → answer
                                            ↓ wrong? "that's not what I meant"
        /know-me:tune-me rewrites the rule  ←  misreads.md gets one line
```

A contradicted rule is not just down-weighted: it is rewritten **with a condition** ("A when X, B when Y") and the old sentence is kept.

| Hook | What it does |
|---|---|
| `SessionStart` | Loads the four always-on files (`purpose`, `reading`, `core`, `intent-dictionary`) once per session and again after `/compact`. |
| `UserPromptSubmit` | First run: creates `~/.claude/know-me/`. Every prompt: attaches the related propositions, one-line reminders for repeated failures, today's situation (`now.md`). |
| `Stop` | If the question needs outside facts but nothing was opened this turn, sends the answer back once to search and read sources. |

| Skill | Use it to |
|---|---|
| `/know-me:model-me` | Be interviewed so the model learns how you decide (starts with a 3-question quick start) |
| `/know-me:tune-me` | Apply corrections and new data |
| `/know-me:interview-me` | Pin down what you want before building something |
| `/know-me:aha` | Get the angle you were not standing at (flipped premise, incentives, what already exists) |
| `/know-me:co-write` | Write long pieces in your voice without inventing your experiences |
| `/know-me:reader-check` | Read a draft as the reader and cut what loses them |
| `/know-me:study` | Learn something instead of being handed the answer |

`model-me`, `tune-me` and `study` are written in Korean; they instruct Claude to talk in your language.

## Moving from the old clone-the-folder version

Copy your old `me/` into `~/.claude/know-me/me/` (your files win over the defaults), delete the clone's `CLAUDE.md` / `.claude/settings.json`, and install the plugin. If the plugin finds the old project hook it stays silent, so nothing is injected twice.

## Other agents

Plugins are a Claude Code feature. Elsewhere, read `~/.claude/know-me/me/*.md` as your agent's instructions and run `python3 plugins/know-me/scripts/recall.py "<message>"` before answering (see [AGENTS.md](AGENTS.md)).

## Privacy

- Your profile is plain text on your machine. The scripts make no network calls. What Claude loads is sent to your model provider like any other prompt.
- `~/.claude/know-me/` is not a git repository. Don't commit it to a public one.
- Don't store passwords, keys, ID numbers, other people's names, or health/financial details in it.
- Plugin hooks run with your user's permissions. Read `plugins/know-me/hooks/hooks.json` and `scripts/` before installing; they are short.

## Develop / test locally

```bash
claude plugin validate .                              # marketplace
claude plugin validate plugins/know-me                # plugin
python3 plugins/know-me/scripts/recall.py --test      # hook self-test
claude --plugin-dir plugins/know-me                   # try without installing
```

## Where this came from

Made by Juhyeon Kim ([aidenselfin](https://github.com/aidenselfin)). I have used it every day since November 2026 and write down what works and what fails on [my blog](https://velog.io/@aidenselfin) (Korean).

The idea in one line: **every time the AI misreads you, keep it as an exam question, and add a rule only if the exam score goes up.**

What that exam showed on my own setup (December 27, 2026):

| Questions | Detailed rules (11 KB) | Four goals (2.7 KB) | No instructions |
|---|---|---|---|
| 30 past misreads the rules were written for | 0.74 | 0.71 | 0.33 |
| 14 new misreads | 0.64 | 0.75 | 0.46 |
| 8 specific instructions | 0.88 | 0.96 | 0.84 |

Telling the AI about you mattered a lot. Piling on detailed rules did not. This is one person's data, graded once by a model, and the gap between the first two columns is within noise. The exam runner is not in this repository yet.

If you build on this, a link back is appreciated.

## Credits

- `interview-me` skill: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT), unmodified.
- Ideas behind `model-me`: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), the Critical Decision Method (Klein et al.) and the Repertory Grid (Kelly).
- `aha`: Deng, Brucks & Toubia 2026 ([arXiv 2602.20408](https://arxiv.org/abs/2602.20408)) on persona + chain-of-thought for idea diversity.
- Confidence-scored propositions: inspired by the GUM (General User Models) research.

## License

[MIT](LICENSE). To turn it off: `/plugin uninstall know-me@know-me-starter`.
