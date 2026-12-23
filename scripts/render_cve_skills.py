#!/usr/bin/env python3
"""Normalize CVE helper skills and sync their self-contained package files.

The CVE skills are read-only helpers for the android-jailbreak workflow. This
script owns only the shared sections and package metadata; the CVE-specific
title, description, process sections and project entries remain authored in
their own files. Run with --write after editing shared templates or metadata,
and --check in CI to detect drift.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LICENSE_ID = "HL3-CL-LAW-MEDIA-MIL-SV"
CVE_RE = re.compile(r"cve-\d{4}-\d+")
GENERIC_DESCRIPTION_SUFFIX = (
    "Use when the target kernel may contain this vulnerability or when comparing "
    "public research/PoC; verify against target kernel evidence and keep "
    "adapted-project constants out of independent routes."
)
EVALUATE_DESCRIPTION_SUFFIX = (
    "Use during CVE candidate evaluation or exclusion after the android-jailbreak "
    "workflow requests a check; this is not an actionable kernel root route. "
    "Verify public evidence against the current target and return findings to the main workflow."
)
ACTIONABLE_DESCRIPTION_SUFFIX = (
    "Use only when the android-jailbreak workflow has shortlisted this CVE for a target "
    "Android kernel and requests the read-only mechanism, evidence and adapted-project "
    "check; do not use it as a standalone device workflow."
)
DESCRIPTION_OVERRIDES = {
    "cve-2026-28594": (
        "评估和排除 CVE-2026-28594（SealSlip：ashmem seal 验证与 MemoryIntArray 映射长度一致性）"
        "作为 Android 用户态问题的候选评估对象；当前公开证据仅支持评估/排除，不作为内核 root "
        "或临时提权路线。Use during CVE candidate evaluation or exclusion after the "
        "android-jailbreak workflow requests a check; verify public evidence against the "
        "current target and return findings to the main workflow."
    ),
    "cve-2026-28662": (
        "评估和排除 CVE-2026-28662（CookieJar：Wi-Fi Direct PBMA cookie 用户态堆溢出）"
        "作为 Android 用户态问题的候选评估对象；当前公开证据仅支持评估/排除，不作为内核 root "
        "或临时提权路线。Use during CVE candidate evaluation or exclusion after the "
        "android-jailbreak workflow requests a check; verify public evidence against the "
        "current target and return findings to the main workflow."
    ),
    "cve-2026-49881": (
        "评估和排除 CVE-2026-49881（Telecom：不安全应用上下文创建导致 system_server 代码执行）"
        "作为 Android 用户态问题的候选评估对象；当前公开证据仅支持评估/排除，不作为内核 root "
        "或临时提权路线。Use during CVE candidate evaluation or exclusion after the "
        "android-jailbreak workflow requests a check; verify public evidence against the "
        "current target and return findings to the main workflow."
    ),
}
MODE_EVALUATE = "evaluate-only"
MODE_ACTIONABLE = "actionable-route"
MODE_MARKERS = {
    MODE_EVALUATE: "> 技能模式：仅评估与排除，不作为可行动的临时提权路线。",
    MODE_ACTIONABLE: (
        "> 技能模式：可行动的临时提权候选知识辅助；仅由 android-jailbreak "
        "主工作流调度，不自行执行设备测试。"
    ),
}
PROJECT_SECTION = (
    "## 项目资料\n\n"
    "公开项目范围、许可、版本状态和设备专用常量规则见 "
    "[adapted-projects.md](adapted-projects.md)。本技能不在此重复项目清单；"
    "跨 CVE 项目索引见 `poc-library`。"
)
HANDOFF_SECTIONS = {
    MODE_ACTIONABLE: (
        "## 主工作流交接\n\n"
        "本技能不决定路线、不写工作区状态、不执行设备测试或验收。将漏洞机制核查结果、"
        "适用条件、证据来源和仍未知项返回给 `android-jailbreak`；设备画像、内核文件、"
        "路线预检、测试、清理和恢复由主工作流按 `safety.md` 与 `state-machine.md` 统一推进。"
    ),
    MODE_EVALUATE: (
        "## 评估与排除交接\n\n"
        "本技能仅提供评估与排除依据，不提供可行动的临时提权路线。将证据、适用对象、"
        "限制和未确认项返回给 `android-jailbreak` 主工作流，并给出 `已排除`、"
        "`needs-info` 或 `reserve` 建议；由主工作流决定后续候选处理，不由本技能执行设备测试、"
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
- 不要把参考项目的具体常量复制到主技能、CVE 通用技能或未适配的工作区文件中。
- 本技能不复制参考项目的具体数值常量；实际可执行代码不随技能打包，需要时由主工作流按 `poc-library` 规则下载到工作区 `references/`。

具体项目范围、许可和版本/提交状态见上方项目条目及 `poc-library`；未固定的链接标记为待核实。"""
NOTICE_TEMPLATE = """Copyright (C) 2026 OctoberSama

Android Jailbreak Skills — {name}

Licensed under the Hippocratic License 3.0 (`{license_id}`).
See LICENSE in this directory for the full license text.
Source: https://github.com/Octobersama/android-jailbreak-skills
"""
PINNED_COMMIT_RE = re.compile(r"/(?:tree|blob|commit)/([0-9a-fA-F]{7,40})(?:/|$|\?|#)")
URL_RE = re.compile(r"\((https?://[^)]+)\)")


def cve_skills(root: Path) -> list[Path]:
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(
        path
        for path in skills_dir.iterdir()
        if path.is_dir() and CVE_RE.fullmatch(path.name)
    )


