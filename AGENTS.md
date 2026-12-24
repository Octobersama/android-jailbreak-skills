## Agent skills

### Issue tracker

工单和需求文档使用本地 Markdown，按功能存放在 `.scratch/` 下。读写规则见 `docs/agents/issue-tracker.md`。

### Triage labels

工单分流使用五个默认标签。设置 `Status:` 时查阅 `docs/agents/triage-labels.md`。

### Domain docs

项目采用单一上下文（single-context）。探索项目前，按 `docs/agents/domain.md` 的约定查阅术语表和架构决策记录。

## 开发本项目的技能

- 新增或拆分技能时，按[源码与协作约定](skills/README.md)区分面向用户的工作流入口和随主技能内置的只读知识资源。格式以 [Agent Skills 开放规范](https://agentskills.io/specification.md)为准。设计取舍见[设计与评估建议](docs/skill-design.md)。
- 修改工作流时，按[评估约定](evals/README.md)检查入口选择、内置知识资源交接、停止条件和交付结果。
- 涉及安装、发现、调用或资源路径时，按目标版本核对[客户端差异](docs/skill-clients.md)。将客户端特有的配置与可移植的任务指令分开。
- 修改技能、文档、评估或分发声明后，运行 `python3 scripts/check_repo.py` 和 `python3 -m unittest discover -s tests -v`；这些检查只读取仓库文件或临时测试数据，不连接设备、不下载第三方程序，也不执行漏洞利用代码。
- 版本管理见[版本管理](docs/versioning.md)：变更技能或分发内容时同步更新 `VERSION` 和 `CHANGELOG.md`；创建 Git tag 和 GitHub Release 由发布时单独执行。
- 技能分发遵循 Agent Skills 开放规范：仓库只对外提供一个顶层技能 `android-jailbreak`（`skills/android-jailbreak/SKILL.md`），`skills/` 下不出现其他技能目录或嵌套 `SKILL.md`。只读知识包内置在 `skills/android-jailbreak/references/knowledge/` 下，入口是普通 Markdown `GUIDE.md`，随主技能目录一起分发，不注册为客户端独立技能；主技能目录与每个内置知识包目录保留 `LICENSE` 和 `NOTICE`。推荐使用 [skills CLI](https://github.com/vercel-labs/skills) 安装，也支持手动复制完整技能目录和其他符合规范的安装方式；不要将某一 CLI 的实现行为写成唯一安装方式。CVE 知识包是只读知识辅助，必须依赖 `android-jailbreak` 主工作流，不能写成独立设备操作入口；公共模板和包文件由 `scripts/render_cve_skills.py` 统一生成或校验，知识包覆盖集合由 `scripts/check_repo.py` 按 `cve-catalog/references/catalog.md` 的覆盖规则推导，不硬编码包数量。分发行为变更时提供旧版本迁移说明，明确如何识别并安全清理旧入口。

### 文档表述

- 分发技能（`skills/**`）和通用入口、维护文档（`AGENTS.md`、`README.md`、`skills/README.md`）只写稳定的规则与知识。不要记录某次修改、复核、迁移、提交或会话过程，例如“复核日期/复核变更”“本次/上一轮”“初判到复核”“用户确认”“保留某级”。
- 职责与能力边界写成不依赖版本时点的陈述，避免“首版”“首批”“当前范围”“远期规划”等时间化措辞；直接说明只做什么、不做什么，例如“本工作流只做临时 root，不负责持久化 root 管理器交接”。
- 证据限制写成稳定的证据陈述，例如“公开资料未提供 Android 运行记录”，不要写成本轮审查的流水账。
- 例外：ADR、第三方许可与修改声明，以及专门的发布说明或审计记录，可以按用途保留决策背景、修改范围或历史记录；这些内容放在对应文档中，不复制进技能规则和通用入口文档。

## 第三方材料与净室复刻

本项目原创内容由 OctoberSama 署名，采用 [HL3-LAW-MEDIA-MIL-SV](LICENSE)。引入第三方代码、技能指令、文档或素材前，按具体文件、版本和预期分发方式核对许可，翻译和改编也在核对范围内。

- **允许分发且能同时满足各方条款时**，可保留第三方材料的原许可随项目分发。只有获得相应授权时才可改用其他许可。在[第三方许可声明](docs/third-party-notices.md)或随包文档中标明来源、版本、适用文件和许可，按上游要求附带许可原文、署名、通知和修改说明。已确认适用 CC0 且无其他义务的材料默认不另作标记。
- **禁止分发、许可不兼容或授权不明时**，不引入原件、译文或改写版本。需要复现功能时，在法律和合同允许的范围内按净室原则分工。
  1. 提取者根据合法可用的接口资料和可观察行为，用自己的表述编写功能规格与验收用例，涵盖输入、输出、边界条件和异常行为。交接材料不得包含上游源码、伪代码、原文或实现细节。
  2. 由未接触上游实现的人员或使用隔离上下文的智能体，仅依据规格和用例独立实现并验证。保留规格来源、交接记录和验证结果。
