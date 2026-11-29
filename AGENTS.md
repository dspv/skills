# Caprock Skills: Agent Onboarding

> **Read `CLAUDE.md` first.** It holds the rules of this repository. This file is a summary for
> agents that read `AGENTS.md` (Codex, OpenCode, Cursor and others). If the two ever disagree,
> `CLAUDE.md` wins.

This repository is a public collection of agent skills in the open Agent Skills format: one folder
per skill under `skills/`, each with a `SKILL.md`. Claude Code installs them as the plugin
`caprock-skills` from the marketplace in `.claude-plugin/`; other agents install them with
`npx skills add dspv/skills`.

## Writing or changing a skill

1. `skills/<name>/SKILL.md`, the folder named as the skill.
2. Frontmatter with the spec's fields only: `name`, `description`, and when needed `license`,
   `compatibility`, `metadata`, `allowed-tools`. No agent-specific keys.
3. `name`: 1 to 64 characters, a-z, 0-9 and single hyphens. `description`: at most 1024
   characters, what the skill does and when to use it.
4. At most 500 lines in `SKILL.md`; longer detail goes in `references/`.
5. No network command unless it is the skill's job and its `description` and `compatibility`
   say so.
6. Tried on Claude Code and on Codex before the pull request is marked ready; the pull request
   says what was run.
7. English only, no em-dash, aligned Markdown tables with rows of 100 characters or less.
8. `make check` passes. A line in `CHANGELOG.md` under today's date.

## Commands

```bash
make check     # what CI runs
make docs-fmt  # align Markdown tables
```
