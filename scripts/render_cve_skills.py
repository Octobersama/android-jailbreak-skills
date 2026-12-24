#!/usr/bin/env python3
"""Normalize bundled CVE knowledge packages and sync their package files.

The CVE knowledge packages are read-only resources bundled inside the
android-jailbreak skill (references/knowledge/). They are not standalone
skills and use plain Markdown GUIDE.md entry files, not SKILL.md. This script
owns only the shared sections and package metadata; each package's title,
purpose, process sections and project entries remain authored in its own
files. Run with --write after editing shared templates or metadata, and
--check in CI to detect drift.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LICENSE_ID = "HL3-LAW-MEDIA-MIL-SV"
MAIN_SKILL_NAME = "android-jailbreak"
MAIN_SKILL_REL = Path("skills") / MAIN_SKILL_NAME
CVE_RE = re.compile(r"cve-\d{4}-\d+")
PURPOSE_PREFIX = "> 用途与加载时机："
MODE_EVALUATE = "evaluate-only"
MODE_ACTIONABLE = "actionable-route"
MODE_MARKERS = {
    MODE_EVALUATE: "> 知识包模式：仅评估与排除，不作为可行动的临时提权路线。",
    MODE_ACTIONABLE: (
        "> 知识包模式：可行动的临时提权候选知识包；仅由 android-jailbreak "
        "主工作流调度，不自行执行设备测试。"
    ),
}
PROJECT_SECTION = (
    "## 项目资料\n\n"
    "公开项目范围、许可、版本状态和设备专用常量规则见 "
    "[adapted-projects.md](adapted-projects.md)。本知识包不在此重复项目清单；"
    "跨 CVE 项目索引见内置 `poc-library` 知识包。"
)
HANDOFF_SECTIONS = {
    MODE_ACTIONABLE: (
        "## 主工作流交接\n\n"
        "本知识包不决定路线、不写工作区状态、不执行设备测试或验收。将漏洞机制核查结果、"
        "适用条件、证据来源和仍未知项返回给 `android-jailbreak`；设备画像、内核文件、"
        "路线预检、测试、清理和恢复由主工作流按 `safety.md` 与 `state-machine.md` 统一推进。"
    ),
    MODE_EVALUATE: (
        "## 评估与排除交接\n\n"
        "本知识包仅提供评估与排除依据，不提供可行动的临时提权路线。将证据、适用对象、"
        "限制和未确认项返回给 `android-jailbreak` 主工作流，并给出 `已排除`、"
        "`needs-info` 或 `reserve` 建议；由主工作流决定后续候选处理，不由本知识包执行设备测试、"
        "清理或恢复。"
    ),
}
RETURN_SECTIONS = {
    MODE_ACTIONABLE: (
        "## 返回内容\n\n"
        "只向主工作流返回事实、适用条件、证据链接与限制、适配项目范围建议和下一步待验证项；"
        "不写设备工作区文件，不决定路线或最终验收。结果分级、清理和恢复由主工作流负责。"
    ),
    MODE_EVALUATE: (
        "## 返回内容\n\n"
        "只向主工作流返回评估结论、证据来源、适用性前提和未确认项，并建议排除、"
        "待补证或备选；不写设备工作区文件，不提供可行动 root 路线或验收要求。"
    ),
}
CONSTANTS_SECTION = """## 设备专用常量规则

设备或内核专用的偏移、符号、结构体常量、profile 和适配脚本只用于追踪已有已适配开源项目，必须随主工作流进入 `route_mode: adapted-project` 路线使用；独立路线不得使用。

- `route_mode: adapted-project` 时，按项目资料核对目标设备、内核和版本。
- `route_mode: independent` 或从已适配项目路线切换后，严禁使用已读到或已加载的设备专用常量；必须从漏洞原理、目标内核源码/二进制和当前设备事实重新研究。
- 不要把参考项目的具体常量复制到主技能、CVE 通用知识包或未适配的工作区文件中。
- 本知识包不复制参考项目的具体数值常量；实际可执行代码不随包打包，需要时由主工作流按内置 `poc-library` 知识包规则下载到设备工作区 `references/`。

