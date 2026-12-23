import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_repo", REPO_ROOT / "scripts" / "check_repo.py"
)
check_repo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_repo)


class CheckRepoTest(unittest.TestCase):
    def setUp(self) -> None:
        self._old_root = check_repo.ROOT
        self._old_errors = check_repo.errors
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        check_repo.ROOT = self.root
        check_repo.errors = []

    def tearDown(self) -> None:
        check_repo.ROOT = self._old_root
        check_repo.errors = self._old_errors
        self._tmp.cleanup()

    def write(self, relative: str, content: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def skill_text(
        self,
        name: str,
        description_line: str | None = 'description: "valid description"',
        body: str = "正文。",
    ) -> str:
        lines = ["---", f"name: {name}"]
        if description_line is not None:
            lines.append(description_line)
        lines.extend(["license: HL3-CL-LAW-MEDIA-MIL-SV", "---", body])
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

    def test_valid_minimal_skills_pass(self) -> None:
        self.make_aux_skills()
        count, skills = check_repo.check_skills()
        self.assertEqual(count, 3)
        self.assertEqual(set(skills), {"android-jailbreak", "cve-catalog", "poc-library"})
        self.assertEqual(check_repo.errors, [])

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
            "# comment only",
        ]
        for value in invalid:
            with self.subTest(value=value):
                try:
                    parsed = check_repo.parse_scalar(value)
                except ValueError:
                    continue
                if value == "# comment only":
                    self.assertIsNone(parsed)
                else:
                    self.fail(f"did not reject {value!r}")

    def test_parse_frontmatter_reports_malformed_quotes(self) -> None:
        for line in ('description: "unterminated', "description: 'unterminated"):
            with self.subTest(line=line):
                check_repo.errors = []
                fields = check_repo.parse_frontmatter(
                    f"---\nname: demo\n{line}\nlicense: HL3-CL-LAW-MEDIA-MIL-SV\n---\nBody\n",
                    self.root / "SKILL.md",
                )
                self.assertNotIn("description", fields)
                self.assertTrue(check_repo.errors)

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
                check_repo.errors = []
                check_repo.check_skills()
                joined = "\n".join(check_repo.errors)
                self.assertIn(expected, joined)

    def test_resource_reference_must_stay_inside_skill(self) -> None:
        self.make_aux_skills()
        self.write("README.md", "outside\n")
        self.write(
            "skills/demo/SKILL.md",
            self.skill_text("demo", body="读取 `references/../../README.md`。"),
        )
        check_repo.errors = []
        check_repo.check_skills()
        self.assertIn("resource path escapes skill directory", "\n".join(check_repo.errors))

        self.write("skills/demo/references/ok.md", "ok\n")
        self.write(
            "skills/demo/SKILL.md",
            self.skill_text("demo", body="读取 `references/ok.md`。"),
        )
        check_repo.errors = []
        check_repo.check_skills()
        self.assertEqual(check_repo.errors, [])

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
        check_repo.errors = []
        self.assertEqual(check_repo.check_evals({}), 0)
        self.assertIn("no evaluation case JSON files found", "\n".join(check_repo.errors))

        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        check_repo.errors = []
        check_repo.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("evaluation workflow README missing", "\n".join(check_repo.errors))

        self.write("evals/demo/README.md", "用例：`case-one`\n")
        check_repo.errors = []
        self.assertEqual(
            check_repo.check_evals({"demo": self.root / "skills/demo/SKILL.md"}), 1
        )
        self.assertEqual(check_repo.errors, [])

    def test_eval_readme_must_document_each_case(self) -> None:
        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        self.write("evals/demo/README.md", "未列出用例。\n")
        check_repo.errors = []
        check_repo.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("case id not documented: case-one", "\n".join(check_repo.errors))

    def test_invalid_eval_json_is_rejected(self) -> None:
        self.write("evals/README.md", "评估说明。\n")
        self.write("evals/demo/cases.json", "{ invalid json")
        self.write("evals/demo/README.md", "说明。\n")
        check_repo.errors = []
        self.assertEqual(check_repo.check_evals({"demo": self.root}), 0)
        self.assertIn("invalid JSON", "\n".join(check_repo.errors))


    def test_top_level_eval_readme_is_required(self) -> None:
        self.write("evals/demo/cases.json", json.dumps(self.eval_data(), ensure_ascii=False))
        self.write("evals/demo/README.md", "用例：`case-one`\n")
        check_repo.errors = []
        check_repo.check_evals({"demo": self.root / "skills/demo/SKILL.md"})
        self.assertIn("evaluation README missing or empty", "\n".join(check_repo.errors))

    def test_project_consistency_requires_license_and_notices(self) -> None:
        self.write(
            "README.md",
            "skills/android-jailbreak/SKILL.md\nskills/cve-catalog/SKILL.md\n"
            "skills/poc-library/SKILL.md\nHL3-CL-LAW-MEDIA-MIL-SV\n",
        )
        self.write("AGENTS.md", "维护说明。\n")
        self.write("GLOSSARY.md", "术语。\n")
        self.write("skills/README.md", "技能说明。\n")
        self.write("evals/README.md", "评估说明。\n")
        self.write("docs/third-party-notices.md", "第三方声明。\n")
        self.write(".gitignore", "/.scratch/\n")
        check_repo.errors = []
        check_repo.check_project_consistency([])
        self.assertIn("distribution license file missing", "\n".join(check_repo.errors))

        self.write("LICENSE", "HIPPOCRATIC LICENSE\n")
        check_repo.errors = []
        check_repo.check_project_consistency([])
        self.assertEqual(check_repo.errors, [])


if __name__ == "__main__":
    unittest.main()
