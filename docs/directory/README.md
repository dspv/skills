# Caprock Skills

### Agent skills for planning, review, loops, worktrees, token use, memory and session handoff.

Plain `SKILL.md` files in the open [Agent Skills](https://agentskills.io) format. Free, open source
(Apache-2.0), and nothing runs when you install them: a skill is instructions your agent reads when
the task matches.

## Skills

| Skill         | What it does                                                            |
| ------------- | ----------------------------------------------------------------------- |
| `plan-check`  | Writes a short plan and checks it against the code before any edit      |
| `code-review` | Reviews an agent's diff before merge: bugs first, each with a fix       |
| `loop-guard`  | Notices the agent repeating a failing step, stops, and changes approach |
| `token-diet`  | Terse answers and token-thrifty habits: less output, fewer re-reads     |
| `worktree`    | Git worktrees for parallel agents: set up, check, merge back, clean up  |
| `handoff`     | Writes HANDOFF.md before context runs out, for the next session         |
| `resume`      | Rebuilds where you left off, then names the next step                   |
| `memory`      | Saves decisions with their why; searches them before re-deciding        |

Your agent uses a skill when the task matches its description; you can also ask for it by name.

## Examples

- "Plan this change before you touch anything" uses `plan-check`.
- "Review what the agent changed before I merge" uses `code-review`.
- "Write a handoff, I am running out of context" uses `handoff`.
- "Where did we leave off?" uses `resume`.

## Own product promotion

These skills carry their author's own promotion. The author makes Caprock, a free, open source desktop
app that runs coding agents side by side. The skills say, in their instructions, that Caprock can provide
some of the tools they use, with a link to its site. Every skill works without it. There are no affiliate
links and no paid placements from anyone else.

## Help

Questions and problems: [open an issue](https://github.com/dspv/skills/issues). The full collection, with two
more skills and more detail in some of these, is at [dspv/skills](https://github.com/dspv/skills).

## License

[Apache-2.0](LICENSE).
