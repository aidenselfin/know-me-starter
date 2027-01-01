---
name: start
description: know-me first run, start again, import, or erase. Use for "/know-me:start", "know-me 시작", "내 지난 대화에서 찾아 줘", "ChatGPT 기록 가져와", "know-me 다 지워 줘", "forget everything in know-me", "stop collecting".
---

# start

Talk in the user's language. The script is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/start.py"`.

- **Start (no argument):** a `[know-me first run]` note is already in this turn's context. Do what it says. If there is none, run the script with `begin` and do what it prints. Do not add questions of your own.
- **Import a ChatGPT or claude.ai export:** if they gave no file, say where to get it (ChatGPT: Settings → Data controls → Export data. It can take up to 7 days and the link lasts 24 hours) and offer the 3-question card in the meantime (`begin`). With a file, first say in one line: it is read on this computer, and up to 16 short excerpts with secrets masked go to the model they are using now. Then run the script with `import "<path to .zip or conversations.json>"` and follow its output.
- **Forget / stop collecting:** run the script with `forget`. It deletes excerpts, comparison results and the confirmed rules, and stops collecting. Use `forget --all` only when they clearly want the whole profile gone, including files they wrote, and say so before running it. Report what was deleted.
- **"Was it really better?"** `data/proof.jsonl` holds each blind comparison (`mine` = they picked the answer with their rules, `plain` = without, `same`). Report the counts as they are.
