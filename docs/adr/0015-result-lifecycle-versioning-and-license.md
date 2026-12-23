# 结果生命周期、工作区交付、版本管理与许可证模块

> 关系：本决策取代 `docs/adr/0014-workflow-outcomes-workspace-git-and-kernel-search.md` 中结果分级与终态定义部分；保留其结果之外的内核检索、工作区路径确认、Git 提交与结论对齐规则。

工作流终态只有 `不可达` 与 `提权成功`。单次新 shell 实测 `uid=0`、关键原语、任意读写或确认可行的完整利用路径作为 `重大突破`，是非终态里程碑，不得写成终态 `提权成功`。`提权成功` 要求在给定当前会话内由新 shell 实测证明获得 `uid=0`，并验证临时 root 可正常使用、完成该路线所需的清理、退出或会话内复测；到达后必须总结利用方法，产出 `docs/exploit.md` 与 `scripts/exploit.py`，并同步记录证据、限制和 README CVE 状态表。

设备工作区 `README.md` 维护 CVE 路线状态表，至少包含 `CVE`、`状态`、`说明` 三列。每条路线被放弃、取得重大突破或到达终态时更新一行：`已放弃` 不等同于 `不可达`，需说明原因、阻塞项和已保留证据；`重大突破` 包括单次 `uid=0` 等非终态进展；`提权成功`、`不可达` 为终态并附证据或产物链接。

项目使用根目录 `VERSION` 作为唯一版本源，采用 `MAJOR.MINOR.PATCH` 语义化版本，配合 `CHANGELOG.md`、README 当前版本行和 `docs/versioning.md`。初始版本为 `v0.1.0`；创建 Git tag 与 GitHub Release 是发布阶段单独执行的操作，不在普通提交或 CI 中自动执行。

项目原创内容采用官方 Hippocratic License 3.0 无 `CL`（Copyleft）模块文本，标识符为 `HL3-LAW-MEDIA-MIL-SV`；根 `LICENSE`、各技能目录内的 `LICENSE` 与 `NOTICE`、技能声明和校验常量保持一致。移除的是原 `CL`/第 8.3 节 Copyleft 模块及其条款；第 5 节对许可展示、修改说明和衍生作品再分发的要求继续保留。
