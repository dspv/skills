#!/usr/bin/env python3
"""
check-skills.py: validate every skills/*/SKILL.md against the Agent Skills
specification (https://agentskills.io/specification), and the plugin manifests.

Frontmatter rules (the spec's, enforced as errors):
- The file starts with a `---` line and the frontmatter ends at the next one.
- Only the spec's fields: name, description, license, compatibility,
  metadata, allowed-tools.
- name: 1 to 64 characters, a-z, 0-9 and hyphens, no leading, trailing or
  double hyphen, and the same as the skill's directory name.
- description: 1 to 1024 characters.
- compatibility: 1 to 500 characters, when present.
- metadata: a map of string keys to string values, when present.
- allowed-tools: a space-separated string, when present.

This repository's own rules (docs/maintainers.md):
- SKILL.md has a body after the frontmatter, and is at most 500 lines.
- Every skill name is unique.
- .claude-plugin/marketplace.json and plugin.json parse, and the marketplace's
  plugin entry carries the same name as plugin.json.
- plugin.json (Agent Plugins, for Codex, Cursor and Copilot) and
  gemini-extension.json carry the same name and version as
  .claude-plugin/plugin.json, and plugin.json has the standard's fields only.

The frontmatter is read by a small parser of the YAML the spec uses
(`key: value`, quoted values, `>` and `|` block scalars, and one level of
mapping under `metadata`), so the check needs nothing beyond Python's
standard library. Anything else (lists, flow mappings, anchors) is refused:
keep the frontmatter to the spec's shapes.

Usage:
  python3 scripts/check-skills.py   # exit 1 and list every problem
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

ALLOWED_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REQUIRED_FIELDS = ("name", "description")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_COMPATIBILITY = 500
MAX_LINES = 500

# https://agent-plugins.org/schemas/1.0.0/plugin.schema.json allows no other field.
AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
AGENT_PLUGINS_FIELDS = {
    "$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords",
    "extensions",
}

KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$")


class FrontmatterError(Exception):
    pass


def unquote(raw: str, where: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    if raw[0] == '"':
        if len(raw) < 2 or raw[-1] != '"':
            raise FrontmatterError(f"{where}: unterminated double-quoted value")
        try:
            return json.loads(raw)
        except json.JSONDecodeError as err:
            raise FrontmatterError(f"{where}: bad double-quoted value ({err.msg})") from err
    if raw[0] == "'":
        if len(raw) < 2 or raw[-1] != "'":
            raise FrontmatterError(f"{where}: unterminated single-quoted value")
        return raw[1:-1].replace("''", "'")
    if raw[0] in "[{&*!|>@`%":
        raise FrontmatterError(f"{where}: value starts with {raw[0]!r}; quote it or use the spec's shapes")
    if " #" in raw:
        raw = raw.split(" #", 1)[0].rstrip()
    if ": " in raw:
        raise FrontmatterError(f"{where}: unquoted value contains ': '; put it in quotes")
    return raw


def block_scalar(indicator: str, lines: list[str], where: str) -> str:
    style, chomp = indicator[0], indicator[1:]
    if chomp not in ("", "-", "+"):
        raise FrontmatterError(f"{where}: unsupported block indicator {indicator!r}")
    indents = [len(x) - len(x.lstrip(" ")) for x in lines if x.strip()]
    if not indents:
        return ""
    cut = min(indents)
    body = [x[cut:] if x.strip() else "" for x in lines]
    if style == "|":
        text = "\n".join(body)
    else:
        paragraphs, current = [], []
        for x in body:
            if x == "":
                paragraphs.append(" ".join(current))
                current = []
            else:
                current.append(x)
        paragraphs.append(" ".join(current))
        text = "\n".join(p for p in paragraphs)
    text = text.rstrip("\n")
    if chomp == "+":
        return text + "\n"
    if chomp == "-":
        return text
    return text + "\n"


def parse_frontmatter(lines: list[str], where: str) -> dict:
    """Parse the lines between the two `---` markers."""
    data: dict = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0] in " \t":
            raise FrontmatterError(f"{where}: line {i + 2}: unexpected indentation")
        m = KEY_RE.match(line.rstrip())
        if not m:
            raise FrontmatterError(f"{where}: line {i + 2}: expected `key: value`")
        key, raw = m.group(1), (m.group(2) or "").strip()
        if key in data:
            raise FrontmatterError(f"{where}: field {key!r} appears twice")
        j = i + 1
        while j < len(lines) and (not lines[j].strip() or lines[j][0] in " \t"):
            j += 1
        nested = lines[i + 1 : j]
        while nested and not nested[-1].strip():
            nested.pop()
        if raw[:1] in ("|", ">"):
            data[key] = block_scalar(raw, nested, f"{where}: {key}")
        elif raw == "":
            if any("\t" in x[: len(x) - len(x.lstrip())] for x in nested):
                raise FrontmatterError(f"{where}: {key}: tabs in indentation")
            mapping: dict = {}
            for k, sub in enumerate(nested):
                if not sub.strip() or sub.lstrip().startswith("#"):
                    continue
                if sub.lstrip().startswith("- "):
                    raise FrontmatterError(f"{where}: {key}: lists are not part of the spec's frontmatter")
                sm = KEY_RE.match(sub.strip())
                if not sm:
                    raise FrontmatterError(f"{where}: {key}: line {i + k + 3}: expected `key: value`")
                if sm.group(2) is None or sm.group(2).strip()[:1] in ("|", ">"):
                    raise FrontmatterError(f"{where}: {key}.{sm.group(1)}: give a one-line string value")
                mapping[sm.group(1)] = unquote(sm.group(2), f"{where}: {key}.{sm.group(1)}")
            data[key] = mapping if nested else ""
        else:
            if nested:
                raise FrontmatterError(f"{where}: {key}: a plain value cannot continue on the next line")
            data[key] = unquote(raw, f"{where}: {key}")
        i = j
    return data


def check_skill(skill_md: Path) -> tuple[str | None, list[str]]:
    rel = skill_md.relative_to(ROOT)
    text = skill_md.read_text(encoding="utf-8")
    lines = text.split("\n")
    if not lines or lines[0].rstrip() != "---":
        return None, [f"{rel}: must start with a `---` frontmatter line"]
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].rstrip() == "---")
    except StopIteration:
        return None, [f"{rel}: frontmatter has no closing `---` line"]
    try:
        meta = parse_frontmatter(lines[1:end], str(rel))
    except FrontmatterError as err:
        return None, [str(err)]

    errors = []
    extra = sorted(set(meta) - ALLOWED_FIELDS)
    if extra:
        errors.append(f"{rel}: fields outside the spec: {', '.join(extra)} (allowed: {', '.join(sorted(ALLOWED_FIELDS))})")
    for field in REQUIRED_FIELDS:
        if field not in meta:
            errors.append(f"{rel}: missing required field {field!r}")

    name = meta.get("name")
    if "name" in meta:
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{rel}: name must be a non-empty string")
            name = None
        else:
            if len(name) > MAX_NAME:
                errors.append(f"{rel}: name is {len(name)} characters (max {MAX_NAME})")
            if not NAME_RE.match(name):
                errors.append(f"{rel}: name {name!r}: only a-z, 0-9 and single hyphens, not at the start or end")
            if name != skill_md.parent.name:
                errors.append(f"{rel}: name {name!r} differs from its directory {skill_md.parent.name!r}")

    if "description" in meta:
        desc = meta["description"]
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f"{rel}: description must be a non-empty string")
        elif len(desc) > MAX_DESCRIPTION:
            errors.append(f"{rel}: description is {len(desc)} characters (max {MAX_DESCRIPTION})")

    if "compatibility" in meta:
        comp = meta["compatibility"]
        if not isinstance(comp, str) or not comp.strip():
            errors.append(f"{rel}: compatibility must be a non-empty string")
        elif len(comp) > MAX_COMPATIBILITY:
            errors.append(f"{rel}: compatibility is {len(comp)} characters (max {MAX_COMPATIBILITY})")

    if "license" in meta and (not isinstance(meta["license"], str) or not meta["license"].strip()):
        errors.append(f"{rel}: license must be a non-empty string")

    if "metadata" in meta and not isinstance(meta["metadata"], dict):
        errors.append(f"{rel}: metadata must be a map of string keys to string values")

    if "allowed-tools" in meta and (not isinstance(meta["allowed-tools"], str) or not meta["allowed-tools"].strip()):
        errors.append(f"{rel}: allowed-tools must be a space-separated string")

    if not "\n".join(lines[end + 1 :]).strip():
        errors.append(f"{rel}: has no instructions after the frontmatter")
    count = len(text.splitlines())
    if count > MAX_LINES:
        errors.append(f"{rel}: {count} lines (max {MAX_LINES}); move detail into references/")
    return name, errors


def check_manifests() -> list[str]:
    errors = []
    loaded = {}
    for rel in (".claude-plugin/marketplace.json", ".claude-plugin/plugin.json", "plugin.json",
                "gemini-extension.json"):
        path = ROOT / rel
        try:
            loaded[rel] = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            errors.append(f"{rel}: missing")
        except json.JSONDecodeError as err:
            errors.append(f"{rel}: invalid JSON ({err})")
    market = loaded.get(".claude-plugin/marketplace.json")
    plugin = loaded.get(".claude-plugin/plugin.json")
    if market is not None:
        for field in ("name", "owner", "plugins"):
            if field not in market:
                errors.append(f".claude-plugin/marketplace.json: missing {field!r}")
    if market is not None and plugin is not None:
        names = [p.get("name") for p in market.get("plugins", []) if p.get("source") in ("./", ".")]
        if plugin.get("name") not in names:
            errors.append(
                ".claude-plugin/marketplace.json: no plugin entry with source \"./\" named "
                f"{plugin.get('name')!r}, as plugin.json is"
            )
    for rel in ("plugin.json", "gemini-extension.json"):
        other = loaded.get(rel)
        for field in ("name", "version"):
            if other is not None and plugin is not None and other.get(field) != plugin.get(field):
                errors.append(
                    f"{rel}: {field} is {other.get(field)!r}, .claude-plugin/plugin.json has {plugin.get(field)!r}"
                )
    shared = loaded.get("plugin.json")
    if shared is not None:
        if shared.get("$schema") != AGENT_PLUGINS_SCHEMA:
            errors.append(f"plugin.json: $schema must be {AGENT_PLUGINS_SCHEMA}")
        extra = sorted(set(shared) - AGENT_PLUGINS_FIELDS)
        if extra:
            errors.append(f"plugin.json: fields outside the Agent Plugins standard: {', '.join(extra)}")
        face = shared.get("extensions", {}).get("com.openai", {}).get("interface", {})
        for field in ("logo", "composerIcon"):
            if field in face and not (ROOT / face[field]).is_file():
                errors.append(f"plugin.json: {field} {face[field]!r} is not a file here")
    return errors


def main() -> int:
    errors = check_manifests()
    seen: dict[str, Path] = {}
    files = sorted(SKILLS.glob("*/SKILL.md")) if SKILLS.is_dir() else []
    for skill_md in files:
        name, errs = check_skill(skill_md)
        errors.extend(errs)
        if name:
            if name in seen:
                errors.append(f"{skill_md.relative_to(ROOT)}: name {name!r} already used by {seen[name]}")
            seen[name] = skill_md.relative_to(ROOT)
    for child in sorted(SKILLS.iterdir()) if SKILLS.is_dir() else []:
        if child.is_dir() and not (child / "SKILL.md").is_file():
            errors.append(f"{child.relative_to(ROOT)}: a skill directory needs a SKILL.md (exact case)")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"skills ok: {len(files)} SKILL.md checked against the Agent Skills spec; manifests ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
