# know-me (entry point for non-Claude agents)

The Claude Code plugin lives in `plugins/know-me/`. Agents without plugin support can use the same files:

1. Create the profile once: `python3 plugins/know-me/scripts/recall.py "hello"` (creates `~/.claude/know-me/me/`; set `KNOW_ME_HOME` to change it).
2. At the start of every session, read these files and follow them:
   - `~/.claude/know-me/me/purpose.md`, `reading.md`, `core.md`, `intent-dictionary.md`
3. First run: `python3 plugins/know-me/scripts/start.py begin` prints what to do. Without cards, use `start.py card <step>` and `start.py answer <step> "<their answer>"`. Never read past conversations before the user agrees to the consent text.
4. Before answering a non-trivial request, run `python3 plugins/know-me/scripts/recall.py "<user message>"` and use the output as private context.
5. Open `me/memory.md` only when you need a fact about the user, `me/now.md` for their current situation.
6. When you misread the user, append one line to `me/misreads.md`.
7. Skills live in `plugins/know-me/skills/<name>/SKILL.md`. When the user asks for `start`, `model-me`, `tune-me`, `interview-me`, `aha`, `co-write`, `reader-check` or `study`, read that file and follow it (`me/`, `data/`, `learning/` mean the folders under `~/.claude/know-me/`).
