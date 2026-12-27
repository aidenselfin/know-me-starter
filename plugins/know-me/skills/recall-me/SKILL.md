---
name: recall-me
description: Loads what know-me has recorded about this user (working rules, how they decide, what their phrases mean) before you answer. Use at the start of a task whose answer depends on the user's taste, judgment, priorities or situation - recommendations, decisions, planning, writing for them, reviewing their work, vague requests - or when they say "you know me", "like I usually do", "나 알잖아", "내 스타일로", "평소처럼", "나한테 맞게". Skip it for pure facts and small mechanical edits, or when the rules are already loaded in this conversation.
---

# recall-me

Answer in the user's language. This skill only reads files. It never writes.

1. Load five files: `core.md`, `reading.md`, `intent-dictionary.md`, `propositions.md`, `now.md`. Use Glob and Read, not shell commands.
   - First list `~/know-me/me/*.md` with Glob. It holds only the files that were changed for this user, so some or all of the five are normally missing.
   - Then read all five in parallel. Each one that is in the list: from `~/know-me/me/`. Each one that is not: its default, from `${CLAUDE_PLUGIN_ROOT}/templates/ko/` (Korean speaker) or `${CLAUDE_PLUGIN_ROOT}/templates/en/` (anyone else). Do not mention missing files to the user.
   - If `propositions.md` is over 200 lines, search it for the key words of the request instead of reading it whole.
2. Pick the propositions that bear on this request, at most 5. Match on the `#tags` and on meaning. For a long, specific instruction pick at most 2: what the user just wrote comes first.
3. Apply what you read:
   - The working rules hold for the rest of the conversation. What the user says now always wins over them.
   - Use propositions silently, never quote them. Treat confidence 0.6 or lower as a guess.
   - In `now.md`, "Fixed environment" always counts. "Short-term" counts for 24 hours after its `Updated:` time. After that, do not assert it without checking.
4. Answer the request itself.

If every proposition still carries `#default`, finish the request first, then offer the 3-question quick start (`/know-me:model-me`) in one line, once per conversation.

Later in the same conversation, when the topic changes, pick again from what you already read. Do not read the files twice.
