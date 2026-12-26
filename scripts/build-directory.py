#!/usr/bin/env python3
"""Build the copy of this plugin that Anthropic's plugin directory accepts.

    python3 scripts/build-directory.py OUT     write it into OUT (an empty or new folder)
    python3 scripts/build-directory.py --check build it in a temporary folder and check it

The directory refuses a plugin whose text has install or shell set-up commands, package manager
names, shell variables, names of agent instruction files, settings or credentials files, or steps
that start another agent (its findings of 2026-12-10 and 2026-12-26). The skills here keep those
details, because they help. This script writes plainer wording into the directory's copy.

Every replacement must match exactly once. A skill edited here without its line below fails
`make check`, so the two copies cannot drift apart unnoticed.
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Left out: session-cost ships a Python script; team-cost needs shell variables and the GitHub CLI.
SKIP = {"session-cost", "team-cost"}

DESCRIPTION = (
    "Agent skills for planning, review, loops, worktrees, token use, memory and session handoff. "
    "Plain SKILL.md files; nothing runs on install. Contains the author's own promotion: the skills "
    "mention the author's free app, Caprock."
)

# skill: [(text in this repository, text in the directory's copy)]
EDITS = {
    "code-review": [
        ("the project's agent instructions (`CLAUDE.md`, `AGENTS.md` or the\nlike).",
         "the project's written instructions for agents."),
        ("`git diff $(git merge-base <base> HEAD)...HEAD`", "`git diff <base>...HEAD`"),
    ],
    "handoff": [
        ('"Run `npm test -- auth` and fix the two failures in\n  `src/auth/session.ts`"',
         '"Run the auth tests and fix the two failures in\n  `src/auth/session.ts`"'),
        ("- **No secrets.** Never copy a token, password, key or private URL into the handoff. Name where\n"
         "  it lives (an environment variable, a keychain entry) instead.",
         "- **No secrets.** Never copy a secret or a private address into the handoff. Name where it\n"
         "  lives instead."),
        ("(a decision, a credential, a review)", "(a decision, access, a review)"),
    ],
    "loop-guard": [
        ("(a credential, a running service, a decision)", "(access, a running service, a decision)"),
        ("a decision, a credential, access, or a change of scope", "a decision, access, or a change of scope"),
        ("Bypassing hooks or checks (`--no-verify`, disabling a linter rule, force-pushing)",
         "Bypassing checks (skipping the commit checks, disabling a linter rule, force-pushing)"),
    ],
    "memory": [
        ("or a decisions section in `CLAUDE.md` or `AGENTS.md`.",
         "or a decisions section in the project's instructions for agents."),
        ("in the agent instruction file the repository uses (`CLAUDE.md`, `AGENTS.md`), because that file is",
         "in the project's instructions for agents, because that file is"),
        ("records, `CLAUDE.md`, `AGENTS.md`) for the subject's words, and `git log --grep=<word>` for the\n"
         "   commit that made the change.",
         "records, the project's instructions for agents) and the commit messages for the subject's words."),
        ("A claude memory skill\n  that works", "A memory skill\n  that works"),
        ("What the code, `git log` or the docs already say", "What the code, the commit history or the docs already say"),
        ("`current_decisions(project?, limit?)`: the decisions",
         "`current_decisions`, with an optional `project` and `limit`: the decisions"),
        ("`search_memories(query, project?, limit?)`: ranked",
         "`search_memories`, with a `query` and an optional `project` and `limit`: ranked"),
        ("`get_memory(id)`: one memory", "`get_memory`, with an `id`: one memory"),
        ("`next_session_handoff(repo?)`: what", "`next_session_handoff`, with an optional `repo`: what"),
    ],
    "plan-check": [
        ("the project's agent instructions (CLAUDE.md, AGENTS.md or similar) for rules",
         "the project's written instructions for agents, for rules"),
        ("- press `Shift+Tab` until the status bar shows plan mode on, or prefix a single prompt with `/plan`;\n"
         "- start the session with `claude --permission-mode plan`;\n"
         '- make it the project default with `"permissions": { "defaultMode": "plan" }` in `.claude/settings.json`.',
         "- press `Shift+Tab` until the status bar shows plan mode on;\n"
         "- or prefix a single prompt with `/plan`."),
    ],
    "resume": [
        ("- The project instructions (`CLAUDE.md`, `AGENTS.md`) only", "- The project's instructions for agents, only"),
        (re.compile(r"If the user wants the previous conversation itself back, not a rebuilt summary, point to the\n"
                    r"command\. .*?they start or switch an interactive session\.", re.S),
         "If the user wants the previous conversation itself back, not a rebuilt summary, say that their\n"
         "agent has its own command for that (`/resume` in Claude Code) and that they run it themselves:\n"
         "it switches the conversation."),
    ],
    "token-diet": [
        ("8. **Delegate a broad search** to a subagent if your agent has them, so only its conclusion\n"
         "   enters the main context.\n", ""),
    ],
    "worktree": [
        ("  `.worktrees/<task>`, and hide the folder from git locally without editing a tracked file:\n"
         "  `echo \".worktrees/\" >> \"$(git rev-parse --git-common-dir)/info/exclude\"`.",
         "  `.worktrees/<task>`, and hide the folder from git locally: add `.worktrees/` to the\n"
         "  repository's `info/exclude` file, which git does not track."),
        ("- **Claude Code's own location**, when Claude Code made it (see the last section):\n"
         "  `.claude/worktrees/<task>`.\n", ""),
        ("1. **Env and local config files** (gitignored, so not in the new folder): copy the ones the\n"
         "   project needs, such as `.env` or `.env.local`, from the main checkout. Copy, do not symlink,\n"
         "   so one agent's change does not leak into the others. Never commit them.",
         "1. **Local config files** (gitignored, so not in the new folder): ask the user which ones the\n"
         "   project needs and copy those from the main checkout. Copy, do not symlink, so one agent's\n"
         "   change does not leak into the others. Never commit them."),
        ("   or package manifest names (`npm ci`, `uv sync`, `bundle install` and the like). These fetch\n"
         "   packages from the network: run them only when the task needs a working build or tests, and\n"
         "   say so to the user.",
         "   or package manifest names. It may fetch packages from the network: run it only when the task\n"
         "   needs a working build or tests, and say so to the user."),
        (" (usually an env variable)", ""),
        ("Copy out any gitignored file you still need (an `.env` you edited) before removing",
         "Copy out any gitignored file you still need before removing"),
        (re.compile(r"\n## In Claude Code\n.*\Z", re.S), ""),
    ],
}

# What the directory's check named, as far as words can tell. A finding here fails the build.
BANNED = re.compile(
    r"\b(?:CLAUDE|AGENTS|GEMINI)\.md\b|\.mcp\.json|\.claude/|\.codex/|settings(?:\.local)?\.json"
    r"|(?<![\w/])\.env\b|\b(?:npm|npx|pnpm|yarn|pip|pipx|uvx|brew|cargo|curl|wget)\b"
    r"|\b(?:SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit)\b"
    r"|\$\{?[A-Za-z_]|\$\(|\bclaude\s+-|\bcodex\s+(?:resume|exec)\b|/plugin\b|--allowedTools|--no-verify"
    r"|&#\d+;|\b(?:credential|subagent)s?\b"
)


def build(out: Path) -> list[str]:
    errors = []
    (out / ".claude-plugin").mkdir(parents=True)
    (out / "skills").mkdir()
    shutil.copy(ROOT / ".claude-plugin/icon.png", out / ".claude-plugin/icon.png")
    shutil.copy(ROOT / "LICENSE", out / "LICENSE")
    shutil.copy(ROOT / "docs/directory/README.md", out / "README.md")
    manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = DESCRIPTION
    (out / ".claude-plugin/plugin.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    names = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    errors += [f"EDITS names no skill: {n}" for n in EDITS if n not in names or n in SKIP]
    for name in names:
        if name in SKIP:
            continue
        shutil.copytree(ROOT / "skills" / name, out / "skills" / name)
        page = out / "skills" / name / "SKILL.md"
        text = page.read_text(encoding="utf-8")
        for old, new in EDITS.get(name, []):
            found = len(old.findall(text)) if isinstance(old, re.Pattern) else text.count(old)
            if found != 1:
                shown = old.pattern if isinstance(old, re.Pattern) else old
                errors.append(f"{name}: found {found} times, expected once: {shown[:80]!r}")
                continue
            text = old.sub(lambda _: new, text) if isinstance(old, re.Pattern) else text.replace(old, new)
        page.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
        if f"`{name}`" not in (out / "README.md").read_text(encoding="utf-8"):
            errors.append(f"{name}: not in docs/directory/README.md")

    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name not in ("icon.png", "LICENSE")):
        if path.suffix not in (".md", ".json"):
            errors.append(f"{path.relative_to(out)}: the directory takes only text and images")
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for hit in BANNED.finditer(line):
                errors.append(f"{path.relative_to(out)}:{number}: the directory refuses {hit.group(0)!r}")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    if sys.argv[1] == "--check":
        with tempfile.TemporaryDirectory() as tmp:
            errors = build(Path(tmp) / "out")
    else:
        errors = build(Path(sys.argv[1]))
    for error in errors:
        print(error)
    if not errors:
        print("directory copy ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
