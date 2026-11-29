# Caprock Skills

### Agent skills for Claude Code, Codex, OpenCode and Cursor: plan, review, loops, worktrees, cost and session handoff.

Plain `SKILL.md` files in the open [Agent Skills](https://agentskills.io) format, so one skill works
in every agent that reads the standard. Free, open source (Apache-2.0), and nothing runs when you
install them: a skill is instructions your agent reads when the task matches.

They come from Caprock's developer, out of the work of running several coding agents every day
in [Caprock](https://github.com/dspv/caprock), the free desktop app that runs Claude Code, Codex,
OpenCode and Gemini CLI side by side. The skills work without Caprock.

[![license](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![CI](https://github.com/dspv/skills/actions/workflows/ci.yml/badge.svg)](https://github.com/dspv/skills/actions/workflows/ci.yml)

## Install

**Claude Code**, as a plugin from this repository's marketplace:

```text
/plugin marketplace add dspv/skills
/plugin install caprock-skills@dspv-skills
```

**Codex, OpenCode, Cursor** (and Claude Code without the plugin), with the
[`skills`](https://github.com/vercel-labs/skills) CLI. Run it in your project, or add `-g` to install
for every project:

```bash
npx skills add dspv/skills -a codex
npx skills add dspv/skills -a opencode
npx skills add dspv/skills -a cursor
npx skills add dspv/skills -a claude-code
```

Pick one skill with `--skill <name>`; `npx skills update` brings in new versions.

## Skills

The first skills land from 2026-11-30. Each one will be listed here with what it does and when your
agent uses it. They live in [`skills/`](skills/), one folder per skill.

## Contributing

Ideas and fixes are welcome: open an issue first for a new skill. Every skill is checked against the
Agent Skills specification in CI and tried on Claude Code and Codex before it merges; the rules are
in [CONTRIBUTING.md](CONTRIBUTING.md) and [CLAUDE.md](CLAUDE.md).

## Links

- [caprock.dev/skills](https://caprock.dev/skills/): the skills on the site
- [dspv/caprock](https://github.com/dspv/caprock): the Caprock app
- [Agent Skills specification](https://agentskills.io/specification)

## License

[Apache-2.0](LICENSE).
