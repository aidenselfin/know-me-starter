# second-angle

Four small skills for thinking and writing with Claude. Works in English and Korean. It is plain Markdown: no scripts, no hooks, no server.

These four are a small piece of a larger system, [know-me](https://github.com/aidenselfin/know-me-starter), which keeps notes about how you work and corrects them when Claude misreads you. second-angle is the part that needs no memory. know-me is a separate install and does store a profile on your own computer.

## Skills and example prompts

| Skill | What it does | Try |
|---|---|---|
| `missing-angle` | Finds the angle you are not standing at | "I keep building tools nobody uses. What am I missing?" |
| `reader-check` | Reads a draft as its reader and cuts what loses them | "Read this post as a first-time visitor and fix where they would stop." |
| `co-write` | Writes a long piece with you, starting from your own view | "Help me write a two-page essay on why I quit the club." |
| `study` | Teaches one step at a time and asks for your attempt first | "Study mode: help me understand Bayes' theorem." |

The instructions are in English. Claude answers in the language you write in.

## Install

```
/plugin marketplace add aidenselfin/know-me-starter
/plugin install second-angle@know-me-starter
```

## Privacy

The plugin collects and stores nothing, and it carries nothing from one conversation to the next. If you have a search tool turned on, `missing-angle` may use it to check whether something already exists. Details: [Privacy](https://github.com/aidenselfin/know-me-starter/blob/main/plugins/second-angle/PRIVACY.md)

## Help and security reports

If a skill does not start, call it by name, for example `/second-angle:missing-angle`. Report problems at <https://github.com/aidenselfin/know-me-starter/issues>. Issues are public, so leave out private details.

## License

[MIT](LICENSE)
