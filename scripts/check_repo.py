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
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import render_cve_skills  # noqa: E402

EXPECTED_LICENSE = "HL3-LAW-MEDIA-MIL-SV"
SKIP_PARTS = {".git", ".codegraph", ".scratch", "__pycache__"}
MAIN_SKILL_NAME = "android-jailbreak"
MAIN_SKILL_REL = Path("skills") / MAIN_SKILL_NAME
KNOWLEDGE_REL = MAIN_SKILL_REL / "references" / "knowledge"
GUIDE_PURPOSE_PREFIX = "> 用途与加载时机："
CVE_HELPER_NAME_RE = re.compile(r"cve-\d{4}-\d+")
REQUIRED_SKILL_REFS = {
    MAIN_SKILL_NAME: {
        "candidate-screening.md",
        "cve-workflow.md",
        "device-profile.md",
        "safety.md",
        "state-machine.md",
        "workspace.md",
    },
}
REQUIRED_KNOWLEDGE_REFS = {
    "poc-library": {"pocs.md", "projects.md"},
    "cve-catalog": {"catalog.md"},
}
FORBIDDEN_SUFFIXES = {".apk", ".img", ".bin", ".zip", ".tar", ".gz", ".log", ".swp"}
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."),
]
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:[\\/]")
VERSION_RE = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")
SECRET_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".py", ".txt", ".sh"}