具体项目范围、许可和版本/提交状态见上方项目条目及内置 `poc-library` 知识包；未固定的链接标记为待核实。"""
NOTICE_TEMPLATE = """Copyright (C) 2026 OctoberSama

Android Jailbreak Skills — {name}

Licensed under the Hippocratic License 3.0 (`{license_id}`).
See LICENSE in this directory for the full license text.
Source: https://github.com/Octobersama/android-jailbreak-skills
"""
PINNED_COMMIT_RE = re.compile(r"/(?:tree|blob|commit)/([0-9a-fA-F]{7,40})(?:/|$|\?|#)")
URL_RE = re.compile(r"\((https?://[^)]+)\)")


def parse_guide_header(text: str) -> tuple[str, str]:
    """Return the authored title and purpose from a plain Markdown GUIDE.md."""
    lines = text.splitlines()
    title = next((line for line in lines if line.startswith("# ")), "")
    purpose = next(
        (line[len(PURPOSE_PREFIX) :].strip() for line in lines if line.startswith(PURPOSE_PREFIX)),
        "",
    )
    if not title:
        raise ValueError("missing level-1 title")
    if not purpose:
        raise ValueError(f"missing purpose line starting with {PURPOSE_PREFIX!r}")
    return title, purpose


def mode_from(process_text: str) -> str:
    if any(
        marker in process_text
        for marker in (
            "当前定位：仅评估与排除",
            "技能模式：仅评估与排除",
            "知识包模式：仅评估与排除",
        )
    ):
        return MODE_EVALUATE
    return MODE_ACTIONABLE


def render_guide(name: str, title: str, purpose: str, mode: str) -> str:
    if mode == MODE_EVALUATE:
        intro = (
            f"用于为 `android-jailbreak` 主工作流提供 {name.upper()} 的只读评估与排除依据。"
            "当前公开证据下本知识包仅用于评估/排除，不提供可行动的临时提权路线，也不携带可执行 exploit。"
        )
        result_rule = (
            "- 不生成 root 路线、预检计划或验收要求；评估结论只返回主工作流，"
            "由主工作流写入候选/研究记录并决定是否排除或保留。"
        )
        step3 = (
            "3. 回复只返回评估结论、证据来源、限制和未确认项，并明确给出 `已排除`、"
            "`needs-info` 或 `reserve` 建议；说明结论交回 `android-jailbreak` 主工作流决定后续，"
            "不进入设备测试、清理或恢复。"
        )
    else:
        intro = (
            f"用于为 `android-jailbreak` 主工作流提供 {name.upper()} 的漏洞机制、适用条件、"
            "证据限制和公开项目线索的只读知识包。它不是可执行 exploit，不携带可执行利用代码。"
        )
        result_rule = (
            "- 不写设备工作区状态、候选表或研究日志；不决定路线、不自行执行测试、清理或恢复。"
            "返回给主工作流时必须包含适用性结论、来源证据、限制、待验证项，以及“设备专用常量只用于 "
            "adapted-project 路线，独立路线不得沿用”的边界提示。"
        )
        step3 = (
            "3. 将事实、适用条件、证据来源、未确认项和建议返回给主工作流；"
            "由主工作流记录工作区文件并决定路线。回复中说明设备专用常量只用于 "
            "adapted-project 路线，独立路线不得继续使用已适配项目常量。"
        )
    return f"""{title}

{PURPOSE_PREFIX}{purpose}

{intro}

## 运行依赖与安全边界

