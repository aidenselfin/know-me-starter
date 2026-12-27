# Privacy policy for know-me

Last updated: 2026-12-28

know-me is a set of Markdown instructions for Claude. It has no server, no account, no analytics and no code of its own. The people who maintain it never receive your data.

## What is stored, and where

Everything is plain text in `~/know-me/` on your own computer. Claude writes there when you use these skills:

- `model-me`: your interview answers, and notes about how you work and decide. This can include facts you mention, such as your field, devices or routines.
- `tune-me`: corrections to those notes. If you point it to a file of your own messages, it also saves the messages you wrote and notes made from them.
- `co-write`: drafts, your edits, and writing rules learned from them.
- `study`: what you have not understood yet.
- `aha`: a short line about the worry you raised and how you reacted.

If you say yes during the quick start, one line is added to `~/.claude/CLAUDE.md` so that your core rules load in every conversation.

The skills tell Claude not to save passwords, keys, ID numbers, health or financial details, or other people's real names. Check the files yourself if this matters to you.

## Who else sees it

What Claude reads from these files becomes part of your conversation and is handled by Anthropic, or by the model provider you use, under their own terms. The plugin sends nothing to anyone else. If Claude searches the web while answering, the search goes through the tools you have turned on.

## How long it is kept, and how to delete it

The files stay until you delete them. Delete `~/know-me/` to remove everything, and remove the `@~/know-me/me/core.md` line from `~/.claude/CLAUDE.md` if you added it. Uninstalling the plugin does not delete your files.

## Age

know-me is not intended for people under 18.

## Questions

Open an issue: <https://github.com/aidenselfin/know-me-starter/issues>. Issues are public, so leave out personal details.
