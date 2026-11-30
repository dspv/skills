# Contributing to Caprock Skills

Thanks for helping. Small pull requests, green CI, skills that were tried on a real task.

## English only

Everything in the repository is in English: skills, docs, scripts, commit messages and pull
requests.

## Setup

You need Python 3.10 or later and `make`; the checks use nothing beyond the standard library.

```bash
gh repo fork dspv/skills --clone && cd skills
make check
```

## Proposing a skill

Open an issue with the **Skill request** template first: what the agent should do, when it should
do it, and why an existing skill does not cover it. A skill without an issue may wait.

## Making a change

1. Branch: `feat/<skill-name>`, `fix/<skill-name>` or `docs/<short-name>`.
2. One focused change per pull request: one skill, or one fix.
3. Follow the rules in [docs/maintainers.md](docs/maintainers.md), in short:
   - `skills/<name>/SKILL.md` with the spec's frontmatter fields only (`name`, `description`,
     and when needed `license`, `compatibility`, `metadata`, `allowed-tools`);
   - at most 500 lines, longer detail in `references/`;
   - no network command unless it is the skill's job and the frontmatter says so;
   - English only, no em-dash, Markdown tables aligned (`make docs-fmt`) with rows of
     100 characters or less.
4. Try the skill on Claude Code and on Codex. Install your branch's copy for both, for your user
   rather than into this repository:

   ```bash
   npx skills add "$PWD" --skill <name> -g -a claude-code codex
   ```

   then give each agent, in another project, a task the skill is for, and note what happened.
   `npx skills remove <name> -g` takes it out again.
5. Add a line to [CHANGELOG.md](CHANGELOG.md) under today's date.
6. `make check` passes locally.
7. **Conventional Commits with scope**: `feat(<skill-name>): ...`, `fix(<skill-name>): ...`,
   `docs(readme): ...`, `ci: ...`.
8. Open the pull request as a draft (`gh pr create --draft`); CI runs when you mark it ready
   (`gh pr ready`). Fill in the checklist, including what you ran on each agent. Pull requests
   are squash-merged.

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).

## Using a coding agent here

Point it at [docs/maintainers.md](docs/maintainers.md) first: it holds this repository's rules. (The
repository keeps no `CLAUDE.md` or `AGENTS.md` at its root, so the plugin directory can list it.)