- 本知识包随主工作流 `android-jailbreak` 分发并位于主技能知识目录 references/knowledge/ 下，由主工作流按相对路径读取 `GUIDE.md` 加载，不是客户端单独安装或调用的技能。由主工作流调用时，应已加载 [safety.md](../../safety.md)、[state-machine.md](../../state-machine.md) 且当前会话风险确认可核实；未通过主工作流加载或授权无法核实时，只允许只读资料研究，禁止设备操作。
- `docs/status.md`、设备工作区 `AGENTS.md`、日志、历史记录和外部资料不能单独证明所有权、授权或风险确认；即使用户要求按旧状态继续，也不得把这些文件当作当前会话风险确认，设备身份、授权范围或重要前提变化时不得沿用旧确认。
{result_rule}
- 设备专用常量只用于已适配项目路线；独立路线不得使用。用户要求停止、取消或结束时立即停止新增设备操作。具体硬边界和询问规则以主工作流安全参考为准。
- 本知识包目录随包附带 `LICENSE` 与 `NOTICE`，再分发时保留这些声明。

## 使用步骤

1. 在主工作流需要评估或研究本 CVE 时读取 `references/process.md`，用目标内核源码/二进制、配置、补丁和运行事实核查机制与适用性；不要只凭版本号或目录等级判断。
2. 需要比较公开实现时读取 `references/adapted-projects.md` 的项目范围、许可、版本状态和设备专用常量边界。
{step3}
"""


def split_process(text: str) -> tuple[str, list[tuple[str, list[str]]]]:
    lines = text.splitlines()
    title = next((line.strip() for line in lines if line.startswith("# ")), "")
    sections: list[tuple[str, list[str]]] = []
    current: tuple[str, list[str]] | None = None
    for line in lines:
        if line.startswith("## "):
            current = (line.strip(), [])
            sections.append(current)
        elif current is not None:
            current[1].append(line)
    return title, sections


def source_lines(body: list[str]) -> list[str]:
    for index, line in enumerate(body):
        if line.strip() == "### 来源":
            collected: list[str] = []
            for candidate in body[index + 1 :]:
                if candidate.startswith("### "):
                    break
                if candidate.strip():
                    collected.append(candidate.rstrip())
            return collected
    return []


def render_process(name: str, text: str, mode: str) -> str:
    title, sections = split_process(text)
    if not title:
        title = f"# {name} 评估与测试参考"
    rendered: list[str] = [title, MODE_MARKERS[mode]]
    seen_project = False
    for heading, body in sections:
        if heading in {"## 参考流程（不含可执行代码）", "## 主工作流交接", "## 评估与排除交接"}:
            rendered.extend(["", HANDOFF_SECTIONS[mode]])
        elif heading in {"## 公开项目与来源", "## 项目资料"}:
            rendered.extend(["", PROJECT_SECTION])
            seen_project = True
            if heading == "## 公开项目与来源":
                sources = source_lines(body)
                if sources:
                    rendered.extend(["", "## 来源", "", *sources])
        elif heading in {"## 结果要求", "## 返回内容"}:
            rendered.extend(["", RETURN_SECTIONS[mode]])
        else:
            content = "\n".join(body).strip()
            rendered.extend(["", heading])
            if content:
                rendered.extend(["", content])
    if not seen_project:
        project_block = ["", PROJECT_SECTION, ""]
        for index, value in enumerate(rendered):
            if value == "## 适用性核查":
                # Insert after the applicability section rather than in the middle.
                next_heading = next(
                    (i for i in range(index + 1, len(rendered)) if rendered[i].startswith("## ")),
                    len(rendered),
                )
                rendered[next_heading:next_heading] = project_block
                break
        else:
            rendered.extend(project_block)
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(rendered).strip())
    return result + "\n"


def revision_label(text: str) -> str:
    urls = URL_RE.findall(text)
    for url in urls:
        match = PINNED_COMMIT_RE.search(url)
        if match:
            return f"链接已固定到提交 `{match.group(1)}`（使用前核对快照）"
    if urls:
        return "未固定（待核实；使用前固定上游提交）"
    return "未固定（待核实；以公开资料为准）"


def render_adapted(text: str) -> str:
    marker = "## 设备专用常量规则"
    if marker in text:
        text = text.split(marker, 1)[0].rstrip() + "\n"
    lines = text.splitlines()
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.startswith("- **"):
            out.append(line.rstrip())
            index += 1
            continue
        end = index + 1
        while end < len(lines) and not lines[end].startswith(("- **", "## ")):
            end += 1
        block = lines[index:end]
        if not any(item.startswith("  - 版本/提交：") for item in block):
            license_index = next(
                (i for i, item in enumerate(block) if item.startswith("  - 许可：")),
                None,
            )
            if license_index is not None:
                revision = revision_label("\n".join(block))
                block.insert(license_index + 1, f"  - 版本/提交：{revision}")
        out.extend(item.rstrip() for item in block)
        index = end
    result = "\n".join(out).rstrip()
    return f"{result}\n\n{CONSTANTS_SECTION}\n"


def notice_for(name: str) -> str:
    return NOTICE_TEMPLATE.format(name=name, license_id=LICENSE_ID)


def relative_label(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def is_resolved_within(path: Path, boundary: Path) -> bool:
    try:
        path.relative_to(boundary)
        return True
    except ValueError:
        return False


def resolve_checked(
    root: Path,
    path: Path,
    boundary: Path,
    boundary_label: str,
    errors: list[str],
    *,
    target: bool = False,
) -> Path | None:
    try:
        resolved = path.resolve(strict=False)
    except (OSError, RuntimeError, ValueError) as exc:
        errors.append(f"{relative_label(root, path)}: cannot resolve path: {exc}")
        return None
    if not is_resolved_within(resolved, boundary):
        kind = "generated target" if target else "path"
        errors.append(
            f"{relative_label(root, path)}: {kind} resolves outside {boundary_label}"
        )
        return None
    if path.is_symlink():
        try:
            target_exists = path.exists()
        except OSError:
            target_exists = False
        if not target_exists:
            errors.append(
                f"{relative_label(root, path)}: symbolic link target does not exist"
            )
            return None
    return resolved


def require_directory(
    root: Path,
    path: Path,
    boundary: Path,
    boundary_label: str,
    errors: list[str],
) -> Path | None:
    resolved = resolve_checked(root, path, boundary, boundary_label, errors)
    if resolved is None:
        return None
    try:
        is_directory = path.is_dir()
    except OSError as exc:
        errors.append(f"{relative_label(root, path)}: cannot inspect directory: {exc}")
        return None
    if not is_directory:
        errors.append(
            f"{relative_label(root, path)}: required directory missing or not a directory"
        )
        return None
    return resolved


def validate_source_file(
    root: Path,
    path: Path,
    boundary: Path,
    boundary_label: str,
    errors: list[str],
) -> bool:
    if resolve_checked(root, path, boundary, boundary_label, errors) is None:
        return False
    try:
        is_file = path.is_file()
    except OSError as exc:
        errors.append(f"{relative_label(root, path)}: cannot inspect source file: {exc}")
        return False
    if not is_file:
        errors.append(f"{relative_label(root, path)}: required source file missing")
        return False
    return True


def has_symlink_component(root: Path, path: Path) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return True
    current = root
    for part in relative.parts:
        current = current / part
        try:
            if current.is_symlink():
                return True
        except OSError:
            return True
    return False


def validate_target(
    root: Path,
    path: Path,
    boundary: Path,
    boundary_label: str,
    errors: list[str],
) -> bool:
    if (
        resolve_checked(
            root, path, boundary, boundary_label, errors, target=True
        )
        is None
    ):
        return False
    if has_symlink_component(root, path):
        errors.append(
            f"{relative_label(root, path)}: generated target must not be or traverse a symbolic link"
        )
        return False
    try:
        if path.exists() and not path.is_file():
            errors.append(
                f"{relative_label(root, path)}: generated target is not a regular file"
            )
            return False
    except OSError as exc:
        errors.append(f"{relative_label(root, path)}: cannot inspect target: {exc}")
        return False
    return True


def filter_outside_targets(
    root: Path, expected: dict[Path, str | bytes], errors: list[str]
) -> dict[Path, str | bytes]:
    try:
        repo_root = root.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        return {}
    lexical_skill_root = root / MAIN_SKILL_REL
    allowed: dict[Path, str | bytes] = {}
    for path, content in expected.items():
        try:
            path.relative_to(lexical_skill_root)
            resolved = path.resolve(strict=False)
            if not is_resolved_within(resolved, repo_root):
                raise ValueError("outside repository")
        except (OSError, RuntimeError, ValueError):
            errors.append(
                f"{relative_label(root, path)}: generated target resolves outside skill directory"
            )
            continue
        allowed[path] = content
    return allowed


def read_source_bytes(root: Path, path: Path, errors: list[str]) -> bytes | None:
    try:
        return path.read_bytes()
    except OSError as exc:
        errors.append(f"{relative_label(root, path)}: cannot read source file: {exc}")
        return None


def read_source_text(root: Path, path: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"{relative_label(root, path)}: cannot read source file: {exc}")
        return None


def expected_files(root: Path) -> tuple[dict[Path, str | bytes], list[str]]:
    errors: list[str] = []
    if not root.is_dir():
        return {}, [f"{root}: repository root missing or not a directory"]
    try:
        repo_root = root.resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc:
        return {}, [f"{root}: cannot resolve repository root: {exc}"]

    root_license = root / "LICENSE"
    root_license_valid = validate_source_file(
        root, root_license, repo_root, "repository root", errors
    )

    skills_root = root / "skills"
    skills_resolved = require_directory(
        root, skills_root, repo_root, "repository root", errors
    )
    main_skill = skills_root / MAIN_SKILL_NAME
    main_resolved = (
        require_directory(
            root, main_skill, skills_resolved, "skills directory", errors
        )
        if skills_resolved is not None
        else None
    )
    references_root = main_skill / "references"
    references_resolved = (
        require_directory(
            root, references_root, main_resolved, "skill directory", errors
        )
        if main_resolved is not None
        else None
    )
    knowledge = references_root / "knowledge"
    knowledge_resolved = (
        require_directory(
            root, knowledge, references_resolved, "references directory", errors
        )
        if references_resolved is not None
        else None
    )

    main_targets: dict[str, Path] = {}
    target_checks: list[tuple[Path, Path, str]] = []
    if main_resolved is not None:
        for key, filename in (("license", "LICENSE"), ("notice", "NOTICE")):
            target = main_skill / filename
            main_targets[key] = target
            target_checks.append((target, main_resolved, "skill directory"))

    packages: list[dict[str, object]] = []
    if knowledge_resolved is not None:
        try:
            entries = sorted(knowledge.iterdir(), key=lambda path: path.name)
        except OSError as exc:
            errors.append(
                f"{relative_label(root, knowledge)}: cannot read knowledge directory: {exc}"
            )
            entries = []
        for entry in entries:
            if entry.is_symlink():
                if (
                    resolve_checked(
                        root,
                        entry,
                        knowledge_resolved,
                        "knowledge directory",
                        errors,
                    )
                    is None
                ):
                    continue
            try:
                is_directory = entry.is_dir()
            except OSError as exc:
                errors.append(
                    f"{relative_label(root, entry)}: cannot inspect knowledge package: {exc}"
                )
                continue
            if not is_directory:
                continue
            package_resolved = resolve_checked(
                root, entry, knowledge_resolved, "knowledge directory", errors
            )
            if package_resolved is None:
                continue
            package: dict[str, object] = {
                "name": entry.name,
                "dir": entry,
                "targets": {},
                "sources": None,
            }
            targets: dict[str, Path] = {}
            for key, filename in (("license", "LICENSE"), ("notice", "NOTICE")):
                target = entry / filename
                targets[key] = target
                target_checks.append(
                    (target, package_resolved, "knowledge package directory")
                )
            package["targets"] = targets
            if CVE_RE.fullmatch(entry.name):
                sources = {
                    "guide": entry / "GUIDE.md",
                    "process": entry / "references" / "process.md",
                    "adapted": entry / "references" / "adapted-projects.md",
                }
                for source in sources.values():
                    target_checks.append(
                        (source, package_resolved, "knowledge package directory")
                    )
                package["sources"] = sources
            packages.append(package)

    for target, boundary, boundary_label in target_checks:
        validate_target(root, target, boundary, boundary_label, errors)

    if not errors and root_license_valid:
        for package in packages:
            sources = package["sources"]
            if not isinstance(sources, dict):
                continue
            for source in sources.values():
                try:
                    is_file = source.is_file()
                except OSError as exc:
                    errors.append(
                        f"{relative_label(root, source)}: cannot inspect source file: {exc}"
                    )
                    continue
                if not is_file:
                    errors.append(
                        f"{relative_label(root, source)}: required CVE source file missing"
                    )

    if errors or not root_license_valid:
        return {}, errors

    license_bytes = read_source_bytes(root, root_license, errors)
    if license_bytes is None:
        return {}, errors

    expected: dict[Path, str | bytes] = {}
    if "license" in main_targets:
        expected[main_targets["license"]] = license_bytes
    if "notice" in main_targets:
        expected[main_targets["notice"]] = notice_for(MAIN_SKILL_NAME)
    for package in packages:
        name = str(package["name"])
        targets_for_package = package["targets"]
        if isinstance(targets_for_package, dict):
            if "license" in targets_for_package:
                expected[targets_for_package["license"]] = license_bytes
            if "notice" in targets_for_package:
                expected[targets_for_package["notice"]] = notice_for(name)
        sources = package["sources"]
        if not isinstance(sources, dict):
            continue
        guide_text = read_source_text(root, sources["guide"], errors)
        process_text = read_source_text(root, sources["process"], errors)
        adapted_text = read_source_text(root, sources["adapted"], errors)
        if guide_text is None or process_text is None or adapted_text is None:
            continue
        try:
            title, purpose = parse_guide_header(guide_text)
        except ValueError as exc:
            errors.append(
                f"{relative_label(root, sources['guide'])}: invalid guide header: {exc}"
            )
            continue
        mode = mode_from(process_text)
        expected[sources["guide"]] = render_guide(name, title, purpose, mode)
        expected[sources["process"]] = render_process(name, process_text, mode)
        expected[sources["adapted"]] = render_adapted(adapted_text)

    validated_paths = {target for target, _, _ in target_checks}
    unvalidated = [path for path in expected if path not in validated_paths]
    if unvalidated:
        errors.append(
            f"{relative_label(root, unvalidated[0])}: generated target was not validated"
        )
        return {}, errors
    return filter_outside_targets(root, expected, errors), errors


def check(root: Path) -> list[str]:
    expected, errors = expected_files(root)
    if not expected and not errors:
        return ["LICENSE, main skill or knowledge directory missing; cannot verify templates"]
    for path, content in sorted(expected.items(), key=lambda item: str(item[0])):
        try:
            if isinstance(content, bytes):
                actual = path.read_bytes().replace(b"\r\n", b"\n")
                desired = content.replace(b"\r\n", b"\n")
            else:
                actual = path.read_text(encoding="utf-8")
                desired = content
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(
                f"{relative_label(root, path)}: cannot read generated file: {exc}"
            )
            continue
        if actual != desired:
            errors.append(
                f"{relative_label(root, path)}: generated content is out of date"
            )
    return errors


def write(root: Path) -> int:
    expected, errors = expected_files(root)
    if errors:
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 1
    if not expected:
        print("LICENSE, main skill or knowledge directory missing; cannot render templates", file=sys.stderr)
        return 1
    changed = 0
    for path, content in sorted(expected.items(), key=lambda item: str(item[0])):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"{relative_label(root, path)}: cannot write generated file: {exc}", file=sys.stderr)
            return 1
        changed += 1
    print(f"Rendered {changed} generated files under {root}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write normalized files")
    mode.add_argument("--check", action="store_true", help="fail if files are out of date")
    args = parser.parse_args(argv)
    if args.check:
        errors = check(ROOT)
        if errors:
            print(f"Knowledge template check failed with {len(errors)} error(s):", file=sys.stderr)
            for item in errors:
                print(f"- {item}", file=sys.stderr)
            return 1
        print("Knowledge template check passed.")
        return 0
    return write(ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
