# 单技能内置 references/knowledge 分发并支持多安装方式

> 关系：落实 ADR 0003 的单一工作流入口；取代 ADR 0006 和 ADR 0013 中“各辅助技能 / CVE 专用技能作为独立技能目录分别由客户端安装注册”的分发形式，保留其职责划分、只读边界与 PoC 不携带可执行代码的约定。加载时机由 [ADR 0016](0016-bundled-knowledge-loading-order.md) 规定。

## 决策

仓库只在 `skills/android-jailbreak/` 保留一个顶层技能，整个技能目录内只有一个 `SKILL.md`。`poc-library`、`cve-catalog` 和所有内置 CVE 知识包移动到该技能内的 `references/knowledge/`：

```text
skills/android-jailbreak/
├── SKILL.md
├── LICENSE
├── NOTICE
└── references/
    ├── safety.md
    ├── ...
    └── knowledge/
        ├── poc-library/
        │   ├── GUIDE.md
        │   ├── LICENSE
        │   ├── NOTICE
        │   └── references/
        ├── cve-catalog/
        │   ├── GUIDE.md
        │   ├── LICENSE
        │   ├── NOTICE
        │   └── references/
        └── cve-<年份>-<编号>/
            ├── GUIDE.md
            ├── LICENSE
            ├── NOTICE
            └── references/
```

具体约定：

- 内部知识入口使用普通 Markdown `GUIDE.md`，不包含 YAML frontmatter，也不存在嵌套 `SKILL.md`。知识包不是客户端技能，不注册为一层技能列表中的条目；主工作流按文件路径读取它们。这样即使客户端工具递归扫描 `SKILL.md`，也不会把知识包当成独立技能。
- 以 [Agent Skills 开放规范](https://agentskills.io/specification.md) 推荐的 `references/` 资源组织知识：`SKILL.md` 保持精简，阶段规则和知识包放在 `references/` 下按需读取。最终目录比粗略的顶层 `helpers/` 更深，但目标知识包入口由主 `SKILL.md` 直接链接、每包再用自己的 `references/` 文件承载细节，仍保持按任务推进的渐进披露。
- 内部资源路径基准明确：主 `SKILL.md` 中的路径相对于 `android-jailbreak/` 技能根目录；知识包 `GUIDE.md` 中的 `references/...` 相对于该 `GUIDE.md` 所在目录，跨包引用使用 `../<同级包>/GUIDE.md` 等不越出技能根目录的相对路径。主工作流不使用客户端专有的技能 URI、隐藏字段或跨技能调用协议。
- 推荐使用 [Skills CLI](https://github.com/vercel-labs/skills) 安装（当前 CLI 会复制或链接整个技能目录），但**不把它作为唯一受支持的安装方式**：也可以按开放规范把完整 `skills/android-jailbreak/` 目录复制到客户端技能目录，或使用其他符合规范的安装器。安装主技能后，所有必要知识资源随目录分发，不依赖源仓库、独立知识包或其他外部文件。
- 每个知识包目录保留 `LICENSE` 与 `NOTICE`。模板生成与静态检查同步适配：`scripts/render_cve_skills.py` 负责共享段落和许可证同步，`scripts/check_repo.py` 检查全仓库只有一个 `SKILL.md`、知识包命名、必需文件、许可证/声明、版本与链接边界，并从 `cve-catalog/references/catalog.md` 的一级、二级和 `CVE-2026-*` 覆盖规则推导应存在的 CVE 包集合，不硬编码包数量。
- 为 v0.1.x 用户提供迁移说明，明确如何识别此前由本仓库安装后残留的辅助技能入口，只清理可核实来源的条目，不误删其他项目或用户自定义内容。

## 未采纳的原始补丁做法

原始 Issue 补丁把知识包放在 `helpers/` 下并继续在每个包内保留 `SKILL.md`，同时把 `npx skills` 写成唯一安装方式，并按固定的 `poc-library` 优先顺序加载。本决策调整为：

1. 使用 `references/knowledge/` 与普通 Markdown `GUIDE.md`，不依赖嵌套 `SKILL.md` 是否被某个扫描器忽略；这更符合规范资源组织，也降低客户端实现变化带来的风险。
2. 保留手动完整目录安装和其他开放规范安装方式，避免把某一 CLI 的安装器行为当成规范要求。
3. 采用阶段化按需加载（见 ADR 0016），不强制把 `poc-library` 作为所有流程的首个预加载包。
