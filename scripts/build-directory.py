#!/usr/bin/env python3
"""Build the copies of this plugin that Anthropic's and OpenAI's plugin directories accept.

    python3 scripts/build-directory.py OUT           Anthropic's, into OUT (an empty or new folder)
    python3 scripts/build-directory.py --openai OUT  OpenAI's (ChatGPT and Codex); zip OUT to upload it
    python3 scripts/build-directory.py --check       build both in a temporary folder and check them

The directory refuses a plugin whose text has install or shell set-up commands, package manager
names, shell variables, names of agent instruction files, settings or credentials files, or steps
that start another agent (its findings of 2026-12-10 and 2026-12-26). The skills here keep those
details, because they help. This script writes plainer wording into the directory's copy.

OpenAI's copy is the same text with OPENAI_EDITS on top: its guide asks for no Claude-specific wording
(https://developers.openai.com/plugins/guides/submit-claude-plugin, read 2026-12-26). It carries the
root plugin.json instead of the .claude-plugin one.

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

# Left out: session-cost ships a Python script; team-cost needs shell variables and the GitHub CLI;
# memory was refused twice on 2026-12-26 for "shell command, variable, or character code", with no
# word on which text (its rewording is in git, commit 5e9c467).
SKIP = {"session-cost", "team-cost", "memory"}

DESCRIPTION = (
    "Agent skills for planning, review, loops, worktrees, token use and session handoff. "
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

# On top of EDITS, for OpenAI's copy.
OPENAI_EDITS = {
    "code-review": [
        ('"check what the agent changed", or is\n  looking for a claude code review skill that works in any agent.',
         'or "check what the agent changed".'),
    ],
    "handoff": [('"handoff skill claude", ', "")],
    "loop-guard": [('"claude code loop", ', "")],
    "plan-check": [
        ('"claude code plan mode", ', ""),
        ("Works in any coding\n  agent; in Claude Code, plan mode is the built-in equivalent.", "Works in any coding\n  agent."),
        (re.compile(r"\n## Plan mode in Claude Code\n.*\Z", re.S), ""),
    ],
    "resume": [
        ("every agent (Claude Code, Codex, OpenCode and\n   others)", "every agent"),
        ("(`/resume` in Claude Code) ", ""),
    ],
    "token-diet": [
        ("(/compact, /context, /clear in Claude Code; /compact, /status,\n  /new in Codex)", "(/compact, /status, /new in Codex)"),
        (re.compile(r"\| Need  .*?\| `/status`  \|\n(?=\n)", re.S),
         "| Need                       | Codex CLI  |\n"
         "| -------------------------- | ---------- |\n"
         "| See what fills the context | `/status`  |\n"
         "| Summarize, keep working    | `/compact` |\n"
         "| Start fresh, same project  | `/new`     |\n"
         "| Token usage                | `/status`  |\n"),
        ("Sources, read on 2026-11-29: Claude Code commands reference\n"
         "(<https://code.claude.com/docs/en/commands>) and the Codex CLI slash commands documentation\n",
         "Source, read on 2026-11-29: the Codex CLI slash commands documentation\n"),
        (re.compile(r"For a Claude Code `/compact`, propose the focus.*?about retries`\.\n\n", re.S), ""),
        ("`/usage` in Claude Code or `/status` in Codex", "`/status` in Codex"),
    ],
    "worktree": [("claude code worktrees, ", "")],
}

# What the directory's check named, as far as words can tell. A finding here fails the build.
BANNED = re.compile(
    r"\b(?:CLAUDE|AGENTS|GEMINI)\.md\b|\.mcp\.json|\.claude/|\.codex/|settings(?:\.local)?\.json"
    r"|(?<![\w/])\.env\b|\b(?:npm|npx|pnpm|yarn|pip|pipx|uvx|brew|cargo|curl|wget)\b"
    r"|\b(?:SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit)\b"
    r"|\$\{?[A-Za-z_]|\$\(|\bclaude\s+-|\bcodex\s+(?:resume|exec)\b|/plugin\b|--allowedTools|--no-verify"
    r"|&#\d+;|\b(?:credential|subagent)s?\b"
)


def build(out: Path, openai: bool = False) -> list[str]:
    errors = []
    (out / ".claude-plugin").mkdir(parents=True)
    (out / "skills").mkdir()
    shutil.copy(ROOT / ".claude-plugin/icon.png", out / ".claude-plugin/icon.png")
    shutil.copy(ROOT / "LICENSE", out / "LICENSE")
    shutil.copy(ROOT / "docs/directory/README.md", out / "README.md")
    manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = DESCRIPTION
    if openai:
        shutil.copy(ROOT / "plugin.json", out / "plugin.json")
    else:
        (out / ".claude-plugin/plugin.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    names = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    errors += [f"EDITS names no skill: {n}" for n in {**EDITS, **OPENAI_EDITS} if n not in names or n in SKIP]
    for name in names:
        if name in SKIP:
            continue
        shutil.copytree(ROOT / "skills" / name, out / "skills" / name)
        page = out / "skills" / name / "SKILL.md"
        text = page.read_text(encoding="utf-8")
        for old, new in EDITS.get(name, []) + (OPENAI_EDITS.get(name, []) if openai else []):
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
            for hit in BANNED.finditer("" if '"$schema": ' in line else line):
                errors.append(f"{path.relative_to(out)}:{number}: the directory refuses {hit.group(0)!r}")
            if openai and path.suffix == ".md" and "claude" in line.lower():
                errors.append(f"{path.relative_to(out)}:{number}: names Claude in OpenAI's copy")
    return errors


def main() -> int:
    args = sys.argv[1:]
    if args == ["--check"]:
        with tempfile.TemporaryDirectory() as tmp:
            errors = build(Path(tmp) / "anthropic") + build(Path(tmp) / "openai", openai=True)
    elif len(args) == 2 and args[0] == "--openai":
        errors = build(Path(args[1]), openai=True)
    elif len(args) == 1 and not args[0].startswith("-"):
        errors = build(Path(args[0]))
    else:
        print(__doc__)
        return 2
    for error in errors:
        print(error)
    if not errors:
        print("directory copy ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
