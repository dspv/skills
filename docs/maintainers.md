# Caprock Skills: rules for maintainers and their agents

## What this is

A public collection of agent skills in the open Agent Skills format
(<https://agentskills.io/specification>), installable into Claude Code as a plugin
(`.claude-plugin/`) and into Codex, OpenCode, Cursor and other agents with
`npx skills add dspv/skills`. Apache-2.0. The author is Caprock's developer; the Caprock
app is <https://github.com/dspv/caprock>, the site <https://caprock.dev/skills/>.

This repository is public. Nothing private goes into it: no secrets, no user data, no
quotes or contacts from users, no material from private repositories.

## Layout

- `skills/<name>/SKILL.md`: one folder per skill, the folder named as the skill. Optional
  `scripts/`, `references/` and `assets/` beside it, as the spec describes.
- `.claude-plugin/marketplace.json`: the marketplace `dspv-skills`, with one plugin,
  `caprock-skills`, whose source is the repository root (`"./"`), so Claude Code finds every
  skill in `skills/` with no list to keep in sync.
- `.claude-plugin/plugin.json`: that plugin's manifest. It has a `version`, and Claude Code updates
  an installed plugin only when that string changes
  (<https://code.claude.com/docs/en/plugins/host-marketplace>, "Release a new version"). A pull
  request that adds or changes a skill raises it: a minor step for a new skill (1.1.0 to 1.2.0),
  a patch for a changed one (1.1.0 to 1.1.1).
- `plugin.json` (the [Agent Plugins](https://agent-plugins.org) standard: Codex, Cursor, GitHub Copilot) and
  `gemini-extension.json` (Gemini CLI). Both take the skills from `skills/`. Their `version` is the one in
  `.claude-plugin/plugin.json`; `make check` fails when they differ.
- `scripts/`: the checks, Python standard library only, and `build-directory.py`, which writes the copy for
  Anthropic's plugin directory (branch `directory`): plainer wording, no `session-cost`, `team-cost` or `memory`. With `--openai` it writes OpenAI's copy, which also
  names no Claude command; zip it to upload at <https://platform.openai.com/plugins>. When you
  edit a skill it rewords, `make check` says which line to update there. Its README is `docs/directory/README.md`.
- `CHANGELOG.md`: what changed, newest first, by date.

## Rules

1. **English only, in every file**: skills, docs, code, commits, pull requests. A quote from a
   user is translated, with a note that it was. `make check` rejects Cyrillic.

2. **No em-dash in anything a reader sees.** Use a colon, a comma, parentheses or a new
   sentence. `make check` rejects U+2014 in every tracked file.

3. **Frontmatter has the spec's fields only**: `name`, `description`, and when needed `license`,
   `compatibility`, `metadata`, `allowed-tools`. No agent-specific keys (`model`, `context`,
   `disable-model-invocation`, `user-invocable` and the like): a skill has to read the same
   in every agent. `name` is 1 to 64 characters of a-z, 0-9 and single hyphens, and equals the
   folder name. `description` is at most 1024 characters and says what the skill does and when
   to use it, with the words a user would type. `compatibility` (at most 500 characters) only
   when the skill really needs something: a tool, an OS, the network.

4. **Tested on Claude Code and Codex before merge.** Install the branch's skill in both, run it
   on a real task, and say in the pull request what you ran and what happened. CI checks the
   format; only a run shows the skill works.

5. **No network commands unless the skill says so.** A skill's instructions and scripts do not
   fetch, install, upload or call an API unless that is the skill's job, its `description` says
   so, and `compatibility` names the network access. Nothing a skill runs sends the user's code
   or text anywhere.

6. **A skill is short.** `SKILL.md` at most 500 lines (CI enforces it); detail an agent reads only
   sometimes goes in `references/`, loaded when the instructions say. Scripts are small, readable
   and run with what the user already has, or the skill says what it needs.

7. **No invented numbers.** A figure in a skill or a doc (a cost, a limit, a speed-up) is
   measured or sourced, with a date. Otherwise it is not written.

8. **Markdown tables are aligned**: every column padded to its widest cell, the separator that
   wide, every row 100 characters or less. Never align by hand: run `make docs-fmt`. A table is
   for short values; a cell that needs a sentence becomes a list.

9. **Absolute dates.** "2026-11-30", never "next week".

10. **Commits are Conventional Commits with scope**: `feat(plan): ...`, `fix(review): ...`,
    `docs(readme): ...`, `ci: ...`. A skill's scope is its name. Pull requests are squash-merged.

## Checks

```bash
make check     # tables, text (English, no em-dash, LF), every SKILL.md against the spec
make docs-fmt  # align every Markdown table in place
```

CI (`.github/workflows/ci.yml`) runs `make check` on every push to master and on every pull
request that is not a draft. On a pull request it also fails when a folder under `skills/`
changed and `version` in `plugin.json` did not.
