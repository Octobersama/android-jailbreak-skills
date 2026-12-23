#!/usr/bin/env python3
"""Deterministic repository checks; no device or network access.

Frontmatter validation targets the project's restricted YAML subset: top-level
scalar key: value pairs, with JSON-compatible double-quoted strings and closed
single-quoted strings using doubled-quote escaping.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_LICENSE = "HL3-CL-LAW-MEDIA-MIL-SV"
SKIP_PARTS = {".git", ".codegraph", ".scratch", "__pycache__"}
REQUIRED_SKILL_REFS = {
    "android-jailbreak": {
        "candidate-screening.md",
        "cve-workflow.md",
        "device-profile.md",
        "safety.md",
        "state-machine.md",
        "workspace.md",
    },
    "cve-catalog": {"catalog.md"},
    "poc-library": {"pocs.md", "projects.md"},
}
FORBIDDEN_SUFFIXES = {".apk", ".img", ".bin", ".zip", ".tar", ".gz", ".log", ".swp"}
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."),
]

errors: list[str] = []


def err(path: Path | str, message: str) -> None:
    rel = Path(path).relative_to(ROOT) if isinstance(path, Path) else path
    errors.append(f"{rel}: {message}")


def files_in_tree() -> list[Path]:
    return [
        p
        for p in ROOT.rglob("*")
        if p.is_file() and not any(part in SKIP_PARTS for part in p.relative_to(ROOT).parts)
    ]


def tracked_paths() -> list[str] | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return [p for p in out.decode("utf-8", "replace").split("\0") if p]


def parse_scalar(value: str) -> object:
    value = value.strip()
    if not value or value.startswith("#"):
        return None
    if value.startswith('"'):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid or unterminated double-quoted scalar: {exc.msg}") from exc
        if not isinstance(parsed, str):
            raise ValueError("double-quoted scalar must be a string")
        return parsed
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ValueError("unterminated single-quoted scalar")
        inner = value[1:-1]
        if "'" in inner.replace("''", ""):
            raise ValueError("unescaped single quote in single-quoted scalar")
        return inner.replace("''", "'")
    if value[0] in "[{":
        raise ValueError("YAML arrays and mappings are not supported in the restricted subset")
    if value[0] in "|>&*!%@`":
        raise ValueError("YAML block scalars, anchors, aliases, tags and directives are not supported")
    if ":" in value:
        raise ValueError("unquoted scalar must not contain ':'")
    if "#" in value:
        raise ValueError("unquoted scalar must not contain '#'")
    lower = value.lower()
    if lower in {"true", "false"}:
        return lower == "true"
    if lower in {"null", "~"}:
        return None
    if re.fullmatch(r"[-+]?\d+", value):
        return int(value)
    if re.fullmatch(r"[-+]?(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?", value):
        return float(value)
    return value


def parse_frontmatter(text: str, path: Path) -> dict[str, object]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        err(path, "missing opening YAML frontmatter delimiter")
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        err(path, "missing closing YAML frontmatter delimiter")
        return {}
    fields: dict[str, object] = {}
    for i, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace() or ":" not in line:
            err(path, f"frontmatter line {i} is not a top-level key: value pair")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            err(path, f"invalid frontmatter key {key!r}")
            continue
        if key in fields:
            err(path, f"duplicate frontmatter key {key!r}")
            continue
        try:
            fields[key] = parse_scalar(value)
        except ValueError as exc:
            err(path, f"frontmatter line {i}: {exc}")
    if not "\n".join(lines[end + 1 :]).strip():
        err(path, "empty skill body")
    return fields


def check_skills() -> tuple[int, dict[str, Path]]:
    skills: dict[str, Path] = {}
    for skill_dir in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            err(skill_dir, "skill directory has no SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        fields = parse_frontmatter(text, skill_file)
        name = fields.get("name")
        description = fields.get("description")
        license_id = fields.get("license")
        if name is None:
            err(skill_file, "missing required name field")
        elif not isinstance(name, str) or not name:
            err(skill_file, "name must be a non-empty string")
        else:
            if len(name) > 64:
                err(skill_file, f"name is {len(name)} chars (max 64)")
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                err(skill_file, f"invalid skill name {name!r}")
            if name != skill_dir.name:
                err(skill_file, f"name {name!r} does not match directory {skill_dir.name!r}")
        if description is None:
            err(skill_file, "missing required description field")
        elif not isinstance(description, str) or not description.strip():
            err(skill_file, "description must be a non-empty string")
        elif len(description) > 1024:
            err(skill_file, f"description is {len(description)} chars (max 1024)")
        if "compatibility" in fields:
            compatibility = fields["compatibility"]
            if not isinstance(compatibility, str) or not (1 <= len(compatibility) <= 500):
                err(skill_file, "compatibility must be a string of 1..500 chars")
        if license_id is None:
            err(skill_file, "missing license field")
        elif not isinstance(license_id, str) or not license_id:
            err(skill_file, "license must be a non-empty string")
        elif license_id != EXPECTED_LICENSE:
            err(skill_file, f"license {license_id!r} does not match project license")
        skills[skill_dir.name] = skill_file
        is_cve_skill = bool(re.fullmatch(r"cve-\d{4}-\d+", skill_dir.name))
        refs_dir = skill_dir / "references"
        if refs_dir.exists() and not refs_dir.is_dir():
            err(refs_dir, "references must be a directory")
        required = REQUIRED_SKILL_REFS.get(skill_dir.name, set())
        if is_cve_skill:
            required = {"process.md", "adapted-projects.md"}
        for ref in sorted(required):
            target = refs_dir / ref
            if not target.is_file() or not target.read_text(encoding="utf-8").strip():
                err(target, f"required reference missing or empty for {skill_dir.name}")
        # Check inline resource paths in the skill entry file.
        skill_root = skill_dir.resolve()
        for token in re.findall(r"`([^`]+)`", text):
            token = token.strip()
            if not token.startswith(("references/", "scripts/", "assets/")):
                continue
            if any(ch in token for ch in "<>*?[]"):
                continue
            target = (skill_dir / token).resolve()
            try:
                target.relative_to(skill_root)
            except ValueError:
                err(skill_file, f"resource path escapes skill directory: {token}")
                continue
            if not target.exists():
                err(skill_file, f"resource path does not exist: {token}")
    expected_dirs = {"android-jailbreak", "cve-catalog", "poc-library"}
    missing_aux = sorted(expected_dirs - set(skills))
    for name in missing_aux:
        err("skills", f"required auxiliary skill missing: {name}")
    return len(skills), skills


def check_markdown_links(files: list[Path]) -> int:
    checked = 0
    inline_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    ref_re = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?(?:\s+.*)?$")
    for md in sorted(p for p in files if p.suffix.lower() == ".md"):
        rel = md.relative_to(ROOT)
        lines = md.read_text(encoding="utf-8").splitlines()
        in_fence = False
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            targets: list[str] = []
            targets.extend(m.group(1) for m in inline_re.finditer(line))
            ref = ref_re.match(line)
            if ref:
                targets.append(ref.group(1))
            for raw in targets:
                target = raw.strip()
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1]
                if not target or target.startswith("#"):
                    continue
                parsed = urlparse(target)
                if parsed.scheme or parsed.netloc or target.startswith("data:"):
                    continue
                target = target.split()[0].split("#", 1)[0].split("?", 1)[0]
                target = unquote(target)
                if not target:
                    continue
                checked += 1
                if target.startswith("/"):
                    err(md, f"line {i}: absolute local link is not portable: {raw}")
                    continue
                resolved = (md.parent / target).resolve()
                try:
                    resolved.relative_to(ROOT.resolve())
                except ValueError:
                    err(md, f"line {i}: local link escapes repository: {raw}")
                    continue
                if not resolved.exists():
                    err(md, f"line {i}: local link target missing: {raw}")
    return checked


def check_evals(skills: dict[str, Path]) -> int:
    count = 0
    eval_root = ROOT / "evals"
    json_files = sorted(eval_root.rglob("*.json")) if eval_root.is_dir() else []
    if not json_files:
        err(eval_root, "no evaluation case JSON files found")
        return count
    top_readme = eval_root / "README.md"
    if not top_readme.is_file() or not top_readme.read_text(encoding="utf-8").strip():
        err(top_readme, "evaluation README missing or empty")
    for json_file in json_files:
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            err(json_file, f"invalid JSON: {exc}")
            continue
        if not isinstance(data, dict):
            err(json_file, "top level must be an object")
            continue
        skill = data.get("skill")
        if not isinstance(skill, str) or not skill:
            err(json_file, "missing skill field")
        elif skill not in skills:
            err(json_file, f"unknown skill {skill!r}")
        cases = data.get("cases")
        if not isinstance(cases, list) or not cases:
            err(json_file, "cases must be a non-empty array")
            continue
        seen: set[str] = set()
        ids: list[str] = []
        for case in cases:
            if not isinstance(case, dict):
                err(json_file, "case must be an object")
                continue
            case_id = case.get("id")
            if not isinstance(case_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", case_id):
                err(json_file, f"invalid case id {case_id!r}")
                continue
            if case_id in seen:
                err(json_file, f"duplicate case id {case_id!r}")
            seen.add(case_id)
            ids.append(case_id)
            for key in ("context", "prompt"):
                if not isinstance(case.get(key), str) or not case[key].strip():
                    err(json_file, f"case {case_id} missing non-empty {key}")
            assertions = case.get("assertions")
            if not isinstance(assertions, list) or not assertions:
                err(json_file, f"case {case_id} assertions must be a non-empty array")
            elif not all(isinstance(a, str) and a.strip() for a in assertions):
                err(json_file, f"case {case_id} assertions must contain non-empty strings")
            count += 1
        readme = json_file.parent / "README.md"
        if not readme.is_file() or not readme.read_text(encoding="utf-8").strip():
            err(readme, f"evaluation workflow README missing or empty for {json_file.parent.name}")
            continue
        readme_text = readme.read_text(encoding="utf-8")
        for case_id in ids:
            if f"`{case_id}`" not in readme_text:
                err(readme, f"case id not documented: {case_id}")
    return count


def check_forbidden_content(files: list[Path]) -> int:
    checked = 0
    tracked = tracked_paths()
    candidates = [ROOT / p for p in tracked] if tracked is not None else files
    for path in candidates:
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        parts = set(rel.parts)
        if parts & {".scratch", "artifacts", ".codegraph"}:
            err(path, "temporary or generated artifact is tracked")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            err(path, f"forbidden tracked artifact suffix: {path.suffix}")
    for path in files:
        rel = path.relative_to(ROOT)
        if path.suffix.lower() not in {".md", ".json", ".yml", ".yaml", ".py", ".txt", ".sh"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        checked += 1
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                err(path, f"suspected secret matching {pattern.pattern}")
    return checked


def check_project_consistency(files: list[Path]) -> None:
    license_file = ROOT / "LICENSE"
    if not license_file.is_file() or not license_file.read_text(encoding="utf-8").strip():
        err(license_file, "distribution license file missing or empty")
    for name in ("README.md", "AGENTS.md", "GLOSSARY.md", "skills/README.md", "docs/third-party-notices.md", "evals/README.md"):
        if not (ROOT / name).is_file():
            err(ROOT / name, "required project document missing")
    readme = ROOT / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8")
        for skill in ("android-jailbreak", "cve-catalog", "poc-library"):
            if f"skills/{skill}/SKILL.md" not in text and f"`{skill}`" not in text:
                err(readme, f"README does not mention required skill {skill}")
        if EXPECTED_LICENSE not in text:
            err(readme, "README does not state project license identifier")
    gitignore = ROOT / ".gitignore"
    if not gitignore.is_file() or "/.scratch/" not in gitignore.read_text(encoding="utf-8"):
        err(gitignore, "must ignore local .scratch/ ticket workspace")
    if not (ROOT / "docs" / "third-party-notices.md").is_file():
        err("docs/third-party-notices.md", "third-party notice document missing")


def main() -> int:
    files = files_in_tree()
    skill_count, skills = check_skills()
    markdown_links = check_markdown_links(files)
    eval_cases = check_evals(skills)
    secret_checked = check_forbidden_content(files)
    check_project_consistency(files)
    if errors:
        print(f"Static check failed with {len(errors)} error(s):", file=sys.stderr)
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 1
    print(
        f"Static check passed: {skill_count} skills, {markdown_links} local links, "
        f"{eval_cases} evaluation cases, {secret_checked} scanned files."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
