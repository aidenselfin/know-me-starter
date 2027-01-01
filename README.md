# know-me

[한국어](README.ko.md)

A Claude Code plugin that makes Claude read **your intent** and get less wrong over time. It finds the moments you corrected Claude in past conversations and turns them into candidate rules; you only pick the right ones. Comes with always-on working rules, a hook that recalls only the propositions that matter for each prompt, and skills for a deeper interview and tuning. Markdown plus a few small Python scripts. No server, no database, no packages. It runs on your own Claude subscription.

Want only the thinking and writing skills, with nothing stored? See [second-angle](plugins/second-angle/README.md) in this repository.

## Install (one line)

Requirements: [Claude Code](https://claude.com/claude-code) 2.1.275+ and `python3`. Paste this into a terminal. It installs and starts.

```
claude plugin marketplace add aidenselfin/know-me-starter && claude plugin install know-me@know-me-starter && claude "/know-me:start"
```

Already inside Claude Code? Run `/plugin marketplace add aidenselfin/know-me-starter`, `/plugin install know-me@know-me-starter` (and `/reload-plugins` if it asks), then just talk. The start card appears once, after your first answer.

## The first minute

There is nothing to write. You only pick.

1. **Consent.** It asks whether it may look for the moments you told Claude "no, that's not it" in past Claude Code conversations. Until you agree it only looks at how many files there are and how big. Little history, or you'd rather not? Three multiple-choice questions instead.
2. **Pick.** Up to 3 candidate rules, each with the words you actually typed. Pick the right ones. A quote that does not match the record is dropped before you see it, and anything you leave is not saved.
3. **Compare blind.** Two answers to one of your own past questions. Only one used your rules, and you learn which after you pick. If you pick the one without them, it says they did not help.

After that, just work. When you correct Claude, that moment is kept on your computer, and after about 3 of them (at least 3 days apart) it checks in once. Rules you confirmed go along with every prompt.

- **Mostly a ChatGPT user?** Start with the three questions. A ChatGPT export (Settings → Data controls) can take [up to 7 days](https://help.openai.com/en/articles/7260999-how-do-i-export-my-chatgpt-data). When it arrives, say "import my ChatGPT history" and give the path to the zip. claude.ai exports work too.
- **Erase:** say "forget everything in know-me". Start over: `/know-me:start`.

## Where your data lives

Your profile is created on first use in **`~/.claude/know-me/`** (`me/` rules and propositions, `data/` excerpts of moments you corrected Claude and comparison results, `learning/` notes), in Korean or English depending on your first message. It is outside the plugin folder, so **plugin updates never overwrite it** and uninstalling the plugin leaves it in place. A rule file you never edited is refreshed to the newest default on update; one you edited is left alone. Change the location with the `KNOW_ME_HOME` environment variable. Switch the language of unedited files: `python3 <plugin>/scripts/recall.py --lang en`.

## Why smart defaults?

An empty "about me" template asks you to write rules before you know what they should be, so it stays empty. A copy of someone else's profile is wrong in ways you can't see. This sits between:

- **Working rules** that hold for most people: search before answering changeable facts, verify before saying "done", don't ask what can be decided, no flattery.
- **15 starter propositions** at confidence `0.6`, tagged `#default`. Low enough to be treated as hypotheses, useful on day one.
- **An intent dictionary**: what "is there another way?" or "just do it" usually asks for.

Every default is yours to overwrite. Rules you picked at the start are saved at `0.9` with the tags `#mine #always` and win over the defaults. Other defaults, once confirmed, rise to 0.9 and lose the tag; wrong ones get rewritten or deleted.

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
| `UserPromptSubmit` | First run: creates `~/.claude/know-me/`. Every prompt: attaches the rules you confirmed, the related propositions, one-line reminders for repeated failures, today's situation (`now.md`). Once you have started, a message that corrects Claude is kept in `data/` with your question and the end of the answer. |
| `PreToolUse`, `PostToolUse` (`AskUserQuestion`) | Act on know-me's own cards only: fill in the fixed text, check that quotes are real, and save what you actually pressed, so the model cannot consent or confirm for you. |
| `Stop` | If the question needs outside facts but nothing was opened this turn, sends the answer back once to search and read sources. |

| Skill | Use it to |
|---|---|
| `/know-me:start` | Start, start over, import ChatGPT history, erase |
| `/know-me:model-me` | Take the longer interview so the model learns how you decide |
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

- Your profile is plain text on your machine. The scripts open no network connection themselves. The two comparison answers are written by calling your own `claude` command, and what Claude loads is sent to your model provider like any other prompt.
- **Past conversations are read only after you agree.** Up to the newest 200 are searched on your computer by text match (no model call, 12-second limit), and at most 16 short excerpts (3k to 7k tokens depending on language) go to the model.
- Anything that looks like a password, key, email or phone number is masked before it is stored or sent. It goes by shape, so it can miss some.
- "Forget everything in know-me" or `python3 <plugin>/scripts/start.py forget` deletes excerpts, comparison results and confirmed rules, and stops collecting. `forget --all` deletes the whole profile.
- `~/.claude/know-me/` is not a git repository. Don't commit it to a public one.
- Don't store passwords, keys, ID numbers, other people's names, or health/financial details in it.
- Plugin hooks run with your user's permissions. Read `plugins/know-me/hooks/hooks.json` and `scripts/` before installing; they are short.

## Develop / test locally

```bash
claude plugin validate .                              # marketplace
claude plugin validate plugins/know-me                # plugin
python3 plugins/know-me/scripts/recall.py --test      # hook self-test
python3 plugins/know-me/tests/test_first_run.py       # first-run tests (invented conversations, no model call)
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

## How much shorter the first run got

Version 0.2.2 (3-question interview) against 0.3.0 (picking), 3 runs each under the same conditions (Claude Code 2.1.351, Sonnet 5.5, January 1, 2027, medians). **All three people are invented, their past conversations are invented, and a model answered for them.**

| | Developer, lots of history | Planner, almost no history | English-speaking PM |
|---|---|---|---|
| Machine time to the end | 44 s → 31 s | 56 s → 33 s | 25 s → 25 s |
| Characters typed | 205 → 0 | 192 → 0 | 195 → 0 |
| Presses (card choices + permission prompts, arrow keys not counted) | 7 → 6 | 4 → 5 | 2 → 6 |
| Rules saved | 3 → 3 | 3 → 3 | 1 → 3 |

- Rules that quote the person's own words: 1 of 20 → 27 of 27, all 27 matching the record. Rules asserting something the person never said: 1 of 20 → 0 of 27.
- Times leave out human reading and thinking. The new time includes writing the two comparison answers, which the old flow did not have. Two of the PM's three old runs were logged as finished after one question, which favours the old flow.
- The answer with the rules was picked in all 9 blind comparisons. The picker was a model told to want those rules, so do not read that as proof of effect. No real person has been tested yet.
- A fourth invented person with only one-off corrections and no preferences got no rules in 3 of 3 runs.

If you build on this, a link back is appreciated.

## Credits

- `interview-me` skill: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT), unmodified.
- Ideas behind `model-me`: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), the Critical Decision Method (Klein et al.) and the Repertory Grid (Kelly).
- `aha`: Deng, Brucks & Toubia 2026 ([arXiv 2602.20408](https://arxiv.org/abs/2602.20408)) on persona + chain-of-thought for idea diversity.
- Compared while building the first run: [claude-reflect](https://github.com/BayramAnnakov/claude-reflect), [Emulo](https://github.com/ohad6k/emulo), [digital-twin](https://github.com/danielbentes/digital-twin), [Imprint](https://github.com/n33kos/imprint). No code was taken. The blind comparison was prompted by Emulo's published test of a mined profile against an invented one.
- Confidence-scored propositions: inspired by the GUM (General User Models) research.

## License

[MIT](LICENSE). To turn it off: `/plugin uninstall know-me@know-me-starter`.
