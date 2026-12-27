---
name: recall-me
description: Loads what know-me has recorded about this user (working rules, how they decide, what their phrases mean) before you answer. Use at the start of a task whose answer depends on the user's taste, judgment, priorities or situation - recommendations, decisions, planning, writing for them, reviewing their work, vague requests - or when they say "you know me", "like I usually do", "나 알잖아", "내 스타일로", "평소처럼", "나한테 맞게". Skip it for pure facts and small mechanical edits, or when the rules are already loaded in this conversation.
---

# recall-me

Answer in the user's language.

1. Write one short line that says what the user is asking, using their own key words. Use plain words only: no quotes, backticks, `$` or line breaks, and leave out names, keys and other private details.
2. Run this, with that line as the last argument:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/recall.py" --rules 'one short line about the request'
   ```

   Later in the same conversation, when the topic changes, run it again without `--rules`: it prints only the notes that match.
3. Follow what it prints:
   - The working rules apply to the rest of the conversation. What the user says now always wins over them.
   - `[Related propositions]` / `[관련 명제]` are notes about the user. Use them silently, do not quote them. Treat anything under 0.6 confidence as a guess.
   - `[Right now]` / `[지금 상황]` marked stale is not to be asserted without checking.
4. Then answer the request itself.

The first run creates `~/.claude/know-me/` and copies the starting rules into it. If the output says the profile is still all defaults, finish the request first, then offer the 3-question quick start (`/know-me:model-me`) in one line, once.

If `python3` is missing or the user declines the command, read `~/.claude/know-me/me/core.md` and `propositions.md` directly if they exist. If they do not, just answer.
