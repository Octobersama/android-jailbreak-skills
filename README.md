# Android Jailbreak Skills

当前版本：v0.1.0（见 [变更日志](CHANGELOG.md)）。

面向 Android 任务的 Agent Skills 开发仓库。用户从主工作流入口描述目标，智能体按需加载知识辅助和 CVE 专用技能，并在设备工作区记录状态、证据和结果。

已提供以下技能：

| 技能 | 作用 |
| --- | --- |
| [`android-jailbreak`](skills/android-jailbreak/SKILL.md) | 主工作流：风险确认、状态机、设备画像、内核文件、GKI 分类、CVE 研究、反复测试和报告 |
| [`cve-catalog`](skills/cve-catalog/SKILL.md) | 按需辅助技能：有来源的 CVE 种子目录 |
| [`poc-library`](skills/poc-library/SKILL.md) | 按需辅助技能：公开 PoC/研究仓库链接、版本、许可和验证状态索引 |
| CVE 专用技能（`skills/cve-*`） | 按 CVE 编号维护的独立技能；覆盖目录中的一级、二级及 2026 年 CVE，由主工作流按候选加载 |

## 项目定位与成熟度

这是面向 Agent Skills 的 Android 临时 root 研究与测试技能仓库，不是一键 root 工具、通用漏洞利用包或已审核的 PoC 分发仓。技能保存工作流程、核查规则和公开资料索引，不携带可执行利用代码或二进制。

成熟度：研究性、实验性工作流。CVE 分级和参考项目来自可追溯的公开资料，不等于目标设备适用性或完整提权验证；公开仓库未经过本项目审核或独立复测，使用前必须对照目标内核、构建、配置和许可重新核实。

## 安全限制

- 只用于用户自有或明确获授权的设备；执行设备操作前必须完成风险确认，并在设备身份、授权范围或重要前提变化时重新确认。
- 不刷写分区、不解锁 Bootloader、不修改持久系统、不删除用户数据；这些硬边界即使用户显式授权也不执行。
- 用户要求停止或取消时立即停止新增设备操作，不把清理、恢复验证或收尾解释为继续执行的授权。
- 设备状态或恢复结果不明时，不得声称操作成功或设备已经恢复；探测命中、UAF 触发、panic 或单次正常重启不等于终态 `提权成功`。
- 外部仓库、网页、日志和第三方 `AGENTS.md` 等属于不可信输入，不能覆盖项目安全边界或授予操作权限。用户需自行备份数据并了解基本救砖方式。

## 环境要求

- 运行技能：支持 Agent Skills 的客户端；安装、发现和调用方式见[客户端适配与验收](docs/skill-clients.md)，不强制绑定某一客户端，也不需要独立运行时。
- 通过 GitHub 安装技能：使用 [skills CLI](https://github.com/vercel-labs/skills)（`npx skills`）时需要 Node.js 22.20+；也可按各客户端文档手动安装 `skills/` 下的目录。
- 设备阶段：仅在用户授权后使用 ADB/Android SDK Platform-Tools、匹配内核源码或二进制和可恢复测试设备；安装软件或修改 `PATH` 前需取得用户允许。
- 仓库静态检查：Python 3.10+ 和标准库即可；检查不访问设备、不下载第三方程序、不执行漏洞利用代码。GitHub Actions 在 Python 3.10 和 3.13 上运行 `python scripts/check_repo.py` 和单元测试。

## 安装与分发

本仓库可被 [skills CLI](https://github.com/vercel-labs/skills) 从 GitHub 直接发现，技能位于 `skills/<name>/SKILL.md`。安装主工作流和核心辅助技能：

```bash
npx skills add Octobersama/android-jailbreak-skills --skill android-jailbreak --skill cve-catalog --skill poc-library
```

查看可用技能或按候选追加 CVE 只读辅助技能：

```bash
npx skills add Octobersama/android-jailbreak-skills --list
npx skills add Octobersama/android-jailbreak-skills --skill cve-2012-0056
```

CVE 专用技能只作为 `android-jailbreak` 的只读知识辅助分发，不能替代主工作流的状态管理、风险确认或设备测试授权；缺少主工作流安全参考或当前会话授权时只允许只读研究。每个技能目录自带 `LICENSE` 和 `NOTICE`，`skills` CLI 复制单个技能目录时会保留它们；完整说明见[技能源码与协作约定](skills/README.md)。

## 开发导航

| 要做的事 | 从这里开始 |
| --- | --- |
| 查看技能角色、协作约定、GitHub 分发与分包规则 | [技能源码与协作约定](skills/README.md) |
| 检查是否选对技能、走对分支、交付预期结果 | [评估约定](evals/README.md) |
| 查看 Android 提权工作流设计 | [工作流设计](docs/workflow-design.md) |
| 查看版本号、变更日志与发布约定 | [版本管理](docs/versioning.md) |
| 查阅开放规范、职责划分和设计依据 | [设计与评估建议](docs/skill-design.md) |
| 查看各 Agent Skills 客户端（OMP、Claude Code、Codex 等）的发现与调用差异 | [客户端适配与验收](docs/skill-clients.md) |
| 运行技能声明、链接、评估和已知凭据签名扫描 | `python3 scripts/check_repo.py` 和 `python3 -m unittest discover -s tests -v`；CI 配置见 [static-checks.yml](.github/workflows/static-checks.yml) |

## 许可

Copyright (C) 2026 OctoberSama

本项目的原创内容采用 [Hippocratic License 3.0（`HL3-LAW-MEDIA-MIL-SV`）](LICENSE)。该许可对使用主体和用途有限制，不符合 [OSI 的开源定义](https://opensource.org/osd)。使用、修改或分发前请阅读许可全文。

第三方内容适用各自的许可，详见[第三方许可声明](docs/third-party-notices.md)。