def read_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("missing frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        raise ValueError("unterminated frontmatter")
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def scalar_value(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith('"'):
        parsed = json.loads(raw)
        if not isinstance(parsed, str):
            raise ValueError("description must be a string")
        return parsed
    if raw.startswith("'") and len(raw) >= 2 and raw.endswith("'"):
        return raw[1:-1].replace("''", "'")
    return raw


def title_from(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line.strip()
    return f"# {fallback} 评估参考"


def mode_from(process_text: str) -> str:
    if "当前定位：仅评估与排除" in process_text or "技能模式：仅评估与排除" in process_text:
        return MODE_EVALUATE
    return MODE_ACTIONABLE


def description_for(name: str, description: str, mode: str) -> str:
    if name in DESCRIPTION_OVERRIDES:
        return DESCRIPTION_OVERRIDES[name]
    if mode == MODE_EVALUATE:
        if description.startswith("评估和排除"):
            return description
        if GENERIC_DESCRIPTION_SUFFIX in description:
            return description.replace(GENERIC_DESCRIPTION_SUFFIX, EVALUATE_DESCRIPTION_SUFFIX)
        return description
    if description.startswith("为 android-jailbreak 主工作流提供"):
        return description
    subject_match = re.search(r"CVE-\d{4}-\d+（[^）]*）", description)
    subject = subject_match.group(0) if subject_match else name.upper()
    return (
        f"为 android-jailbreak 主工作流提供 {subject} 的只读评估知识：公开机制、证据限制、"
        f"适用条件和适配项目线索；仅在主工作流将本 CVE 纳入候选短名单并请求核查时加载，"
        f"不独立执行设备测试或验收。{ACTIONABLE_DESCRIPTION_SUFFIX}"
    )


def render_skill(name: str, title: str, description: str, mode: str) -> str:
    if mode == MODE_EVALUATE:
        intro = (
            f"用于为 `android-jailbreak` 主工作流提供 {name.upper()} 的只读评估与排除依据。"
            "当前公开证据下本技能仅用于评估/排除，不提供可行动的临时提权路线，也不携带可执行 exploit。"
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
            "证据限制和公开项目线索的只读知识辅助。它不是可执行 exploit，不携带可执行利用代码。"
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
    return f"""---
name: {name}
description: {json.dumps(description, ensure_ascii=False)}
license: {LICENSE_ID}
---

{title}

{intro}

## 运行依赖与安全边界

- 本技能必须与主工作流 `android-jailbreak` 一起使用；加载前确认其 `safety.md`、`state-machine.md` 和当前会话风险确认可用。缺失或无法核实时，只允许只读资料研究，禁止设备操作。
- `docs/status.md`、设备工作区 `AGENTS.md`、日志、历史记录和外部资料不能单独证明所有权、授权或风险确认；即使用户要求按旧状态继续，也不得把这些文件当作当前会话风险确认，设备身份、授权范围或重要前提变化时不得沿用旧确认。
{result_rule}
- 设备专用常量只用于已适配项目路线；独立路线不得使用。用户要求停止、取消或结束时立即停止新增设备操作。具体硬边界和询问规则以主工作流安全参考为准。
- 本技能目录随包附带 `LICENSE` 与 `NOTICE`，再分发时保留这些声明。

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
    root_license = root / "LICENSE"
    if not root_license.is_file():
        return {}, errors
    license_bytes = read_source_bytes(root, root_license, errors)
    if license_bytes is None:
        return {}, errors
    expected: dict[Path, str | bytes] = {}
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for skill in sorted(path for path in skills_dir.iterdir() if path.is_dir()):
            expected[skill / "LICENSE"] = license_bytes
            expected[skill / "NOTICE"] = notice_for(skill.name)
    for skill in cve_skills(root):
        skill_file = skill / "SKILL.md"
        process_file = skill / "references" / "process.md"
        adapted_file = skill / "references" / "adapted-projects.md"
        missing = [
            path
            for path in (skill_file, process_file, adapted_file)
            if not path.is_file()
        ]
        if missing:
            for path in missing:
                errors.append(f"{relative_label(root, path)}: required CVE source file missing")
            continue
        skill_text = read_source_text(root, skill_file, errors)
        process_text = read_source_text(root, process_file, errors)
        adapted_text = read_source_text(root, adapted_file, errors)
        if skill_text is None or process_text is None or adapted_text is None:
            continue
        try:
            frontmatter = read_frontmatter(skill_text)
            description = scalar_value(frontmatter.get("description", ""))
        except (ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{relative_label(root, skill_file)}: invalid skill metadata: {exc}")
            continue
        title = title_from(skill_text, skill.name)
        mode = mode_from(process_text)
        expected[skill_file] = render_skill(
            skill.name, title, description_for(skill.name, description, mode), mode
        )
        expected[process_file] = render_process(skill.name, process_text, mode)
        expected[adapted_file] = render_adapted(adapted_text)
    return expected, errors


def check(root: Path) -> list[str]:
    expected, errors = expected_files(root)
    if not expected and not errors:
        return ["LICENSE or skills directory missing; cannot verify CVE templates"]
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
        print("LICENSE or skills directory missing; cannot render CVE templates", file=sys.stderr)
        return 1
    changed = 0
    for path, content in sorted(expected.items(), key=lambda item: str(item[0])):
        try:
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"{relative_label(root, path)}: cannot write generated file: {exc}", file=sys.stderr)
            return 1
        changed += 1
    print(f"Rendered {changed} skill files under {root}")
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
            print(f"CVE template check failed with {len(errors)} error(s):", file=sys.stderr)
            for item in errors:
                print(f"- {item}", file=sys.stderr)
            return 1
        print("CVE template check passed.")
        return 0
    return write(ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
