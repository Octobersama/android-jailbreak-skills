# Changelog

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
