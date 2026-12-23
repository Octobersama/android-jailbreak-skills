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

    def make_aux_skills(self) -> None:
        required = {
            "android-jailbreak": [
                "candidate-screening.md",
                "cve-workflow.md",
                "device-profile.md",
                "safety.md",
                "state-machine.md",
                "workspace.md",
            ],
            "cve-catalog": ["catalog.md"],
            "poc-library": ["pocs.md", "projects.md"],
        }
        for name, refs in required.items():
            self.write(f"skills/{name}/SKILL.md", self.skill_text(name))
            for ref in refs:
                self.write(f"skills/{name}/references/{ref}", "参考内容。\n")

    def make_package_files(self) -> None:
        license_path = self.root / "LICENSE"
        if not license_path.exists():
            self.write("LICENSE", "LICENSE\n")
        for skill in sorted((self.root / "skills").iterdir()):
            if not skill.is_dir():
                continue
            self.write(f"skills/{skill.name}/LICENSE", license_path.read_bytes())
            self.write(
                f"skills/{skill.name}/NOTICE",
                check_repo.render_cve_skills.notice_for(skill.name),
            )

    def make_full_repo(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        self.make_aux_skills()
        self.write(
            "README.md",
            "v0.1.0\nskills/android-jailbreak/SKILL.md\nskills/cve-catalog/SKILL.md\n"
            "skills/poc-library/SKILL.md\nHL3-LAW-MEDIA-MIL-SV\n",
        )
        self.write("VERSION", "0.1.0\n")
        self.write("CHANGELOG.md", "## [v0.1.0] - 2026-12-23\n\n- 初始版本。\n")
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

    def test_valid_minimal_skills_pass(self) -> None:
        self.make_aux_skills()
        checker = self.checker()
        count, skills = checker.check_skills()
        self.assertEqual(count, 3)
        self.assertEqual(set(skills), {"android-jailbreak", "cve-catalog", "poc-library"})
        self.assertEqual(checker.errors, [])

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
                self.write("skills/demo/SKILL.md", self.skill_text("demo", description_line))
                checker = self.checker()
                checker.check_skills()
                self.assertIn(expected, "\n".join(checker.errors))

    def test_resource_reference_must_stay_inside_skill(self) -> None:
        self.make_aux_skills()
        self.write("README.md", "outside\n")
        self.write(
            "skills/demo/SKILL.md",
            self.skill_text("demo", body="读取 `references/../../README.md`。"),
        )
        checker = self.checker()
        checker.check_skills()
        self.assertIn("resource path escapes skill directory", "\n".join(checker.errors))

        self.write("skills/demo/references/ok.md", "ok\n")
        self.write(
            "skills/demo/SKILL.md",
            self.skill_text("demo", body="读取 `references/ok.md`。"),
        )
        checker = self.checker()
        checker.check_skills()
        self.assertEqual(checker.errors, [])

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
        self.write("skills/poc-library/references/pocs.md", header + row)
        checker = self.checker()
        checker.check_poc_revisions()
        self.assertEqual(checker.errors, [])

        self.write(
            "skills/poc-library/references/pocs.md",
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

        self.write("VERSION", "0.2.0\n")
        checker = self.checker()
        checker.check_versioning()
        joined = "\n".join(checker.errors)
        self.assertIn("missing heading for v0.2.0", joined)
        self.assertIn("does not state current version v0.2.0", joined)

    def test_cve_template_check_detects_generated_drift(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        self.write(
            "skills/cve-2020-0001/SKILL.md",
            "---\nname: cve-2020-0001\ndescription: \"demo\"\n"
            "license: HL3-LAW-MEDIA-MIL-SV\n---\n\n# CVE-2020-0001：demo\n\n正文。\n",
        )
        self.write(
            "skills/cve-2020-0001/references/process.md",
            "# CVE-2020-0001 评估与测试参考\n\n## 漏洞主题\n\n主题。\n"
            "\n## 适用性核查\n\n核查。\n\n## 参考流程（不含可执行代码）\n\n旧流程。\n"
            "\n## 结果要求\n\n旧结果。\n",
        )
        self.write(
            "skills/cve-2020-0001/references/adapted-projects.md",
            "# CVE-2020-0001 已适配与公开项目资料\n\n## 公开参考范围\n\n"
            "- **[demo](https://github.com/example/demo)**\n"
            "  - 许可：未确认\n"
            "  - 参考范围：测试。\n"
            "  - 说明：测试。\n",
        )
        self.write("skills/cve-2020-0001/LICENSE", "LICENSE\n")
        self.write("skills/cve-2020-0001/NOTICE", check_repo.render_cve_skills.notice_for("cve-2020-0001"))
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 0)
        self.assertEqual(check_repo.render_cve_skills.check(self.root), [])

        skill_license = self.root / "skills/cve-2020-0001/LICENSE"
        skill_license.write_bytes(b"LICENSE\r\n")
        self.assertEqual(check_repo.render_cve_skills.check(self.root), [])
        skill_license.write_bytes(b"LICENSE\n")

        notice = self.root / "skills/cve-2020-0001/NOTICE"
        notice.unlink()
        self.assertIn(
            "skills/cve-2020-0001/NOTICE: cannot read generated file",
            "\n".join(check_repo.render_cve_skills.check(self.root)),
        )
        self.write(
            "skills/cve-2020-0001/NOTICE",
            check_repo.render_cve_skills.notice_for("cve-2020-0001"),
        )

        skill_file = self.root / "skills/cve-2020-0001/SKILL.md"
        skill_file.write_text(skill_file.read_text(encoding="utf-8") + "\n手工漂移。\n", encoding="utf-8")
        self.assertIn(
            "skills/cve-2020-0001/SKILL.md: generated content is out of date",
            "\n".join(check_repo.render_cve_skills.check(self.root)),
        )

    def test_cve_template_check_reports_unreadable_source(self) -> None:
        self.write("LICENSE", "LICENSE\n")
        self.write(
            "skills/cve-2020-0001/SKILL.md",
            self.skill_text("cve-2020-0001", body="# CVE-2020-0001：demo\n\n正文。\n"),
        )
        self.write("skills/cve-2020-0001/references/process.md", b"\xff\xfe")
        self.write(
            "skills/cve-2020-0001/references/adapted-projects.md",
            "# CVE-2020-0001 已适配与公开项目资料\n",
        )
        errors = check_repo.render_cve_skills.check(self.root)
        self.assertIn(
            "skills/cve-2020-0001/references/process.md: cannot read source file",
            "\n".join(errors),
        )
        self.assertEqual(check_repo.render_cve_skills.write(self.root), 1)

    def test_run_passes_on_complete_minimal_fixture(self) -> None:
        self.make_full_repo()
        checker = self.checker()
        skill_count, stats = checker.run()
        self.assertEqual(skill_count, 3)
        self.assertEqual(checker.errors, [])
        self.assertEqual(stats["skills"], 3)
        self.assertGreaterEqual(stats["links"], 0)


if __name__ == "__main__":
    unittest.main()
