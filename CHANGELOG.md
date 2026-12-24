# Changelog

## [v0.2.0] - 2026-12-24

### Added

- 新增 ADR 0016《内置知识资源按任务阶段按需加载》与 ADR 0017《单技能内置 references/knowledge 分发并支持多安装方式》，记录单入口、普通 Markdown 知识资源、路径基准、渐进披露与安装策略。
- 新增[旧版本迁移说明](docs/migration-v0.2.md)，说明如何安全识别并清理 v0.1.x 残留的独立辅助技能入口，避免误删其他项目或自定义内容。
- 新增内置知识加载评估用例 `bundled-knowledge-loading`、`cve-knowledge-via-catalog`。

### Changed

- 分发收敛为单一顶层技能 `android-jailbreak`；`cve-catalog`、`poc-library` 与全部 CVE 知识包移至 `skills/android-jailbreak/references/knowledge/`，随主技能目录一起分发，不再注册或单独安装为客户端技能。
- 内部知识包不再包含 `SKILL.md` 或 YAML 技能元数据，统一使用普通 Markdown 入口 `GUIDE.md` 和包内 `references/` 文档；整个分发包只保留 `skills/android-jailbreak/SKILL.md` 一个技能入口。
- 保持推荐使用 Skills CLI 完整安装技能目录，同时支持符合 Agent Skills 开放规范的手动完整目录安装和其他安装方式；不再将 `npx skills` 描述为唯一安装途径，也不依赖某一 CLI 版本的递归发现细节。
- 按阶段按需读取知识资源：需要现成实现或公开 PoC 线索时读取 `poc-library`，取得设备画像和内核事实后读取 `cve-catalog` 筛选条目，再只为短名单或重点候选读取对应 CVE 知识包；不强制启动时加载全部索引，不采用无条件固定 `poc-library` 优先顺序，也不允许从 PoC 链接绕过目录直接展开 CVE 知识包。
- 主工作流与参考文档同步新的 `references/knowledge/.../GUIDE.md` 路径基准和加载规则；`README.md`、`skills/README.md`、`AGENTS.md`、`GLOSSARY.md`、`docs/skill-design.md`、`docs/skill-clients.md`、`docs/workflow-design.md`、ADR 0006/0011/0012/0013/0016/0017 和评估用例同步更新。
- 重构 `scripts/check_repo.py`：校验唯一的 `SKILL.md`、合规知识包命名与路径边界、必需 `GUIDE.md`/参考文件、CVE 知识包一级标题与目录编号一致、重复标识、许可证与声明，并从 `cve-catalog/references/catalog.md` 的一级、二级及 `CVE-2026-*` 覆盖规则推导预期 CVE 包集合，不硬编码包数量。
- 重构 `scripts/render_cve_skills.py`：适配 `references/knowledge/` 与普通 Markdown `GUIDE.md` 模板，继续生成共享段落、`LICENSE`/`NOTICE` 并检测生成内容漂移，且在写入前拒绝解析到技能目录外的生成目标；仓库检查仍仅依赖 Python 标准库。
- 补强唯一技能入口静态检查：对仓库有效范围做大小写不敏感的全仓 `SKILL.md` 扫描，只允许 `skills/android-jailbreak/SKILL.md`，覆盖仓库根目录入口、嵌套入口、符号链接别名/循环，并保留 `.git`、`.scratch`、`.codegraph`、`__pycache__` 排除规则；排除目录按可见路径判断，不因可见入口的解析目标位于排除目录而忽略该入口。
- 补强生成器路径边界：在校验源文件与写入目标前，逐级验证仓库根目录、`skills/`、主技能目录、`references/`、`knowledge/`、知识包目录及具体资源路径，统一覆盖 `LICENSE`、`NOTICE`、`GUIDE.md`、`process.md`、`adapted-projects.md` 等全部最终生成目标；拒绝越界目录/文件符号链接、损坏链接和循环引用，且拒绝任何生成目标或其路径组件为符号链接；非法路径时返回非零且不写入任何文件。

## [v0.1.2] - 2026-12-23

### Added

- README 顶部加入圆形 logo、GitHub Stars / Releases / License 徽章。
- 增加 README 免责声明、LINUX DO 社区鸣谢以及 Material Symbols / Android robot 的来源与许可声明。
- 增加快速开始中的 Agent 安装提示词与 Skills CLI 手动安装说明，补充设备连接与调用示例。

### Changed

- 明确 CVE 专用技能为配合主工作流使用的只读辅助技能，按候选按需安装。
- 澄清客户端或 Harness 的环境要求，以及 USB 调试一律允许的信任条件。
- README 展示版本号改为可选，`VERSION` 与 `CHANGELOG.md` 保持版本权威来源。

## [v0.1.0] - 2026-12-23

### Added

- 初始版本管理：`VERSION`、`CHANGELOG.md` 与版本约定文档。
- 工作流终态：`不可达` 与 `提权成功`；单次 `uid=0` 等关键进展归为 `重大突破`，不作为终态。
- 到达终态 `提权成功` 时，产出利用方法文档与 Python 脚本；设备工作区 README 维护 CVE 路线状态表。
- 内核文件未主动提供时优先联网搜索官方来源；工作区路径由用户确认；工作区 Git 提交节奏与远端授权规则；结论对齐规则。
- 独立路线自行推导并记录目标布局与偏移的说明、对应评估用例与 ADR。

### Changed

- 原单次提权里程碑改为 `重大突破`；终态结果统一为 `不可达` 与 `提权成功`。
- 许可证切换为官方 Hippocratic License 3.0 `HL3-LAW-MEDIA-MIL-SV` 变体：仅移除原 `CL`/第 8.3 节 Copyleft 模块并重编号后续条款，保留第 5 节（含第 5.2 节）展示、修改说明和衍生作品再分发要求。原 `HL3-CL-LAW-MEDIA-MIL-SV` 许可不再使用。
- 同步所有技能包内的 `LICENSE`、`NOTICE` 和许可元数据。
