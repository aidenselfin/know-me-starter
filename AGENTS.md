# know-me (entry point for non-Claude agents)

At the start of every session, read these files and follow them (agents that do not expand `@` imports must open them):

@me/purpose.md
@me/reading.md
@me/core.md
@me/intent-dictionary.md

- If your agent has no prompt hook, run `python3 tools/recall.py "<user message>"` before answering a non-trivial request, and use the output as private context.
- Open `me/memory.md` only when you need a fact about the user, `me/now.md` for their current situation.
- When you misread the user, append one line to `me/misreads.md`.
- Skills live in `.claude/skills/<name>/SKILL.md`. When the user asks for `model-me`, `tune-me`, `interview-me` or `study`, read that file and follow it.
