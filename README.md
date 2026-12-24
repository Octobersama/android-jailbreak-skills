<div align="center">
  <img src="assets/logo.png" width="250" height="250" alt="Android Jailbreak Skills logo" />

# Android Jailbreak Skills

[![GitHub Repo stars](https://img.shields.io/github/stars/Octobersama/android-jailbreak-skills?style=flat&logo=github&label=Stars&color=%23ffd548)](https://github.com/Octobersama/android-jailbreak-skills)
[![GitHub Release](https://img.shields.io/github/v/release/Octobersama/android-jailbreak-skills?display_name=tag&style=flat&logo=github&label=Releases)](https://github.com/Octobersama/android-jailbreak-skills/releases)
[![GitHub License](https://img.shields.io/badge/License-HL3--LAW--MEDIA--MIL--SV-143A81?style=flat)](https://github.com/Octobersama/android-jailbreak-skills/blob/main/LICENSE)
</div>

面向 Android 任务的 Agent Skills 研究、开发与分发仓库。仓库只提供一个可安装的顶层技能 `android-jailbreak`，其只读知识资源以普通 Markdown 文档随技能目录一起分发，由主工作流按当前阶段渐进式读取。本仓库聚焦 Android 临时 root 研究与测试工作流，不是一键 root 工具、通用漏洞利用包或已审核的 PoC 分发仓；技能保存工作流程、核查规则和公开资料索引，不携带可执行利用代码或二进制。

## 技能与知识资源

仓库只对外提供一个可发现、可安装、可调用的技能：

| 技能 | 作用 |
| --- | --- |
| [`android-jailbreak`](skills/android-jailbreak/SKILL.md) | 主工作流与唯一入口：风险确认、状态机、设备画像、内核文件、GKI 分类、CVE 研究、反复测试和报告 |

以下只读知识包内置在 `skills/android-jailbreak/references/knowledge/` 下，随主技能目录一起分发，**不单独安装，也不注册为客户端独立技能**。各包入口是普通 Markdown 文档 `GUIDE.md`，不是 `SKILL.md`：

| 内置知识包 | 位置 | 入口与作用 |
| --- | --- | --- |
| `poc-library` | `skills/android-jailbreak/references/knowledge/poc-library/` | [`GUIDE.md`](skills/android-jailbreak/references/knowledge/poc-library/GUIDE.md)：公开 PoC/研究仓库链接、版本、许可和验证状态索引 |
| `cve-catalog` | `skills/android-jailbreak/references/knowledge/cve-catalog/` | [`GUIDE.md`](skills/android-jailbreak/references/knowledge/cve-catalog/GUIDE.md)：有来源的 CVE 种子目录及内置 CVE 知识包对应关系 |
| CVE 专用知识包（`cve-*`） | `skills/android-jailbreak/references/knowledge/cve-*/` | 按 CVE 编号维护的 `GUIDE.md`；覆盖目录中的一级、二级及 2026 年 CVE，由主工作流按 `cve-catalog` 匹配结果按需读取，不独立执行设备流程 |

## 环境要求

- 运行技能：需要支持 Agent Skills 的客户端或 Harness；客户端差异见[客户端适配与验收](docs/skill-clients.md)。
- 安装方式：推荐使用 [Skills CLI](https://github.com/vercel-labs/skills) 的 `npx skills` 安装 `android-jailbreak`（需要 Node.js 22.20+）；也可以遵循 Agent Skills 开放规范手动复制完整的 `skills/android-jailbreak/` 目录，或使用其他符合规范的安装器。不要单独安装任何内置知识包。
- 设备阶段：仅在用户授权后使用 ADB/Android SDK Platform-Tools、匹配内核源码或二进制和可恢复测试设备；安装软件或修改 `PATH` 前需取得用户允许。
- 仓库静态检查：Python 3.10+ 和标准库即可；检查不访问设备、不下载第三方程序、不执行漏洞利用代码。GitHub Actions 在 Python 3.10 和 3.13 上运行 `python scripts/check_repo.py` 和单元测试。

## 快速开始

### 安装 Skills

只安装 `android-jailbreak` 这一个技能。`poc-library`、`cve-catalog` 和所有内置 CVE 知识包都在它的 `references/knowledge/` 目录里，随技能目录一起分发，不需要也无法单独安装。

#### 使用 Agent（推荐）

把下面的提示词复制给自己的 Agent：

```text
请阅读 https://github.com/Octobersama/android-jailbreak-skills 相关文档，为当前 Agent 安装 android-jailbreak 这一个技能：优先使用 npx skills，或按 Agent Skills 开放规范完整复制 skills/android-jailbreak/ 目录；确认安装后的目录包含 SKILL.md、references/（含 references/knowledge/ 内的 poc-library、cve-catalog 及内置 CVE 知识包）、LICENSE 和 NOTICE。不要单独安装或复制 knowledge 下的包，也不要修改本仓库；本任务不调用 ADB 或执行任何设备操作。
```

#### 使用 Skills CLI

本仓库可被 [Skills CLI](https://github.com/vercel-labs/skills) 从 GitHub 直接发现，顶层技能目录 `skills/` 下只有 `android-jailbreak`：

```bash
# 查看仓库可发现的技能（只应列出 android-jailbreak）
npx skills add Octobersama/android-jailbreak-skills --list

# 安装唯一主技能，内部知识资源随整个目录一并安装
npx skills add Octobersama/android-jailbreak-skills --skill android-jailbreak
```

可按 [Skills CLI](https://github.com/vercel-labs/skills) 文档追加 `-g`（全局安装）、`-a <agent>`（指定客户端）或 `--copy`（复制代替链接）。安装时 CLI 会复制或链接整个 `android-jailbreak/` 目录，包括 `SKILL.md`、`references/`（含 `references/knowledge/`）、`LICENSE`、`NOTICE` 及各知识包自带的许可证文件。内部知识包使用 `GUIDE.md` 和普通 `references/` 文档，不是客户端可发现的独立技能。

#### 手动安装与其他安装方式

不使用 Skills CLI 时，可以按 [Agent Skills 开放规范](https://agentskills.io/specification.md) 手动安装，或使用其他符合规范的安装器：

1. 把整个 `skills/android-jailbreak/` 目录复制到当前客户端使用的技能目录，例如客户端要求的 `.agents/skills/android-jailbreak/` 或 `.claude/skills/android-jailbreak/`。不要只复制 `SKILL.md`，也不要拆出 `references/knowledge/` 下的包单独安装。
2. 保持相对目录结构不变，确认复制结果包含 `SKILL.md`、`LICENSE`、`NOTICE`、`references/` 及其 `references/knowledge/` 下所有 `GUIDE.md`、参考文件和每个知识包的 `LICENSE`/`NOTICE`。
3. 按[客户端适配与验收](docs/skill-clients.md)确认当前客户端能发现 `android-jailbreak`，且从其他工作目录运行时可读取技能内的相对路径资源。

内置知识包不能替代主工作流的状态管理、风险确认或设备测试授权；缺少主工作流安全参考或当前会话授权时只允许只读研究。

### 从 v0.1.x 迁移

v0.1.x 曾将 `cve-catalog`、`poc-library` 和 `cve-*` 作为独立顶层技能分发。升级时只需安装新的 `android-jailbreak`，然后按[旧版本迁移说明](docs/migration-v0.2.md)核实并清理此前由本仓库安装、残留在客户端技能目录中的旧辅助技能。不要按目录名通配删除其他项目、用户自定义技能或无法确认来源的文件。

### 使用

1. 开启设备的开发者模式和 USB 调试，并使用数据线连接手机；在弹出的 USB 调试授权窗口中允许调试（仅在信任当前电脑时勾选一律允许）。
2. 获取设备序列号：

   ```bash
   adb devices
   ```

   预期输出：

   ```text
   <序列号>        device
   ```

   复制输出的设备序列号。
3. 在 Agent 中调用 Skills（以 OMP 为例）：

   ```text
   /skill:android-jailbreak 目标设备为<序列号>
   ```

运行时只加载 `android-jailbreak` 一个技能。内置知识资源由主工作流按当前阶段按需读取：核对现成项目或 PoC 线索时读取 `references/knowledge/poc-library/GUIDE.md`；取得设备画像与内核事实后读取 `references/knowledge/cve-catalog/GUIDE.md` 筛选相关条目；只为短名单或重点候选读取对应的 `references/knowledge/cve-<编号>/GUIDE.md`。不在主技能启动时批量加载全部索引或知识包。

## 开发导航

| 要做的事 | 从这里开始 |
| --- | --- |
| 查看技能角色、资源路径、GitHub 分发与协作规则 | [技能源码与协作约定](skills/README.md) |
| 检查是否选对技能、走对分支、交付预期结果 | [评估约定](evals/README.md) |
| 查看 Android 提权工作流设计 | [工作流设计](docs/workflow-design.md) |
| 查看版本号、变更日志与发布约定 | [版本管理](docs/versioning.md) |
| 查阅开放规范、职责划分和设计依据 | [设计与评估建议](docs/skill-design.md) |
| 查看从 v0.1.x 升级的检查和清理步骤 | [旧版本迁移说明](docs/migration-v0.2.md) |
| 查看各 Agent Skills 客户端（OMP、Claude Code、Codex 等）的发现与调用差异 | [客户端适配与验收](docs/skill-clients.md) |
| 运行技能声明、链接、评估和已知凭据签名扫描 | `python3 scripts/check_repo.py` 和 `python3 -m unittest discover -s tests -v`；CI 配置见 [static-checks.yml](.github/workflows/static-checks.yml) |

## 免责声明

- 本项目仅供安全研究、技术学习及经合法授权的 Android 设备安全测试使用。使用者应确保对目标设备拥有合法的操作权限，并遵守适用的法律法规。
- 本项目涉及漏洞利用、权限提升及系统运行状态修改等高风险操作，可能导致设备异常、数据丢失、系统损坏、设备永久变砖或保修失效。请在使用前充分了解相关风险，并做好数据备份及设备恢复准备。
- 本项目按现状（AS IS）提供，不对其安全性、准确性、稳定性、适用性或操作结果作出任何明示或默示的保证。使用者应自行承担使用本项目所产生的风险及后果。在适用法律允许的最大范围内，项目作者、维护者及贡献者不承担因使用、误用或无法使用本项目而产生的任何责任。

本免责声明不影响项目许可证所授予的权利与规定的义务。

## 鸣谢

以下项目对本项目的技能规范、分发、许可、客户端适配和公开研究参考提供了帮助：

- [agentskills/agentskills](https://github.com/agentskills/agentskills)：Agent Skills 开放规范与校验参考。
- [vercel-labs/skills](https://github.com/vercel-labs/skills)：通过 GitHub 发现和安装技能的 CLI。
- [mattpocock/skills](https://github.com/mattpocock/skills)：工程技能配置模板与技能组织参考。
- [EthicalSource/hippocratic-license-3](https://github.com/EthicalSource/hippocratic-license-3)：Hippocratic License 3.0 文本与模块化许可证参考。
- [Google Material Symbols](https://github.com/google/material-design-icons)：README logo 中使用的 `adb`、`tag` 图标来源（Apache License 2.0）。
- [Android robot](https://creativecommons.org/licenses/by/3.0/)：README logo 中的 Android robot 图形源自 Google，按 CC BY 3.0 署名使用。
- [can1357/oh-my-pi](https://github.com/can1357/oh-my-pi)：OMP 技能发现与客户端行为参考。
- [JingMatrix/pixel-ksu-root](https://github.com/JingMatrix/pixel-ksu-root)：公开 Android 内核漏洞研究资料参考。
- [LINUX DO 社区](https://linux.do)：社区交流与项目推广。

## 许可

Copyright (C) 2026 OctoberSama

本项目的原创内容采用 [Hippocratic License 3.0（`HL3-LAW-MEDIA-MIL-SV`）](LICENSE)。该许可对使用主体和用途有限制，不符合 [OSI 的开源定义](https://opensource.org/osd)。使用、修改或分发前请阅读许可全文。

第三方内容适用各自的许可，详见[第三方许可声明](docs/third-party-notices.md)。