@dataclass
class CheckContext:
    root: Path
    errors: list[str] = field(default_factory=list)

    def error(self, path: Path | str, message: str) -> None:
        if isinstance(path, Path):
            try:
                display = path.relative_to(self.root).as_posix()
            except ValueError:
                display = str(path)
        else:
            display = path
        self.errors.append(f"{display}: {message}")

    def read_text(self, path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            self.error(path, f"unable to read file: {exc}")
            return None

    def is_resolved_within(self, path: Path, boundary: Path) -> bool:
        try:
            path.relative_to(boundary)
            return True
        except ValueError:
            return False

    def is_within(self, path: Path, boundary: Path) -> bool:
        try:
            resolved = path.resolve(strict=False)
            boundary_resolved = boundary.resolve(strict=False)
        except (OSError, RuntimeError, ValueError):
            return False
        return self.is_resolved_within(resolved, boundary_resolved)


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


def parse_frontmatter(
    text: str, path: Path, report: Callable[[Path, str], None]
) -> dict[str, object]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        report(path, "missing opening YAML frontmatter delimiter")
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        report(path, "missing closing YAML frontmatter delimiter")
        return {}
    fields: dict[str, object] = {}
    for i, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace() or ":" not in line:
            report(path, f"frontmatter line {i} is not a top-level key: value pair")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            report(path, f"invalid frontmatter key {key!r}")
            continue
        if key in fields:
            report(path, f"duplicate frontmatter key {key!r}")
            continue
        try:
            fields[key] = parse_scalar(value)
        except ValueError as exc:
            report(path, f"frontmatter line {i}: {exc}")
    if not "\n".join(lines[end + 1 :]).strip():
        report(path, "empty skill body")
    return fields


class RepoChecker:
    def __init__(self, root: Path = ROOT) -> None:
        self.ctx = CheckContext(root=root)

    @property
    def root(self) -> Path:
        return self.ctx.root

    @property
    def errors(self) -> list[str]:
        return self.ctx.errors

    def error(self, path: Path | str, message: str) -> None:
        self.ctx.error(path, message)

    def files_in_tree(self) -> list[Path]:
        result: list[Path] = []
        try:
            root_resolved = self.root.resolve(strict=True)
        except (OSError, RuntimeError, ValueError) as exc:
            self.error(self.root, f"cannot resolve repository root: {exc}")
            return result

        def walk(directory: Path, ancestors: tuple[Path, ...]) -> None:
            try:
                entries = sorted(directory.iterdir(), key=lambda path: path.name)
            except OSError as exc:
                self.error(directory, f"cannot read directory: {exc}")
                return
            for entry in entries:
                if entry.name in SKIP_PARTS:
                    continue
                try:
                    resolved = entry.resolve(strict=True)
                except (OSError, RuntimeError, ValueError) as exc:
                    self.error(entry, f"broken or unresolved symbolic link: {exc}")
                    continue
                # Exclusions apply to visible directory names, not to resolved
                # symlink targets; otherwise a visible entry could hide behind
                # an excluded directory's real path.
                if not self.ctx.is_resolved_within(resolved, root_resolved):
                    if entry.is_dir():
                        self.error(entry, "directory resolves outside repository")
                    else:
                        self.error(entry, "file resolves outside repository")
                    continue
                try:
                    is_dir = entry.is_dir()
                    is_file = entry.is_file()
                except OSError as exc:
                    self.error(entry, f"cannot inspect path: {exc}")
                    continue
                if is_dir:
                    if resolved in ancestors:
                        self.error(entry, "symbolic link cycle in directory traversal")
                        continue
                    walk(entry, ancestors + (resolved,))
                elif is_file:
                    result.append(entry)
                elif entry.is_symlink():
                    self.error(entry, "broken or unresolved symbolic link")

        walk(self.root, (root_resolved,))
        return sorted(result, key=lambda p: p.relative_to(self.root).as_posix())

    def tracked_paths(self) -> list[str] | None:
        try:
            out = subprocess.check_output(
                ["git", "-C", str(self.root), "ls-files", "-z"],
                stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.CalledProcessError):
            return None
        return sorted(p for p in out.decode("utf-8", "replace").split("\0") if p)

    def _check_resource_tokens(
        self,
        text: str,
        base_dir: Path,
        skill_root: Path,
        source: Path,
        prefixes: tuple[str, ...],
    ) -> None:
        for token in re.findall(r"`([^`]+)`", text):
            token = token.strip()
            if not token.startswith(prefixes):
                continue
            if token in {"references/", "scripts/", "assets/"}:
                continue
            if any(ch in token for ch in "<>*?[]"):
                continue
            target = (base_dir / token).resolve()
            if not self.ctx.is_within(target, skill_root):
                self.error(source, f"resource path escapes skill directory: {token}")
                continue
            if not target.exists():
                self.error(source, f"resource path does not exist: {token}")

    def _validate_main_skill(self, skill_dir: Path, required: set[str]) -> Path | None:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            self.error(skill_dir, "skill directory has no SKILL.md")
            return None
        text = self.ctx.read_text(skill_file)
        if text is None:
            return None
        fields = parse_frontmatter(text, skill_file, self.error)
        name = fields.get("name")
        description = fields.get("description")
        license_id = fields.get("license")
        if name is None:
            self.error(skill_file, "missing required name field")
        elif not isinstance(name, str) or not name:
            self.error(skill_file, "name must be a non-empty string")
        else:
            if len(name) > 64:
                self.error(skill_file, f"name is {len(name)} chars (max 64)")
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                self.error(skill_file, f"invalid skill name {name!r}")
            if name != skill_dir.name:
                self.error(skill_file, f"name {name!r} does not match directory {skill_dir.name!r}")
        if description is None:
            self.error(skill_file, "missing required description field")
        elif not isinstance(description, str) or not description.strip():
            self.error(skill_file, "description must be a non-empty string")
        elif len(description) > 1024:
            self.error(skill_file, f"description is {len(description)} chars (max 1024)")
        if "compatibility" in fields:
            compatibility = fields["compatibility"]
            if not isinstance(compatibility, str) or not (1 <= len(compatibility) <= 500):
                self.error(skill_file, "compatibility must be a string of 1..500 chars")
        if license_id is None:
            self.error(skill_file, "missing license field")
        elif not isinstance(license_id, str) or not license_id:
            self.error(skill_file, "license must be a non-empty string")
        elif license_id != EXPECTED_LICENSE:
            self.error(skill_file, f"license {license_id!r} does not match project license")
        refs_dir = skill_dir / "references"
        if refs_dir.exists() and not refs_dir.is_dir():
            self.error(refs_dir, "references must be a directory")
        for ref in sorted(required):
            target = refs_dir / ref
            if not target.is_file():
                self.error(target, f"required reference missing or empty for {skill_dir.name}")
                continue
            content = self.ctx.read_text(target)
            if content is not None and not content.strip():
                self.error(target, f"required reference missing or empty for {skill_dir.name}")
        self._check_resource_tokens(
            text,
            skill_dir,
            skill_dir.resolve(),
            skill_file,
            ("references/", "scripts/", "assets/"),
        )
        return skill_file

    def _check_required_refs(self, package_dir: Path, required: set[str]) -> None:
        refs_dir = package_dir / "references"
        if refs_dir.exists() and not refs_dir.is_dir():
            self.error(refs_dir, "references must be a directory")
            return
        for ref in sorted(required):
            target = refs_dir / ref
            if not target.is_file():
                self.error(target, f"required reference missing or empty for {package_dir.name}")
                continue
            content = self.ctx.read_text(target)
            if content is not None and not content.strip():
                self.error(target, f"required reference missing or empty for {package_dir.name}")

    def _validate_knowledge_guide(self, package_dir: Path, required: set[str]) -> None:
        guide_file = package_dir / "GUIDE.md"
        if not guide_file.is_file():
            self.error(package_dir, "knowledge package has no GUIDE.md")
            return
        text = self.ctx.read_text(guide_file)
        if text is None:
            return
        lines = text.splitlines()
        title = next((line for line in lines if line.startswith("# ")), None)
        if lines and lines[0] == "---":
            self.error(guide_file, "knowledge GUIDE.md must be plain Markdown without YAML frontmatter")
        if title is None:
            self.error(guide_file, "knowledge GUIDE.md missing level-1 heading")
        elif CVE_HELPER_NAME_RE.fullmatch(package_dir.name):
            cve_id = "CVE-" + package_dir.name[4:].upper()
            pattern = rf"(?<![0-9A-Za-z-]){re.escape(cve_id)}(?![0-9A-Za-z])"
            if not re.search(pattern, title, re.IGNORECASE):
                self.error(
                    guide_file,
                    f"level-1 heading CVE id does not match directory name {package_dir.name}",
                )
        if not any(line.startswith(GUIDE_PURPOSE_PREFIX) for line in lines):
            self.error(guide_file, f"knowledge GUIDE.md missing purpose line {GUIDE_PURPOSE_PREFIX!r}")
        self._check_required_refs(package_dir, required)
        skill_root = (self.root / MAIN_SKILL_REL).resolve()
        self._check_resource_tokens(
            text,
            package_dir,
            skill_root,
            guide_file,
            ("references/", "scripts/", "assets/", "../"),
        )
        for markdown in sorted(package_dir.rglob("*.md")):
            if markdown == guide_file or not markdown.is_file():
                continue
            markdown_text = self.ctx.read_text(markdown)
            if markdown_text is None:
                continue
            self._check_resource_tokens(
                markdown_text,
                markdown.parent,
                skill_root,
                markdown,
                ("references/", "scripts/", "assets/", "../"),
            )

    def _catalog_coverage(self, catalog: Path) -> set[str] | None:
        text = self.ctx.read_text(catalog)
        if text is None:
            return None
        expected: set[str] = set()
        seen: set[str] = set()
        level: str | None = None
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                match = re.match(r"^## ([一二三四])级", line)
                level = match.group(1) if match else None
                continue
            match = re.match(r"^\|\s*`?(CVE-\d{4}-\d+)`?\s*\|", line)
            if not match:
                continue
            cve_id = match.group(1)
            if cve_id in seen:
                self.error(catalog, f"line {number}: duplicate CVE identifier {cve_id}")
                continue
            seen.add(cve_id)
            if level in {"一", "二"} or cve_id.startswith("CVE-2026-"):
                expected.add("cve-" + cve_id[4:].lower())
        if not expected:
            self.error(catalog, "catalog declares no covered CVE knowledge packages")
            return None
        return expected

    def check_skills(self, files: list[Path] | None = None) -> tuple[int, dict[str, Path]]:
        skills: dict[str, Path] = {}
        skills_dir = self.root / "skills"
        if not skills_dir.is_dir():
            self.error(skills_dir, "skills directory missing")
            return 0, skills
        if not self.ctx.is_within(skills_dir, self.root):
            self.error(skills_dir, "skills directory resolves outside repository")
            return 0, skills
        main_dir = self.root / MAIN_SKILL_REL
        for entry in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            if not self.ctx.is_within(entry, self.root):
                self.error(entry, "skill directory resolves outside repository")
                continue
            if entry.name != MAIN_SKILL_NAME:
                self.error(entry, f"only {MAIN_SKILL_NAME} may be a top-level skill under skills/")
        if not main_dir.is_dir():
            self.error(main_dir, f"required skill directory missing: {MAIN_SKILL_NAME}")
            return 0, skills
        if not self.ctx.is_within(main_dir, self.root):
            self.error(main_dir, "skill directory resolves outside repository")
            return 0, skills
        main_skill_file = main_dir / "SKILL.md"
        main_entry_outside = (
            (main_skill_file.exists() or main_skill_file.is_symlink())
            and not self.ctx.is_within(main_skill_file, main_dir)
        )
        if main_entry_outside:
            self.error(main_skill_file, "main SKILL.md resolves outside skill directory")
            validated = None
        else:
            validated = self._validate_main_skill(
                main_dir, set(REQUIRED_SKILL_REFS[MAIN_SKILL_NAME])
            )
        if validated is not None:
            skills[MAIN_SKILL_NAME] = validated

        discovered_files = self.files_in_tree() if files is None else files
        allowed_rel = (MAIN_SKILL_REL / "SKILL.md").as_posix()
        for skill_file in sorted(
            (path for path in discovered_files if path.name.casefold() == "skill.md"),
            key=lambda p: p.relative_to(self.root).as_posix(),
        ):
            rel = skill_file.relative_to(self.root).as_posix()
            if rel == allowed_rel:
                continue
            self.error(
                skill_file,
                "extra SKILL.md entry is not allowed (case-insensitive); "
                "only skills/android-jailbreak/SKILL.md may exist",
            )
        legacy_helpers = main_dir / "helpers"
        if legacy_helpers.exists():
            self.error(legacy_helpers, "legacy helpers directory is not supported; use references/knowledge")

        knowledge_root = self.root / KNOWLEDGE_REL
        if not knowledge_root.is_dir():
            self.error(knowledge_root, "bundled knowledge directory missing")
            return len(skills), skills
        if not self.ctx.is_within(knowledge_root, main_dir):
            self.error(knowledge_root, "bundled knowledge directory resolves outside skill directory")
            return len(skills), skills
        package_dirs = sorted(p for p in knowledge_root.iterdir() if p.is_dir())
        catalog = knowledge_root / "cve-catalog" / "references" / "catalog.md"
        expected_cves = self._catalog_coverage(catalog) if catalog.is_file() else None
        seen_names: dict[str, Path] = {}
        for package_dir in package_dirs:
            if not self.ctx.is_within(package_dir, self.root):
                self.error(package_dir, "knowledge package resolves outside repository")
                continue
            lowered = package_dir.name.lower()
            if lowered in seen_names:
                self.error(package_dir, f"duplicate knowledge package identifier: {package_dir.name}")
            seen_names[lowered] = package_dir
            if package_dir.name in REQUIRED_KNOWLEDGE_REFS:
                required = set(REQUIRED_KNOWLEDGE_REFS[package_dir.name])
            elif CVE_HELPER_NAME_RE.fullmatch(package_dir.name):
                required = {"process.md", "adapted-projects.md"}
                if expected_cves is not None and package_dir.name not in expected_cves:
                    self.error(
                        package_dir,
                        "CVE knowledge package is not declared by catalog coverage",
                    )
            else:
                self.error(
                    package_dir,
                    "invalid knowledge package name; expected poc-library, cve-catalog or cve-YYYY-NNNN",
                )
                required = set()
            self._validate_knowledge_guide(package_dir, required)
            for item in package_dir.rglob("*"):
                if item.is_file() and not self.ctx.is_within(item, main_dir):
                    self.error(item, "knowledge file resolves outside skill directory")
        for name in sorted(REQUIRED_KNOWLEDGE_REFS):
            if name.lower() not in seen_names:
                self.error(knowledge_root, f"required knowledge package missing: {name}")
        if expected_cves is not None:
            for name in sorted(expected_cves):
                if name not in seen_names:
                    self.error(knowledge_root, f"declared CVE knowledge package missing: {name}")
        return len(skills), skills

    def check_markdown_links(self, files: list[Path]) -> int:
        checked = 0
        inline_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
        ref_re = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?(?:\s+.*)?$")
        for md in sorted((p for p in files if p.suffix.lower() == ".md"), key=lambda p: p.as_posix()):
            rel_parts = md.relative_to(self.root).parts
            skill_root = (
                self.root / "skills" / rel_parts[1]
                if len(rel_parts) >= 3 and rel_parts[0] == "skills"
                else None
            )
            lines = (self.ctx.read_text(md) or "").splitlines()
            if not lines:
                continue
            in_fence = False
            for i, line in enumerate(lines, 1):
                if line.lstrip().startswith(("```", "~~~")):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                targets = [m.group(1) for m in inline_re.finditer(line)]
                ref = ref_re.match(line)
                if ref:
                    targets.append(ref.group(1))
                for raw in targets:
                    target = raw.strip()
                    if target.startswith("<") and target.endswith(">"):
                        target = target[1:-1]
                    if not target or target.startswith("#"):
                        continue
                    if WINDOWS_DRIVE_RE.match(target) or target.startswith(("//", "\\\\")):
                        self.error(md, f"line {i}: absolute local link is not portable: {raw}")
                        continue
                    parsed = urlparse(target)
                    if parsed.scheme or parsed.netloc or target.startswith("data:"):
                        continue
                    target = target.split()[0].split("#", 1)[0].split("?", 1)[0]
                    target = unquote(target)
                    if not target:
                        continue
                    checked += 1
                    if target.startswith(("/", "\\")):
                        self.error(md, f"line {i}: absolute local link is not portable: {raw}")
                        continue
                    resolved = (md.parent / target).resolve()
                    if not self.ctx.is_within(resolved, self.root):
                        self.error(md, f"line {i}: local link escapes repository: {raw}")
                        continue
                    if skill_root is not None and not self.ctx.is_within(resolved, skill_root):
                        self.error(md, f"line {i}: local link escapes skill directory: {raw}")
                        continue
                    if not resolved.exists():
                        self.error(md, f"line {i}: local link target missing: {raw}")
        return checked

    def check_evals(self, skills: dict[str, Path]) -> int:
        count = 0
        eval_root = self.root / "evals"
        json_files = sorted(eval_root.rglob("*.json")) if eval_root.is_dir() else []
        if not json_files:
            self.error(eval_root, "no evaluation case JSON files found")
            return count
        top_readme = eval_root / "README.md"
        top_text = self.ctx.read_text(top_readme) if top_readme.is_file() else None
        if top_text is None and not top_readme.is_file():
            self.error(top_readme, "evaluation README missing or empty")
        elif top_text is not None and not top_text.strip():
            self.error(top_readme, "evaluation README missing or empty")
        for json_file in json_files:
            raw = self.ctx.read_text(json_file)
            if raw is None:
                continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                self.error(json_file, f"invalid JSON: {exc}")
                continue
            if not isinstance(data, dict):
                self.error(json_file, "top level must be an object")
                continue
            skill = data.get("skill")
            if not isinstance(skill, str) or not skill:
                self.error(json_file, "missing skill field")
            elif skill not in skills:
                self.error(json_file, f"unknown skill {skill!r}")
            cases = data.get("cases")
            if not isinstance(cases, list) or not cases:
                self.error(json_file, "cases must be a non-empty array")
                continue
            seen: set[str] = set()
            ids: list[str] = []
            for case in cases:
                if not isinstance(case, dict):
                    self.error(json_file, "case must be an object")
                    continue
                case_id = case.get("id")
                if not isinstance(case_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", case_id):
                    self.error(json_file, f"invalid case id {case_id!r}")
                    continue
                if case_id in seen:
                    self.error(json_file, f"duplicate case id {case_id!r}")
                seen.add(case_id)
                ids.append(case_id)
                for key in ("context", "prompt"):
                    if not isinstance(case.get(key), str) or not case[key].strip():
                        self.error(json_file, f"case {case_id} missing non-empty {key}")
                assertions = case.get("assertions")
                if not isinstance(assertions, list) or not assertions:
                    self.error(json_file, f"case {case_id} assertions must be a non-empty array")
                elif not all(isinstance(a, str) and a.strip() for a in assertions):
                    self.error(json_file, f"case {case_id} assertions must contain non-empty strings")
                count += 1
            readme = json_file.parent / "README.md"
            readme_text = self.ctx.read_text(readme) if readme.is_file() else None
            if readme_text is None and not readme.is_file():
                self.error(readme, f"evaluation workflow README missing or empty for {json_file.parent.name}")
                continue
            if readme_text is not None and not readme_text.strip():
                self.error(readme, f"evaluation workflow README missing or empty for {json_file.parent.name}")
                continue
            if readme_text is not None:
                for case_id in ids:
                    if f"`{case_id}`" not in readme_text:
                        self.error(readme, f"case id not documented: {case_id}")
        return count

    def check_artifacts(self, files: list[Path]) -> None:
        tracked = self.tracked_paths()
        candidates = [self.root / p for p in tracked] if tracked is not None else files
        for path in candidates:
            if not path.is_file():
                continue
            rel = path.relative_to(self.root)
            parts = set(rel.parts)
            if parts & {".scratch", "artifacts", ".codegraph"}:
                self.error(path, "temporary or generated artifact is tracked")
            if path.suffix.lower() in FORBIDDEN_SUFFIXES:
                self.error(path, f"forbidden tracked artifact suffix: {path.suffix}")

    def check_secrets(self, files: list[Path]) -> int:
        checked = 0
        for path in sorted(files, key=lambda p: p.as_posix()):
            if path.suffix.lower() not in SECRET_SUFFIXES:
                continue
            text = self.ctx.read_text(path)
            if text is None:
                continue
            checked += 1
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    self.error(path, f"suspected secret matching {pattern.pattern}")
        return checked

    def check_poc_revisions(self) -> None:
        pocs = self.root / KNOWLEDGE_REL / "poc-library" / "references" / "pocs.md"
        text = self.ctx.read_text(pocs) if pocs.is_file() else None
        if text is None:
            return
        in_table = False
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("| CVE | 仓库 |") or line.startswith("| CVE | 相关仓库 |"):
                in_table = True
                if "版本/提交" not in line:
                    self.error(pocs, f"line {number}: revision column missing from table header")
                continue
            if not in_table:
                continue
            if not line.startswith("|"):
                in_table = False
                continue
            if line.startswith("| ---"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) != 6:
                self.error(pocs, f"line {number}: revision table row must have 6 columns")
            elif not cells[-1]:
                self.error(pocs, f"line {number}: revision cell must not be empty")

    def check_project_consistency(self) -> None:
        license_file = self.root / "LICENSE"
        license_text = self.ctx.read_text(license_file) if license_file.is_file() else None
        if license_file.is_file() and license_text is not None and not license_text.strip():
            self.error(license_file, "distribution license file missing or empty")
        elif not license_file.is_file():
            self.error(license_file, "distribution license file missing or empty")
        required_docs = (
            "README.md",
            "AGENTS.md",
            "GLOSSARY.md",
            "skills/README.md",
            "docs/third-party-notices.md",
            "evals/README.md",
        )
        for name in required_docs:
            path = self.root / name
            if not path.is_file():
                self.error(path, "required project document missing")
                continue
            text = self.ctx.read_text(path)
            if text is not None and not text.strip():
                self.error(path, "required project document missing or empty")
        readme = self.root / "README.md"
        readme_text = self.ctx.read_text(readme) if readme.is_file() else None
        if readme_text is not None:
            if (
                "skills/android-jailbreak/SKILL.md" not in readme_text
                and "`android-jailbreak`" not in readme_text
            ):
                self.error(readme, "README does not mention required skill android-jailbreak")
            if EXPECTED_LICENSE not in readme_text:
                self.error(readme, "README does not state project license identifier")
        gitignore = self.root / ".gitignore"
        if not gitignore.is_file():
            self.error(gitignore, "must ignore local .scratch/ ticket workspace")
        else:
            ignore_text = self.ctx.read_text(gitignore)
            if ignore_text is not None and "/.scratch/" not in ignore_text:
                self.error(gitignore, "must ignore local .scratch/ ticket workspace")

    def check_versioning(self) -> None:
        version_file = self.root / "VERSION"
        version: str | None = None
        if not version_file.is_file():
            self.error(version_file, "required version file missing")
        else:
            raw = self.ctx.read_text(version_file)
            if raw is not None:
                version = raw.strip()
                if not VERSION_RE.fullmatch(version):
                    self.error(version_file, "version must use MAJOR.MINOR.PATCH")
                    version = None
        changelog = self.root / "CHANGELOG.md"
        if not changelog.is_file():
            self.error(changelog, "required changelog file missing")
        else:
            text = self.ctx.read_text(changelog)
            if text is not None:
                if not text.strip():
                    self.error(changelog, "changelog is empty")
                elif version is not None and f"## [v{version}]" not in text:
                    self.error(changelog, f"missing heading for v{version}")

    def check_cve_templates(self) -> None:
        self.errors.extend(render_cve_skills.check(self.root))

    def run(self) -> tuple[int, dict[str, int]]:
        files = self.files_in_tree()
        skill_count, skills = self.check_skills(files)
        markdown_links = self.check_markdown_links(files)
        eval_cases = self.check_evals(skills)
        self.check_artifacts(files)
        secret_checked = self.check_secrets(files)
        self.check_poc_revisions()
        self.check_project_consistency()
        self.check_versioning()
        self.check_cve_templates()
        return skill_count, {
            "skills": skill_count,
            "links": markdown_links,
            "evals": eval_cases,
            "secrets": secret_checked,
            "files": len(files),
        }


def main() -> int:
    checker = RepoChecker(ROOT)
    _, stats = checker.run()
    if checker.errors:
        print(f"Static check failed with {len(checker.errors)} error(s):", file=sys.stderr)
        for item in checker.errors:
            print(f"- {item}", file=sys.stderr)
        return 1
    print(
        f"Static check passed: {stats['skills']} skills, {stats['links']} local links, "
        f"{stats['evals']} evaluation cases, {stats['secrets']} scanned files."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
