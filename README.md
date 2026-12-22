# Android Jailbreak Skills

面向 Android 任务的 Agent Skills 开发仓库。用户从主工作流入口描述目标，智能体按需加载知识辅助和 CVE 专用技能，并在设备工作区记录状态、证据和结果。

当前已提供以下技能：

| 技能 | 作用 |
| --- | --- |
| [`android-jailbreak`](skills/android-jailbreak/SKILL.md) | 主工作流：风险确认、状态机、设备画像、内核文件、GKI 分类、CVE 研究、反复测试和报告 |
| [`cve-catalog`](skills/cve-catalog/SKILL.md) | 按需辅助技能：有来源的 CVE 种子目录 |
| [`poc-library`](skills/poc-library/SKILL.md) | 按需辅助技能：公开 PoC/研究仓库链接、版本、许可和验证状态索引 |
| [`cve-2026-43499`](skills/cve-2026-43499/SKILL.md) | CVE-2026-43499（GhostLock）专用技能 |
| [`cve-2026-98260`](skills/cve-2026-98260/SKILL.md) | CVE-2026-98260（POSIX CPU timer UAF）专用技能 |

## 开发导航

| 要做的事 | 从这里开始 |
| --- | --- |
| 查看当前技能的协作约定与扩展方式 | [技能源码与协作约定](skills/README.md) |
| 检查是否选对技能、走对分支、交付预期结果 | [评估约定](evals/README.md) |
| 查看 Android 提权工作流设计 | [工作流设计](docs/workflow-design.md) |
| 查阅开放规范、职责划分和设计依据 | [设计与评估建议](docs/skill-design.md) |
| 查看各 Agent Skills 客户端（OMP、Claude Code、Codex 等）的发现与调用差异 | [客户端适配与验收](docs/skill-clients.md) |

## 许可

Copyright (C) 2026 OctoberSama

本项目的原创内容采用 [Hippocratic License 3.0（`HL3-CL-LAW-MEDIA-MIL-SV`）](LICENSE)。该许可对使用主体和用途有限制，不符合 [OSI 的开源定义](https://opensource.org/osd)。使用、修改或分发前请阅读许可全文。

第三方内容适用各自的许可，详见[第三方许可声明](docs/third-party-notices.md)。
