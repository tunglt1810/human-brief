#!/usr/bin/env python3
"""Validate Agent Skills structure, plugin manifests, and repository hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESERVED_MARKETPLACE_NAMES = {
    "claude-code-marketplace",
    "claude-code-plugins",
    "claude-plugins-official",
    "anthropic-marketplace",
    "anthropic-plugins",
    "agent-skills",
    "anthropic-agent-skills",
    "life-sciences",
    "knowledge-work-plugins",
    "claude-for-legal",
    "claude-for-financial-services",
    "financial-services-plugins",
    "first-party-plugins",
    "claude-tag-plugins",
    "claude-community",
    "claude-plugins-community",
    "healthcare",
    "anthropic-plugin-directory",
    "claude-plugin-directory",
    "inline",
    "builtin",
    "skills-dir",
    "synced",
    "claude-plugin-test",
    "constructor",
    "hasOwnProperty",
    "isPrototypeOf",
    "propertyIsEnumerable",
    "toLocaleString",
    "toString",
    "valueOf",
}

MAX_SKILL_LINES = 500
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_COMPAT_LEN = 500

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_PATH_RE = re.compile(r"`((?:references|scripts|assets)/[^`\s]+)`")


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and (
        (value[0] == '"' and value[-1] == '"') or (value[0] == "'" and value[-1] == "'")
    ):
        return value[1:-1]
    return value


def parse_block_scalar(lines: list[str], start: int, indicator: str) -> tuple[str, int]:
    style = indicator[0]
    chomp = indicator[1:] if len(indicator) > 1 else ""

    raw_lines: list[str] = []
    idx = start
    block_indent: int | None = None

    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            raw_lines.append("")
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            break
        if block_indent is None:
            block_indent = indent
        elif indent < block_indent:
            break
        raw_lines.append(line[block_indent:])
        idx += 1

    while raw_lines and raw_lines[-1] == "" and chomp != "+":
        if chomp == "-":
            raw_lines.pop()
        else:
            break

    if style == "|":
        text = "\n".join(raw_lines)
    else:
        paragraphs: list[str] = []
        buf: list[str] = []
        for rl in raw_lines:
            if rl == "":
                if buf:
                    paragraphs.append(" ".join(buf))
                    buf = []
                else:
                    paragraphs.append("")
            else:
                buf.append(rl.strip())
        if buf:
            paragraphs.append(" ".join(buf))
        text = "\n".join(paragraphs)

    if chomp == "-":
        text = text.rstrip("\n")
    elif chomp == "+":
        pass
    else:
        text = text.rstrip("\n")

    return text, idx


def parse_frontmatter(content: str) -> tuple[dict[str, object], str, list[str]]:
    errors: list[str] = []
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, content, ["SKILL.md must start with YAML frontmatter ('---')"]

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        return {}, content, ["SKILL.md frontmatter is missing closing '---'"]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, object] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue

        if line.startswith(" ") or line.startswith("\t"):
            errors.append(f"Unexpected indentation at frontmatter line {i + 2}: {line!r}")
            i += 1
            continue

        if ":" not in line:
            errors.append(f"Invalid frontmatter line {i + 2}: {line!r}")
            i += 1
            continue

        key, raw_val = line.split(":", 1)
        key = key.strip()
        raw_val = raw_val.strip()

        if key in data:
            errors.append(f"Duplicate frontmatter key: {key!r}")

        if raw_val in {">", "|", ">-", "|-", ">+", "|+"}:
            val, next_i = parse_block_scalar(fm_lines, i + 1, raw_val)
            data[key] = val
            i = next_i
            continue

        if raw_val == "":
            nested: dict[str, object] = {}
            j = i + 1
            nested_indent: int | None = None
            while j < len(fm_lines):
                nline = fm_lines[j]
                if not nline.strip() or nline.lstrip().startswith("#"):
                    j += 1
                    continue
                indent = len(nline) - len(nline.lstrip(" "))
                if indent == 0:
                    break
                if nested_indent is None:
                    nested_indent = indent
                if indent != nested_indent:
                    errors.append(
                        f"Inconsistent indentation under {key!r} at line {j + 2}"
                    )
                    j += 1
                    continue
                stripped = nline.strip()
                if ":" not in stripped:
                    errors.append(f"Expected key: value under {key!r} at line {j + 2}")
                    j += 1
                    continue
                nkey, nval = stripped.split(":", 1)
                nkey = nkey.strip()
                nval = nval.strip()
                if nkey in nested:
                    errors.append(f"Duplicate nested key {key}.{nkey}")
                nested[nkey] = strip_quotes(nval) if nval else ""
                j += 1

            data[key] = nested if nested else ""
            i = j
            continue

        data[key] = strip_quotes(raw_val)
        i += 1

    return data, body, errors


def check_relative_references(skill_dir: Path, body: str) -> list[str]:
    errors: list[str] = []
    skill_root = skill_dir.resolve()
    candidates: list[str] = []

    for match in LINK_RE.finditer(body):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        candidates.append(target)

    for match in CODE_PATH_RE.finditer(body):
        candidates.append(match.group(1).strip())

    for raw_target in candidates:
        rel_path = raw_target.split("#", 1)[0].strip()
        if not rel_path:
            continue
        resolved = (skill_root / rel_path).resolve()
        try:
            resolved.relative_to(skill_root)
        except ValueError:
            errors.append(f"Referenced path escapes skill directory: {raw_target}")
            continue
        if not resolved.exists():
            errors.append(f"Referenced path does not exist: {raw_target}")

    return errors


def validate_evals(skill_dir: Path, expected_skill_name: str) -> list[str]:
    errors: list[str] = []
    evals_file = skill_dir / "evals" / "evals.json"
    if not evals_file.exists():
        return errors

    try:
        payload = json.loads(evals_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Invalid JSON in {evals_file}: {exc}"]

    if not isinstance(payload, dict):
        return [f"{evals_file} must be a JSON object"]

    if payload.get("skill_name") != expected_skill_name:
        errors.append(
            f"{evals_file}: skill_name {payload.get('skill_name')!r} != {expected_skill_name!r}"
        )

    evals = payload.get("evals")
    if not isinstance(evals, list) or not evals:
        errors.append(f"{evals_file}: 'evals' must be a non-empty list")
        return errors

    skill_root = skill_dir.resolve()
    for idx, item in enumerate(evals):
        prefix = f"{evals_file} evals[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        if "id" not in item:
            errors.append(f"{prefix}: missing 'id'")
        for field in ("prompt", "expected_output"):
            val = item.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{prefix}: '{field}' must be a non-empty string")
        files = item.get("files")
        if not isinstance(files, list):
            errors.append(f"{prefix}: 'files' must be a list")
        else:
            for file_ref in files:
                if not isinstance(file_ref, str) or not file_ref.strip():
                    errors.append(f"{prefix}: file path must be a non-empty string")
                    continue
                target = (skill_root / file_ref).resolve()
                try:
                    target.relative_to(skill_root)
                except ValueError:
                    errors.append(f"{prefix}: file path escapes skill directory: {file_ref}")
                    continue
                if not target.exists():
                    errors.append(f"{prefix}: missing input file: {file_ref}")

        checks = item.get("expectations") if "expectations" in item else item.get("assertions")
        if not isinstance(checks, list) or not checks or not all(
            isinstance(c, str) and c.strip() for c in checks
        ):
            errors.append(
                f"{prefix}: must include a non-empty list of strings under 'expectations' or 'assertions'"
            )

    return errors


def validate_skill_dir(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"Missing SKILL.md in {skill_dir}"]

    content = skill_md.read_text(encoding="utf-8")
    total_lines = len(content.splitlines())
    if total_lines > MAX_SKILL_LINES:
        errors.append(
            f"{skill_md}: {total_lines} lines exceeds recommended {MAX_SKILL_LINES}-line limit"
        )

    fm, body, parse_errors = parse_frontmatter(content)
    errors.extend(f"{skill_md}: {err}" for err in parse_errors)
    if parse_errors:
        return errors

    unknown_keys = set(fm.keys()) - ALLOWED_FRONTMATTER_KEYS
    if unknown_keys:
        errors.append(
            f"{skill_md}: unsupported frontmatter keys: {sorted(unknown_keys)}"
        )

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"{skill_md}: 'name' is required")
    else:
        if len(name) > MAX_NAME_LEN or not NAME_RE.match(name):
            errors.append(
                f"{skill_md}: 'name' ({name!r}) must be 1-{MAX_NAME_LEN} lowercase alphanumeric/hyphen chars"
            )
        if name != skill_dir.name:
            errors.append(
                f"{skill_md}: 'name' ({name!r}) must match parent directory ({skill_dir.name!r})"
            )

    description = fm.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{skill_md}: 'description' is required and non-empty")
    elif len(description) > MAX_DESC_LEN:
        errors.append(
            f"{skill_md}: 'description' length {len(description)} exceeds {MAX_DESC_LEN}"
        )

    if "compatibility" in fm:
        compat = fm["compatibility"]
        if not isinstance(compat, str) or not (1 <= len(compat) <= MAX_COMPAT_LEN):
            errors.append(
                f"{skill_md}: 'compatibility' must be a string of 1-{MAX_COMPAT_LEN} chars"
            )

    if "metadata" in fm:
        meta = fm["metadata"]
        if not isinstance(meta, dict) or not meta:
            errors.append(f"{skill_md}: 'metadata' must be a non-empty string map")
        else:
            for mk, mv in meta.items():
                if not isinstance(mk, str) or not mk.strip() or not isinstance(mv, str):
                    errors.append(
                        f"{skill_md}: metadata entry {mk!r}: {mv!r} must map non-empty string to string"
                    )

    if "allowed-tools" in fm and not isinstance(fm["allowed-tools"], str):
        errors.append(f"{skill_md}: 'allowed-tools' must be a space-separated string")

    errors.extend(check_relative_references(skill_dir, body))
    if isinstance(name, str) and name:
        errors.extend(validate_evals(skill_dir, name))

    return errors


def check_no_dot_dot(value: object, context: str) -> list[str]:
    errors: list[str] = []
    if isinstance(value, str):
        if ".." in value.split("/"):
            errors.append(f"{context}: path must not contain '..': {value!r}")
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            errors.extend(check_no_dot_dot(item, f"{context}[{idx}]"))
    elif isinstance(value, dict):
        for k, v in value.items():
            errors.extend(check_no_dot_dot(v, f"{context}.{k}"))
    return errors


def validate_plugin_manifests(repo_root: Path) -> list[str]:
    errors: list[str] = []
    plugin_path = repo_root / ".claude-plugin" / "plugin.json"
    marketplace_path = repo_root / ".claude-plugin" / "marketplace.json"

    plugin_data: dict[str, object] | None = None
    if plugin_path.exists():
        try:
            loaded = json.loads(plugin_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid JSON in {plugin_path}: {exc}")
        else:
            if not isinstance(loaded, dict):
                errors.append(f"{plugin_path}: must be a JSON object")
            else:
                plugin_data = loaded
                pname = loaded.get("name")
                if not isinstance(pname, str) or not NAME_RE.match(pname):
                    errors.append(f"{plugin_path}: 'name' must be kebab-case")
                for req in ("version", "description"):
                    val = loaded.get(req)
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"{plugin_path}: '{req}' must be a non-empty string")
                author = loaded.get("author")
                if not isinstance(author, dict) or not isinstance(author.get("name"), str) or not author["name"].strip():
                    errors.append(f"{plugin_path}: 'author.name' must be a non-empty string")
                for path_key in ("skills", "commands", "agents", "hooks", "outputStyles", "workflows"):
                    if path_key in loaded:
                        errors.extend(check_no_dot_dot(loaded[path_key], f"{plugin_path}:{path_key}"))

    if marketplace_path.exists():
        try:
            mdata = json.loads(marketplace_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid JSON in {marketplace_path}: {exc}")
        else:
            if not isinstance(mdata, dict):
                errors.append(f"{marketplace_path}: must be a JSON object")
            else:
                mname = mdata.get("name")
                if not isinstance(mname, str) or not NAME_RE.match(mname):
                    errors.append(f"{marketplace_path}: 'name' must be kebab-case")
                elif mname in RESERVED_MARKETPLACE_NAMES or mname.startswith("claudeai-"):
                    errors.append(f"{marketplace_path}: 'name' ({mname!r}) is reserved")

                mdesc = mdata.get("description")
                if not isinstance(mdesc, str) or not mdesc.strip():
                    errors.append(f"{marketplace_path}: 'description' must be a non-empty string")

                owner = mdata.get("owner")
                if not isinstance(owner, dict) or not isinstance(owner.get("name"), str) or not owner["name"].strip():
                    errors.append(f"{marketplace_path}: 'owner.name' must be a non-empty string")

                plugins = mdata.get("plugins")
                if not isinstance(plugins, list) or not plugins:
                    errors.append(f"{marketplace_path}: 'plugins' must be a non-empty list")
                else:
                    for idx, entry in enumerate(plugins):
                        prefix = f"{marketplace_path}:plugins[{idx}]"
                        if not isinstance(entry, dict):
                            errors.append(f"{prefix}: must be an object")
                            continue
                        ename = entry.get("name")
                        if not isinstance(ename, str) or not NAME_RE.match(ename):
                            errors.append(f"{prefix}: 'name' must be kebab-case")
                        esource = entry.get("source")
                        if isinstance(esource, str):
                            if not (esource == "." or esource.startswith("./")):
                                errors.append(
                                    f"{prefix}: relative 'source' must be '.' or start with './'"
                                )
                            errors.extend(check_no_dot_dot(esource, f"{prefix}.source"))
                            target_root = (repo_root / esource).resolve()
                            if (target_root / ".claude-plugin" / "plugin.json").exists() and "version" in entry:
                                errors.append(
                                    f"{prefix}: omit 'version' when target already defines .claude-plugin/plugin.json"
                                )
                        elif not isinstance(esource, dict):
                            errors.append(f"{prefix}: 'source' must be a relative path or source object")

                if plugin_data and isinstance(plugins, list) and plugins:
                    first = plugins[0]
                    if isinstance(first, dict) and first.get("source") in {".", "./"}:
                        if first.get("name") != plugin_data.get("name"):
                            errors.append(
                                f"{marketplace_path}: root plugin entry name should match plugin.json name"
                            )

    return errors


def validate_repo_hygiene(repo_root: Path) -> list[str]:
    errors: list[str] = []
    for path in repo_root.rglob("*"):
        if ".git" in path.parts:
            continue
        name = path.name
        if name == ".DS_Store" or name.startswith("._") or "__MACOSX" in path.parts:
            errors.append(f"Disallowed macOS artifact in repository: {path.relative_to(repo_root)}")
    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    skills_root = repo_root / "skills"
    all_errors: list[str] = []

    if not skills_root.is_dir():
        print("FAIL: missing skills/ directory")
        return 1

    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    if not skill_dirs:
        print("FAIL: no skill directories found under skills/")
        return 1

    for skill_dir in skill_dirs:
        skill_errors = validate_skill_dir(skill_dir)
        if skill_errors:
            all_errors.extend(skill_errors)
        else:
            print(f"OK: skill {skill_dir.name} passed Agent Skills validation")

    manifest_errors = validate_plugin_manifests(repo_root)
    if manifest_errors:
        all_errors.extend(manifest_errors)
    else:
        print("OK: plugin and marketplace manifests passed validation")

    hygiene_errors = validate_repo_hygiene(repo_root)
    if hygiene_errors:
        all_errors.extend(hygiene_errors)
    else:
        print("OK: repository hygiene check passed")

    if all_errors:
        for err in all_errors:
            print(f"FAIL: {err}")
        return 1

    print("PASS: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
