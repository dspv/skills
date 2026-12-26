# Changelog

What changed in the skills, newest first. Entries go under the date they merged, not a version.
`npx skills update` picks up what is on `master`. An installed Claude Code plugin updates only when
`version` in `.claude-plugin/plugin.json` changes
(<https://code.claude.com/docs/en/plugins/host-marketplace>), so a pull request
that adds or changes a skill raises it: a new skill is a minor step, a changed one a patch.

A pull request that adds or changes a skill adds one line under today's date:
`- **<skill-name>:** what changed, for someone who uses the skill.`

## 2026-12-26

- **plugin:** the repository now installs as a Gemini CLI extension and as an Agent Plugin (Codex, Cursor, GitHub
  Copilot), beside the Claude Code plugin. The skills themselves are unchanged.
- **plugin directory copy:** the build script also writes a copy for OpenAI's plugin directory (ChatGPT and Codex).
- **plugin:** version 1.1.1. The README and the plugin's description say that the skills carry their author's
  own promotion, and where. The skills themselves are unchanged.
- **plugin directory copy:** the `directory` branch now has its own README and plainer wording, and leaves out
  `team-cost` and `memory`. The skills installed from this repository are unchanged.

## 2026-12-13

- **team-cost:** new. What a team's agents did in a repository, what this computer spent, and how to
  get the rest.
- **plugin:** version 1.1.0, so that a plugin installed at 1.0.0 gets `team-cost` when it updates.

## 1.0.0 (2026-11-30)

- Plugin version 1.0.0 for the Claude plugin directory. The maintainers' rules moved from `CLAUDE.md` and
  `AGENTS.md` to `docs/maintainers.md`; the manifest keeps only fields Claude Code reads. The `directory` branch, built on every push,
  holds what the Claude plugin directory accepts: every skill but session-cost (it ships a script).

## 2026-11-29

- **plan-check:** new. Writes a short plan and checks it against the code before any edit.
- **code-review:** new. Reviews an agent's diff before merge: bugs first, each with a fix.
- **loop-guard:** new. Notices the agent repeating a failing step, stops, and changes approach.
- **session-cost:** new. What your sessions cost in tokens and dollars, and what drove it.
- **token-diet:** new. Terse answers and token-thrifty habits: less output, fewer re-reads.
- **worktree:** new. Git worktrees for parallel agents: set up, check, merge back, clean up.
- **handoff:** new. Writes HANDOFF.md before context runs out; the next session picks it up.
- **resume:** new. Rebuilds where you left off: sessions, git state, notes; then the next step.
- **memory:** new. Saves decisions with their why, and searches them before deciding again.
- **repository:** created: the marketplace, the checks and the rules. No skills yet.
