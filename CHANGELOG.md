# Changelog

## [v0.2.0] - 2026-12-24

### Added

- 新增 ADR 0016《内置知识资源按任务阶段按需加载》与 ADR 0017《单技能内置 `references/knowledge` 分发并支持多安装方式》，明确单入口、普通 Markdown 知识资源、路径基准、渐进披露与安装策略。
- 新增[旧版本迁移说明](docs/migration-v0.2.md)，说明如何识别、备份并清理 v0.1.x 残留的独立辅助技能入口，避免误删其他项目、用户自定义技能或来源不明的目录。
- 新增内置知识加载评估用例 `bundled-knowledge-loading` 与 `cve-knowledge-via-catalog`，覆盖单一入口发现、按阶段加载知识资源和目录优先读取规则。
- 新增单一技能入口与生成资源的自动化回归测试，覆盖大小写变体 `SKILL.md`、仓库根目录/嵌套入口、排除目录、符号链接别名与循环、生成目标越界及内部符号链接场景；测试集当前覆盖 43 项检查。

### Changed

- 分发结构由“主技能 + 76 个独立辅助技能/知识包”收敛为单一顶层技能 `android-jailbreak`；`cve-catalog`、`poc-library` 与全部 74 个 CVE 知识包移至 `skills/android-jailbreak/references/knowledge/`，随主技能目录一起分发，不再注册或单独安装为客户端技能。
- 内置知识包移除 `SKILL.md` 与 YAML 技能元数据，统一使用普通 Markdown 入口 `GUIDE.md` 和包内 `references/` 文档；整个分发目录只在 `skills/android-jailbreak/SKILL.md` 保留一个技能入口。
- 保持推荐使用 Skills CLI 完整安装 `skills/android-jailbreak/`，同时支持符合 Agent Skills 开放规范的手动完整目录复制和其他安装方式；不再将 `npx skills` 描述为唯一安装途径，也不依赖特定 CLI 版本的递归发现行为。
- 主工作流按阶段和任务按需读取知识资源：需要现成实现或公开 PoC 线索时读取 `poc-library`；取得设备画像和内核事实后读取 `cve-catalog` 筛选条目；随后只为短名单或重点候选读取对应 CVE 知识包。不强制启动时加载全部索引，不采用无条件固定阅读顺序，也不允许从 PoC 链接绕过 `cve-catalog` 直接展开具体 CVE 知识包。
- 主工作流与参考文档同步新的 `references/knowledge/.../GUIDE.md` 路径基准、渐进加载规则和迁移说明；`README.md`、`skills/README.md`、`AGENTS.md`、`GLOSSARY.md`、`docs/skill-design.md`、`docs/skill-clients.md`、`docs/workflow-design.md`、ADR 0006/0011/0012/0013/0016/0017 与评估用例同步更新。
- 保持既有工作流行为与安全边界：风险确认、工作区路径确认、状态机终态、设备硬边界、证据与报告要求不变；本版本不引入可执行漏洞利用代码或设备端二进制。
- 重构 `scripts/check_repo.py`：校验唯一 `SKILL.md`、知识包命名与路径边界、必需 `GUIDE.md`/参考文件、CVE 知识包一级标题与目录编号一致、重复标识、许可证与声明，并从 `cve-catalog/references/catalog.md` 的一级、二级及 `CVE-2026-*` 覆盖规则推导预期 CVE 包集合，不硬编码包数量。
- 重构 `scripts/render_cve_skills.py`：适配 `references/knowledge/` 与普通 Markdown `GUIDE.md` 模板，继续生成共享段落、`LICENSE`/`NOTICE` 并检测生成内容漂移；仓库检查仍只依赖 Python 标准库。

### Fixed

- 修复唯一技能入口检查遗漏仓库根目录或大小写变体的问题：现在对有效仓库范围执行大小写不敏感的 `SKILL.md` 扫描，只允许 `skills/android-jailbreak/SKILL.md`，并检测符号链接别名、损坏链接和目录循环。
- 修复目录排除规则可能被符号链接绕过的问题：排除判断只作用于可见路径名称，不会因为可见入口的解析目标位于 `.git/`、`.scratch/`、`.codegraph/` 或 `__pycache__/` 而忽略该入口，同时保留这些目录的正常直接排除行为。
- 修复生成器在写入前未完整校验全部最终生成目标的问题：现在于读取任何生成源文件和首次写入前，逐级校验仓库根目录、`skills/`、主技能目录、`references/`、`knowledge/`、知识包目录和具体资源路径，统一覆盖 `LICENSE`、`NOTICE`、`GUIDE.md`、`process.md`、`adapted-projects.md` 等全部输出。
- 修复越界或内部符号链接可能导致生成器写入错误位置或覆盖其他文件的问题：生成器拒绝越界路径、损坏链接、循环引用，以及任何生成目标或其路径组件为符号链接的情况；存在非法目标时返回非零且不写入任何文件，并移除已被统一目标校验覆盖的重复边界检查。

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
