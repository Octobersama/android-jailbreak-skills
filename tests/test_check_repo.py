import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_repo", REPO_ROOT / "scripts" / "check_repo.py"
)
check_repo = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_repo
SPEC.loader.exec_module(check_repo)

MAIN_SKILL = "skills/android-jailbreak/SKILL.md"
KNOWLEDGE = "skills/android-jailbreak/references/knowledge"


class CheckRepoTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, relative: str, content: str | bytes) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def tree_snapshot(self) -> tuple[set[str], dict[str, bytes]]:
        entries: set[str] = set()
        contents: dict[str, bytes] = {}
        for path in sorted(self.root.rglob("*")):
            relative = path.relative_to(self.root).as_posix()
            if path.is_symlink():
                entries.add(relative)
            elif path.is_file():
                entries.add(relative)
                contents[relative] = path.read_bytes()
            elif path.is_dir():
                entries.add(relative + "/")
        return entries, contents

    def checker(self) -> "check_repo.RepoChecker":
        return check_repo.RepoChecker(self.root)

    def skill_text(
        self,
        name: str,
        description_line: str | None = 'description: "valid description"',
        body: str = "正文。",
    ) -> str:
        lines = ["---", f"name: {name}"]
        if description_line is not None:
            lines.append(description_line)
        lines.extend(["license: HL3-LAW-MEDIA-MIL-SV", "---", body])
        return "\n".join(lines) + "\n"

    def guide_text(
        self,
        name: str,
        purpose: str = "提供测试用只读知识。",
        body: str = "正文。",
    ) -> str:
        return f"# {name}\n\n> 用途与加载时机：{purpose}\n\n{body}\n"

    def catalog_text(self, rows: list[tuple[str, str]] | None = None) -> str:
        if rows is None:
            rows = [("一", "CVE-2020-0001")]
        lines = ["# CVE 目录", ""]
        groups = {
            "一": "## 一级：已有公开的 Android 完整提权验证与公开 PoC 仓库",
            "二": "## 二级：已有 Android 漏洞复现，但完整提权尚未独立确认",
            "三": "## 三级：官方确认 Android 受影响，但缺少运行时验证",
            "四": "## 四级：历史归档、条件性影响、证据不足或非内核提权",
        }
        current = None
        for level, cve_id in rows:
            if level != current:
                lines.extend(["", groups[level], "", "| CVE | 说明 |", "| --- | --- |"])
                current = level
            lines.append(f"| `{cve_id}` | 测试条目 |")
        return "\n".join(lines) + "\n"

    def write_cve_package(self, name: str, description: str = "测试用途。") -> None:
        base = f"{KNOWLEDGE}/{name}"
        self.write(f"{base}/GUIDE.md", self.guide_text(name, description))
        self.write(f"{base}/references/process.md", "# 评估与测试参考\n\n## 主题\n\n内容。\n")
        self.write(
            f"{base}/references/adapted-projects.md",
            "# 已适配与公开项目资料\n\n## 公开参考范围\n\n- 测试。\n",
        )

    def make_aux_skills(self) -> None:
        main_refs = [
            "candidate-screening.md",
            "cve-workflow.md",
            "device-profile.md",
            "safety.md",
            "state-machine.md",
            "workspace.md",
        ]
        self.write(MAIN_SKILL, self.skill_text("android-jailbreak"))
        for ref in main_refs:
            self.write(f"skills/android-jailbreak/references/{ref}", "参考内容。\n")

        self.write(f"{KNOWLEDGE}/cve-catalog/GUIDE.md", self.guide_text("cve-catalog"))
        self.write(
            f"{KNOWLEDGE}/cve-catalog/references/catalog.md",
            self.catalog_text(),
        )
        self.write(f"{KNOWLEDGE}/poc-library/GUIDE.md", self.guide_text("poc-library"))
        self.write(f"{KNOWLEDGE}/poc-library/references/pocs.md", "PoC 索引。\n")
        self.write(f"{KNOWLEDGE}/poc-library/references/projects.md", "项目索引。\n")
        self.write_cve_package("cve-2020-0001")

    def make_package_files(self) -> None:
        license_path = self.root / "LICENSE"
        if not license_path.exists():
            self.write("LICENSE", "LICENSE\n")
        package_dirs = [self.root / "skills/android-jailbreak"]
        knowledge = self.root / KNOWLEDGE
        if knowledge.is_dir():
            package_dirs.extend(
                sorted(path for path in knowledge.iterdir() if path.is_dir())
            )
        for package_dir in package_dirs:
            relative = package_dir.relative_to(self.root).as_posix()
            self.write(f"{relative}/LICENSE", license_path.read_bytes())
            self.write(
                f"{relative}/NOTICE",
                check_repo.render_cve_skills.notice_for(package_dir.name),
            )

    def make_full_repo(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        self.make_aux_skills()
        self.write(
            "README.md",
            "v0.2.0\nskills/android-jailbreak/SKILL.md\nHL3-LAW-MEDIA-MIL-SV\n",
        )
        self.write("VERSION", "0.2.0\n")
        self.write("CHANGELOG.md", "## [v0.2.0] - 2026-12-24\n\n- 初始版本。\n")
        for name, content in {
            "AGENTS.md": "维护说明。\n",
            "GLOSSARY.md": "术语。\n",
            "skills/README.md": "技能说明。\n",
            "docs/third-party-notices.md": "第三方声明。\n",
            "evals/README.md": "评估说明。\n",
            ".gitignore": "/.scratch/\n",
        }.items():
            self.write(name, content)
        eval_data = {
            "skill": "android-jailbreak",
            "cases": [
                {
                    "id": "case-one",
                    "context": "测试上下文",
                    "prompt": "测试请求",
                    "assertions": ["应满足的验收条件"],
                }
            ],
        }
        self.write("evals/demo/cases.json", json.dumps(eval_data, ensure_ascii=False))
        self.write("evals/demo/README.md", "用例：`case-one`\n")
        self.make_package_files()
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 0)

    def test_valid_minimal_skills_pass(self) -> None:
        self.make_aux_skills()
        checker = self.checker()
        count, skills = checker.check_skills()
        self.assertEqual(count, 1)
        self.assertEqual(set(skills), {"android-jailbreak"})
        self.assertEqual(checker.errors, [])

    def test_check_skills_rejects_extra_top_level_skill(self) -> None:
        self.make_aux_skills()
        self.write("skills/poc-library/SKILL.md", self.skill_text("poc-library"))
        checker = self.checker()
        checker.check_skills()
        self.assertIn(
            "only android-jailbreak may be a top-level skill under skills/",
            "\n".join(checker.errors),
        )

    def test_check_skills_rejects_nested_skill_md_and_legacy_helpers(self) -> None:
        self.make_aux_skills()
        self.write(
            f"{KNOWLEDGE}/poc-library/SKILL.md",
            self.skill_text("poc-library"),
        )
        self.write("skills/android-jailbreak/helpers/legacy/GUIDE.md", "旧目录。\n")
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("extra SKILL.md", joined)
        self.assertIn("legacy helpers directory is not supported", joined)

    def test_unique_skill_entry_rejects_root_nested_and_case_variants(self) -> None:
        self.make_aux_skills()
        checker = self.checker()
        checker.check_skills()
        self.assertEqual(checker.errors, [])
        extra_entries = [
            "SKILL.md",
            "skill.md",
            "SkIlL.Md",
            f"{KNOWLEDGE}/cve-2020-0001/skill.md",
            f"{KNOWLEDGE}/poc-library/Skill.MD",
        ]
        for relative in extra_entries:
            with self.subTest(relative=relative):
                path = self.write(relative, self.skill_text("extra"))
                checker = self.checker()
                checker.check_skills()
                self.assertIn(
                    "extra SKILL.md entry is not allowed",
                    "\n".join(checker.errors),
                )
                path.unlink()

    def test_unique_skill_entry_ignores_excluded_directories(self) -> None:
        self.make_aux_skills()
        for relative in (
            ".git/SKILL.md",
            ".scratch/skill.md",
            ".codegraph/Skill.MD",
            "__pycache__/SKILL.md",
        ):
            self.write(relative, self.skill_text("excluded"))
        checker = self.checker()
        count, skills = checker.check_skills()
        self.assertEqual(count, 1)
        self.assertEqual(set(skills), {"android-jailbreak"})
        self.assertEqual(checker.errors, [])

    def test_unique_skill_entry_rejects_visible_aliases_to_excluded_targets(self) -> None:
        self.make_aux_skills()
        hidden_skill = self.write(
            ".scratch/private/SKILL.md", self.skill_text("hidden")
        )
        for link_name in ("SKILL.md", "skill.md"):
            with self.subTest(link_name=link_name):
                link = self.root / link_name
                try:
                    os.symlink(hidden_skill, link)
                except (OSError, NotImplementedError):
                    self.skipTest("file symlink creation is not available in this environment")
                checker = self.checker()
                checker.check_skills()
                self.assertIn("extra SKILL.md entry", "\n".join(checker.errors))
                link.unlink()

        alias_dir = self.root / "visible-alias"
        try:
            os.symlink(
                self.root / ".scratch/private",
                alias_dir,
                target_is_directory=True,
            )
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        checker = self.checker()
        checker.check_skills()
        self.assertIn("extra SKILL.md entry", "\n".join(checker.errors))
        alias_dir.unlink()

        checker = self.checker()
        count, skills = checker.check_skills()
        self.assertEqual(count, 1)
        self.assertEqual(set(skills), {"android-jailbreak"})
        self.assertEqual(checker.errors, [])

    def test_unique_skill_entry_rejects_symlink_alias_and_cycle(self) -> None:
        self.make_aux_skills()
        alias = self.root / "skill.md"
        try:
            os.symlink(self.root / MAIN_SKILL, alias)
        except (OSError, NotImplementedError):
            self.skipTest("file symlink creation is not available in this environment")
        checker = self.checker()
        checker.check_skills()
        self.assertIn("extra SKILL.md entry", "\n".join(checker.errors))
        alias.unlink()

        try:
            os.symlink(self.root / "loop-b", self.root / "loop-a", target_is_directory=True)
            os.symlink(self.root / "loop-a", self.root / "loop-b", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("broken or unresolved symbolic link", joined)

    def test_parse_scalar_accepts_supported_subset_and_types(self) -> None:
        self.assertEqual(check_repo.parse_scalar('"double"'), "double")
        self.assertEqual(check_repo.parse_scalar("'single'"), "single")
        self.assertEqual(check_repo.parse_scalar("'a''b'"), "a'b")
        self.assertEqual(check_repo.parse_scalar("true"), True)
        self.assertIsNone(check_repo.parse_scalar("null"))
        self.assertEqual(check_repo.parse_scalar("plain"), "plain")

    def test_parse_scalar_rejects_invalid_quotes_and_yaml_constructs(self) -> None:
        invalid = [
            '"unterminated',
            "'unterminated",
            '"double" trailing',
            "'a'b'",
            "[one, two]",
            "{key: value}",
            "key: value",
            "| block",
            "&anchor",
            "*alias",
        ]
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    check_repo.parse_scalar(value)

    def test_parse_frontmatter_reports_malformed_quotes(self) -> None:
        for line in ('description: "unterminated', "description: 'unterminated"):
            errors: list[str] = []
            with self.subTest(line=line):
                fields = check_repo.parse_frontmatter(
                    f"---\nname: demo\n{line}\nlicense: HL3-LAW-MEDIA-MIL-SV\n---\nBody\n",
                    self.root / "SKILL.md",
                    lambda path, message: errors.append(f"{path}: {message}"),
                )
                self.assertNotIn("description", fields)
                self.assertTrue(errors)

    def test_description_rejects_blank_and_yaml_collections(self) -> None:
        self.make_aux_skills()
        cases = [
            ('description: "   "', "description must be a non-empty string"),
            ("description: [one, two]", "YAML arrays and mappings"),
            ("description: {key: value}", "YAML arrays and mappings"),
            ("description: key: value", "unquoted scalar must not contain ':'"),
            ("description:", "missing required description field"),
            ("description: # comment", "missing required description field"),
        ]
        for description_line, expected in cases:
            with self.subTest(description_line=description_line):
                self.write(
                    MAIN_SKILL,
                    self.skill_text("android-jailbreak", description_line),
                )
                checker = self.checker()
                checker.check_skills()
                self.assertIn(expected, "\n".join(checker.errors))

    def test_resource_reference_must_stay_inside_skill(self) -> None:
        self.make_aux_skills()
        self.write("README.md", "outside\n")
        self.write(
            MAIN_SKILL,
            self.skill_text(
                "android-jailbreak", body="读取 `references/../../README.md`。"
            ),
        )
        checker = self.checker()
        checker.check_skills()
        self.assertIn("resource path escapes skill directory", "\n".join(checker.errors))

        self.write("skills/android-jailbreak/references/ok.md", "ok\n")
        self.write(
            MAIN_SKILL,
            self.skill_text(
                "android-jailbreak",
                body=(
                    "读取 `references/ok.md` 和 "
                    "`references/knowledge/poc-library/GUIDE.md`。"
                ),
            ),
        )
        checker = self.checker()
        checker.check_skills()
        self.assertEqual(checker.errors, [])

        self.write(
            MAIN_SKILL,
            self.skill_text(
                "android-jailbreak", body="读取 `references/knowledge/missing/GUIDE.md`。"
            ),
        )
        checker = self.checker()
        checker.check_skills()
        self.assertIn("resource path does not exist", "\n".join(checker.errors))

    def test_knowledge_guide_is_plain_markdown_and_checks_resources(self) -> None:
        self.make_aux_skills()
        guide = f"{KNOWLEDGE}/poc-library/GUIDE.md"
        self.write(guide, self.skill_text("poc-library"))
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("must be plain Markdown without YAML frontmatter", joined)
        self.assertIn("missing purpose line", joined)

        self.write(
            guide,
            self.guide_text(
                "poc-library",
                body="读取 `references/missing.md` 和 `../../../../README.md`。",
            ),
        )
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("resource path does not exist: references/missing.md", joined)
        self.assertIn("resource path escapes skill directory", joined)

    def test_nested_knowledge_markdown_resource_tokens_are_checked(self) -> None:
        self.make_aux_skills()
        nested = f"{KNOWLEDGE}/poc-library/references/projects.md"
        self.write(nested, "查看 `../../../../../README.md` 与 `references/missing.md`。\n")
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("resource path escapes skill directory", joined)
        self.assertIn("references/missing.md", joined)

    def test_knowledge_required_refs_and_guide_files_are_detected(self) -> None:
        self.make_aux_skills()
        (self.root / f"{KNOWLEDGE}/poc-library/references/projects.md").unlink()
        (self.root / f"{KNOWLEDGE}/cve-2020-0001/GUIDE.md").unlink()
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("required reference missing", joined)
        self.assertIn("knowledge package has no GUIDE.md", joined)

    def test_cve_guide_heading_must_match_directory_id(self) -> None:
        self.make_aux_skills()
        guide = f"{KNOWLEDGE}/cve-2020-0001/GUIDE.md"
        for title in ("# CVE-2021-9999：错误映射", "# CVE-2020-00010：后缀错误"):
            with self.subTest(title=title):
                self.write(
                    guide,
                    f"{title}\n\n> 用途与加载时机：测试。\n\n正文。\n",
                )
                checker = self.checker()
                checker.check_skills()
                self.assertIn(
                    "level-1 heading CVE id does not match directory name cve-2020-0001",
                    "\n".join(checker.errors),
                )

    def test_render_rejects_generated_targets_outside_skill(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_pkg = Path(outside.name) / "cve-2020-0001"
        outside_pkg.mkdir()
        (outside_pkg / "GUIDE.md").write_text(
            "# CVE-2020-0001：outside\n\n> 用途与加载时机：outside。\n",
            encoding="utf-8",
        )
        (outside_pkg / "references").mkdir()
        (outside_pkg / "references" / "process.md").write_text(
            "# process\n\n## 主题\n\n内容。\n", encoding="utf-8"
        )
        (outside_pkg / "references" / "adapted-projects.md").write_text(
            "# 项目\n\n## 公开参考范围\n\n- 测试。\n", encoding="utf-8"
        )
        knowledge = self.root / KNOWLEDGE
        knowledge.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(outside_pkg, knowledge / "cve-2020-0001", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn("resolves outside knowledge directory", "\n".join(errors))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
        self.assertFalse((outside_pkg / "LICENSE").exists())
        self.assertFalse((outside_pkg / "NOTICE").exists())

    def test_render_rejects_file_symlink_outside_package(self) -> None:
        self.make_aux_skills()
        self.write("LICENSE", "LICENSE\n")
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_file = Path(outside.name) / "outside-license.txt"
        outside_file.write_bytes(b"UNTOUCHED")
        target = self.root / KNOWLEDGE / "poc-library" / "LICENSE"
        try:
            os.symlink(outside_file, target)
        except (OSError, NotImplementedError):
            self.skipTest("file symlink creation is not available in this environment")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn("resolves outside knowledge package directory", "\n".join(errors))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
        self.assertEqual(outside_file.read_bytes(), b"UNTOUCHED")

    def test_render_rejects_internal_target_symlinks_without_writing(self) -> None:
        main_dir = "skills/android-jailbreak"
        cve_dir = f"{KNOWLEDGE}/cve-2020-0001"
        cases = [
            (f"{main_dir}/LICENSE", f"{main_dir}/references/safety.md"),
            (f"{main_dir}/NOTICE", f"{main_dir}/references/safety.md"),
            (
                f"{KNOWLEDGE}/poc-library/LICENSE",
                f"{KNOWLEDGE}/poc-library/references/projects.md",
            ),
            (
                f"{KNOWLEDGE}/poc-library/NOTICE",
                f"{KNOWLEDGE}/poc-library/references/projects.md",
            ),
            (f"{cve_dir}/GUIDE.md", f"{cve_dir}/references/process.md"),
            (
                f"{cve_dir}/references/process.md",
                f"{cve_dir}/references/adapted-projects.md",
            ),
            (
                f"{cve_dir}/references/adapted-projects.md",
                f"{cve_dir}/references/process.md",
            ),
        ]
        original_root = self.root
        for relative, target_relative in cases:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                self.root = Path(temp)
                try:
                    self.make_aux_skills()
                    self.write("LICENSE", "LICENSE\n")
                    target = self.root / relative
                    target.unlink(missing_ok=True)
                    try:
                        os.symlink(self.root / target_relative, target)
                    except (OSError, NotImplementedError):
                        self.skipTest(
                            "file symlink creation is not available in this environment"
                        )
                    entries_before, contents_before = self.tree_snapshot()
                    errors = check_repo.render_cve_skills.check(self.root)
                    self.assertIn(
                        "generated target must not be or traverse a symbolic link",
                        "\n".join(errors),
                    )
                    self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
                    self.assertEqual(
                        self.tree_snapshot(), (entries_before, contents_before)
                    )
                    self.assertTrue(target.is_symlink())
                finally:
                    self.root = original_root

    def test_render_rejects_internal_directory_symlink_without_writing(self) -> None:
        self.make_aux_skills()
        self.write("LICENSE", "LICENSE\n")
        base = self.root / KNOWLEDGE / "cve-2020-0001"
        actual_references = base / "actual-references"
        references = base / "references"
        references.rename(actual_references)
        try:
            os.symlink(actual_references, references, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        entries_before, contents_before = self.tree_snapshot()
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn(
            "generated target must not be or traverse a symbolic link",
            "\n".join(errors),
        )
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
        self.assertEqual(self.tree_snapshot(), (entries_before, contents_before))

    def test_render_rejects_symlinked_main_skill_root_outside_repo(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_skill = Path(outside.name) / "android-jailbreak"
        outside_pkg = outside_skill / "references" / "knowledge" / "cve-2020-0001"
        outside_pkg.mkdir(parents=True)
        (outside_pkg / "GUIDE.md").write_text(
            "# CVE-2020-0001：outside\n\n> 用途与加载时机：outside。\n",
            encoding="utf-8",
        )
        (outside_pkg / "references").mkdir()
        (outside_pkg / "references" / "process.md").write_text(
            "# process\n\n## 主题\n\n内容。\n", encoding="utf-8"
        )
        (outside_pkg / "references" / "adapted-projects.md").write_text(
            "# 项目\n\n## 公开参考范围\n\n- 测试。\n", encoding="utf-8"
        )
        skills = self.root / "skills"
        skills.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(outside_skill, skills / "android-jailbreak", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn("resolves outside skills directory", "\n".join(errors))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
        self.assertFalse((outside_skill / "LICENSE").exists())
        self.assertFalse((outside_skill / "NOTICE").exists())

    def test_render_rejects_knowledge_dir_symlink_outside_references(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_knowledge = Path(outside.name) / "knowledge"
        outside_pkg = outside_knowledge / "cve-2020-0001"
        outside_pkg.mkdir(parents=True)
        (outside_pkg / "GUIDE.md").write_text(
            "# CVE-2020-0001：outside\n\n> 用途与加载时机：outside。\n",
            encoding="utf-8",
        )
        (outside_pkg / "references").mkdir()
        (outside_pkg / "references" / "process.md").write_text(
            "# process\n\n## 主题\n\n内容。\n", encoding="utf-8"
        )
        (outside_pkg / "references" / "adapted-projects.md").write_text(
            "# 项目\n\n## 公开参考范围\n\n- 测试。\n", encoding="utf-8"
        )
        references = self.root / "skills" / "android-jailbreak" / "references"
        references.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(outside_knowledge, references / "knowledge", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn("resolves outside references directory", "\n".join(errors))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)
        self.assertFalse((outside_pkg / "LICENSE").exists())
        self.assertFalse((outside_pkg / "NOTICE").exists())

    def test_render_rejects_symlink_loop_and_missing_paths(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        skills = self.root / "skills"
        skills.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(skills / "loop-b", skills / "loop-a", target_is_directory=True)
            os.symlink(skills / "loop-a", skills / "loop-b", target_is_directory=True)
            os.symlink(skills / "loop-a", skills / "android-jailbreak", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation is not available in this environment")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertTrue(errors)
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)

        missing = self.root / "path-that-does-not-exist"
        self.assertTrue(check_repo.render_cve_skills.check(missing))
        self.assertEqual(check_repo.render_cve_skills.write(missing), 1)

    def test_catalog_coverage_derives_expected_packages(self) -> None:
        self.make_aux_skills()
        self.write(
            f"{KNOWLEDGE}/cve-catalog/references/catalog.md",
            self.catalog_text(
                [
                    ("一", "CVE-2020-0001"),
                    ("一", "CVE-2021-0002"),
                    ("二", "CVE-2022-0003"),
                    ("三", "CVE-2023-0005"),
                    ("三", "CVE-2026-0004"),
                ]
            ),
        )
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("declared CVE knowledge package missing: cve-2021-0002", joined)
        self.assertIn("declared CVE knowledge package missing: cve-2022-0003", joined)
        self.assertIn("declared CVE knowledge package missing: cve-2026-0004", joined)
        self.assertNotIn("cve-2023-0005", joined)

        for name in ("cve-2021-0002", "cve-2022-0003", "cve-2026-0004"):
            self.write_cve_package(name)
        checker = self.checker()
        checker.check_skills()
        self.assertEqual(checker.errors, [])

        self.write_cve_package("cve-2024-0006")
        checker = self.checker()
        checker.check_skills()
        self.assertIn(
            "CVE knowledge package is not declared by catalog coverage",
            "\n".join(checker.errors),
        )

    def test_catalog_duplicate_cve_and_invalid_package_name_are_rejected(self) -> None:
        self.make_aux_skills()
        self.write(
            f"{KNOWLEDGE}/cve-catalog/references/catalog.md",
            self.catalog_text(
                [("一", "CVE-2020-0001"), ("二", "CVE-2020-0001")]
            ),
        )
        self.write_cve_package("misc")
        checker = self.checker()
        checker.check_skills()
        joined = "\n".join(checker.errors)
        self.assertIn("duplicate CVE identifier CVE-2020-0001", joined)
        self.assertIn("invalid knowledge package name", joined)

    def test_catalog_without_declared_coverage_is_rejected(self) -> None:
        self.make_aux_skills()
        self.write(
            f"{KNOWLEDGE}/cve-catalog/references/catalog.md",
            "# CVE 目录\n\n## 三级：官方确认 Android 受影响，但缺少运行时验证\n",
        )
        checker = self.checker()
        checker.check_skills()
        self.assertIn(
            "catalog declares no covered CVE knowledge packages",
            "\n".join(checker.errors),
        )

    def test_markdown_links_ignore_external_and_anchor_but_check_local(self) -> None:
        self.write("README.md", "[ext](https://example.com) [a](#top) [local](docs/x.md)\n")
        self.write("docs/x.md", "x\n")
        checker = self.checker()
        self.assertEqual(checker.check_markdown_links([self.root / "README.md"]), 1)
        self.assertEqual(checker.errors, [])

    def test_markdown_links_reject_escape_missing_and_windows_paths(self) -> None:
        self.write("README.md", "[win](C:/work/file.md)\n")
        self.write("skills/demo/SKILL.md", "[outside](../../README.md)\n")
        checker = self.checker()
        checker.check_markdown_links(
            [self.root / "README.md", self.root / "skills/demo/SKILL.md"]
        )
        joined = "\n".join(checker.errors)
        self.assertIn("absolute local link is not portable", joined)
        self.assertIn("local link escapes skill directory", joined)

    def test_markdown_links_report_unreadable_file_and_continue(self) -> None:
        self.write("bad.md", b"\xff\xfe")
        self.write("good.md", "[local](bad.md)\n")
        checker = self.checker()
        checker.check_markdown_links([self.root / "bad.md", self.root / "good.md"])
        joined = "\n".join(checker.errors)
        self.assertIn("unable to read file", joined)
        # The readable file was still checked and sees that the target exists lexically.
        self.assertNotIn("good.md: line 1: local link target missing", joined)

    def test_secret_scan_finds_known_pattern_and_continues(self) -> None:
        self.write("README.md", "token = ghp_" + "a" * 24 + "\n")
        self.write("notes.md", "普通说明。\n")
        checker = self.checker()
        checked = checker.check_secrets([self.root / "README.md", self.root / "notes.md"])
        self.assertEqual(checked, 2)
        self.assertIn("suspected secret", "\n".join(checker.errors))

    def test_artifacts_reject_forbidden_tracked_paths(self) -> None:
        path = self.write(".scratch/tmp.log", "log\n")
        checker = self.checker()
        checker.check_artifacts([path])
        joined = "\n".join(checker.errors)
        self.assertIn("temporary or generated artifact is tracked", joined)
        self.assertIn("forbidden tracked artifact suffix", joined)

    def test_files_in_tree_reports_symlink_outside_repository(self) -> None:
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        outside_file = Path(outside.name) / "outside.txt"
        outside_file.write_text("outside\n", encoding="utf-8")
        link = self.root / "outside-link.txt"
        try:
            os.symlink(outside_file, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation is not available in this environment")
        checker = self.checker()
        files = checker.files_in_tree()
        self.assertNotIn(link, files)
        self.assertIn("file resolves outside repository", "\n".join(checker.errors))

    def eval_data(self) -> dict:
        return {
            "skill": "demo",
            "cases": [
                {
                    "id": "case-one",
                    "context": "测试上下文",
                    "prompt": "测试请求",
                    "assertions": ["应满足的验收条件"],
                }
            ],
        }

    def test_eval_files_and_readmes_are_required(self) -> None:
        checker = self.checker()
        self.assertEqual(checker.check_evals({}), 0)
        self.assertIn("no evaluation case JSON files found", "\n".join(checker.errors))

        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        checker = self.checker()
        checker.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("evaluation workflow README missing", "\n".join(checker.errors))

        self.write("evals/demo/README.md", "用例：`case-one`\n")
        checker = self.checker()
        self.assertEqual(checker.check_evals({"demo": self.root / "skills/demo/SKILL.md"}), 1)
        self.assertEqual(checker.errors, [])

    def test_eval_readme_must_document_each_case(self) -> None:
        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        self.write("evals/demo/README.md", "未列出用例。\n")
        checker = self.checker()
        checker.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("case id not documented: case-one", "\n".join(checker.errors))

    def test_invalid_eval_json_is_rejected(self) -> None:
        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", "{ invalid json")
        self.write("evals/demo/README.md", "说明。\n")
        checker = self.checker()
        self.assertEqual(checker.check_evals({"demo": self.root}), 0)
        self.assertIn("invalid JSON", "\n".join(checker.errors))

    def test_top_level_eval_readme_is_required(self) -> None:
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        self.write("evals/demo/README.md", "用例：`case-one`\n")
        checker = self.checker()
        checker.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("evaluation README missing or empty", "\n".join(checker.errors))

    def test_poc_revision_column_is_required_and_validated(self) -> None:
        header = "| CVE | 仓库 | 参考范围或作用 | 许可 | 参考状态 | 版本/提交 |\n| --- | --- | --- | --- | --- | --- |\n"
        row = "| CVE-2020-0001 | [demo](https://example.com) | 范围 | 未确认 | 状态 | 未固定（待核实） |\n"
        pocs = f"{KNOWLEDGE}/poc-library/references/pocs.md"
        self.write(pocs, header + row)
        checker = self.checker()
        checker.check_poc_revisions()
        self.assertEqual(checker.errors, [])

        self.write(
            pocs,
            "| CVE | 仓库 | 参考范围或作用 | 许可 | 参考状态 |\n| --- | --- | --- | --- | --- |\n"
            + row,
        )
        checker = self.checker()
        checker.check_poc_revisions()
        self.assertIn("revision column missing", "\n".join(checker.errors))

    def test_project_consistency_requires_license_and_notices(self) -> None:
        self.make_full_repo()
        checker = self.checker()
        checker.check_project_consistency()
        self.assertEqual(checker.errors, [])

        (self.root / "LICENSE").unlink()
        checker = self.checker()
        checker.check_project_consistency()
        self.assertIn("distribution license file missing", "\n".join(checker.errors))

    def test_versioning_requires_semver_and_matching_docs(self) -> None:
        self.make_full_repo()
        checker = self.checker()
        checker.check_versioning()
        self.assertEqual(checker.errors, [])

        self.write("VERSION", "0.1\n")
        checker = self.checker()
        checker.check_versioning()
        self.assertIn("version must use MAJOR.MINOR.PATCH", "\n".join(checker.errors))

        self.write("VERSION", "0.3.0\n")
        checker = self.checker()
        checker.check_versioning()
        self.assertIn("missing heading for v0.3.0", "\n".join(checker.errors))

    def test_cve_template_check_detects_generated_drift(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        base = f"{KNOWLEDGE}/cve-2020-0001"
        self.write(
            f"{base}/GUIDE.md",
            self.guide_text("CVE-2020-0001：demo", "测试用途。", "正文。"),
        )
        self.write(
            f"{base}/references/process.md",
            "# CVE-2020-0001 评估与测试参考\n\n## 漏洞主题\n\n主题。\n"
            "\n## 适用性核查\n\n核查。\n\n## 参考流程（不含可执行代码）\n\n旧流程。\n"
            "\n## 结果要求\n\n旧结果。\n",
        )
        self.write(
            f"{base}/references/adapted-projects.md",
            "# CVE-2020-0001 已适配与公开项目资料\n\n## 公开参考范围\n\n"
            "- **[demo](https://github.com/example/demo)**\n"
            "  - 许可：未确认\n"
            "  - 参考范围：测试。\n"
            "  - 说明：测试。\n",
        )
        self.write(f"{base}/LICENSE", "LICENSE\n")
        self.write(f"{base}/NOTICE", check_repo.render_cve_skills.notice_for("cve-2020-0001"))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 0)
        self.assertEqual(check_repo.render_cve_skills.check(self.root), [])
        generated = (self.root / f"{base}/GUIDE.md").read_text(encoding="utf-8")
        self.assertFalse(generated.startswith("---"))
        self.assertIn("> 用途与加载时机：测试用途。", generated)
        self.assertIn("[safety.md](../../safety.md)", generated)

        skill_license = self.root / f"{base}/LICENSE"
        skill_license.write_bytes(b"LICENSE\r\n")
        self.assertEqual(check_repo.render_cve_skills.check(self.root), [])
        skill_license.write_bytes(b"LICENSE\n")

        notice = self.root / f"{base}/NOTICE"
        notice.unlink()
        self.assertIn(
            f"{base}/NOTICE: cannot read generated file",
            "\n".join(check_repo.render_cve_skills.check(self.root)),
        )
        self.write(
            f"{base}/NOTICE",
            check_repo.render_cve_skills.notice_for("cve-2020-0001"),
        )

        guide_file = self.root / f"{base}/GUIDE.md"
        guide_file.write_text(
            guide_file.read_text(encoding="utf-8") + "\n手工漂移。\n", encoding="utf-8"
        )
        self.assertIn(
            f"{base}/GUIDE.md: generated content is out of date",
            "\n".join(check_repo.render_cve_skills.check(self.root)),
        )

    def test_cve_guide_requires_plain_title_and_purpose(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        base = f"{KNOWLEDGE}/cve-2020-0001"
        self.write(
            f"{base}/GUIDE.md",
            "---\nname: cve-2020-0001\ndescription: demo\n---\n正文。\n",
        )
        self.write(f"{base}/references/process.md", "# 评估\n\n## 主题\n\n内容。\n")
        self.write(f"{base}/references/adapted-projects.md", "# 项目\n\n## 公开参考范围\n\n- 测试。\n")
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn(f"{base}/GUIDE.md: invalid guide header", "\n".join(errors))

    def test_cve_template_check_reports_unreadable_source(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        base = f"{KNOWLEDGE}/cve-2020-0001"
        self.write(
            f"{base}/GUIDE.md",
            self.guide_text("CVE-2020-0001：demo"),
        )
        self.write(f"{base}/references/process.md", b"\xff\xfe")
        self.write(
            f"{base}/references/adapted-projects.md",
            "# CVE-2020-0001 已适配与公开项目资料\n",
        )
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn(
            f"{base}/references/process.md: cannot read source file",
            "\n".join(errors),
        )
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)

    def test_run_passes_on_complete_minimal_fixture(self) -> None:
        self.make_full_repo()
        checker = self.checker()
        skill_count, stats = checker.run()
        self.assertEqual(skill_count, 1)
        self.assertEqual(checker.errors, [])
        self.assertEqual(stats["skills"], 1)
        self.assertGreaterEqual(stats["links"], 0)


if __name__ == "__main__":
    unittest.main()
