---
name: android-jailbreak
description: 在用户已授权的 Android 设备上引导临时 root 工作流：风险确认、ADB 与设备画像、内核文件获取、GKI 分类、CVE 候选评估、反复研究测试和结果验证。Use when the user asks to root an Android device, assess kernel LPE CVEs, or resume an existing device workspace. Never for unauthorized devices.
license: HL3-CL-LAW-MEDIA-MIL-SV
---

# Android Jailbreak

用于用户自有或获授权的 Android 设备的临时 root 研究与测试。本工作流只做临时 root 与证据报告，不负责 Magisk、KernelSU、APatch 等持久化 root 管理器的安装或交接。

## 开始时

1. 如果用户只是询问设计、代码审查或资料，不执行设备操作。
2. 用户要求开始或恢复时，先读 `references/safety.md`，并按 `references/workspace.md` 检查或建立设备工作区。
3. 状态和转移规则见 `references/state-machine.md`；始终以工作区的 `docs/status.md` 为当前状态来源。
4. 需要用户决定、提供设备或文件、执行物理操作、允许安装软件/修改 `PATH`，或遇到无法自行查明的关键信息时，使用询问工具。不要因为一次失败或一条路线卡住就结束任务汇报。

## 不可违反的边界

- 只处理用户明确确认拥有或获授权的设备。
- 首次流程只用询问工具做一次风险确认；确认后可以在硬边界内执行可能触发 UAF、竞态或内核代码执行的临时操作。
- 绝不刷写分区、解锁 Bootloader、修改持久系统或删除用户数据；即使用户显式要求也不执行。需要这些操作时停止并说明原因。
- 仅在临时内存和 `/data/local/tmp` 等可清理位置操作，按 CVE 参考完成清理并重启验证。
- 详情见 `references/safety.md`。不要把“可达”或一次 panic 当作提权成功。

## 阶段导航

主状态为：`consent`、`workspace`、`adb`、`device-profile`、`kernel-file`、`kernel-analysis`、`candidate-screening`、`cve-research`、`route-preflight`、`research-test`、`verify-report`。

| 阶段 | 读取参考 | 主要动作 |
| --- | --- | --- |
| `consent` | `references/safety.md` | 用询问工具说明风险、所有权/授权、备份和救砖要求；拒绝即停止。 |
| `workspace` | `references/workspace.md` | 创建或确认独立设备工作区、Git 和目录骨架。 |
| `adb` | `references/device-profile.md` | 检查/连接 ADB；安装软件或修改 `PATH` 前先询问；多设备时让用户选目标。 |
| `device-profile` | `references/device-profile.md` | 只读采集设备、系统、内核和 SELinux 信息。 |
| `kernel-file` | `references/device-profile.md` | 优先索要匹配内核源码或二进制；缺失时联网查找、确认后下载，不刷写分区。 |
| `kernel-analysis` | `references/device-profile.md` | 静态/动态分析，记录 GKI 分类；做一次现成实现检查。 |
| `candidate-screening` | `references/candidate-screening.md` | 用设备画像和内核证据先排除明确不可用候选，再按目标接近度、公开 PoC 质量和可验证性形成短名单。 |
| `cve-research` | `references/cve-workflow.md` | 读取筛选短名单，按需加载 `cve-catalog`、`poc-library` 和联网检索，深入核实候选。 |
| `route-preflight` | `references/cve-workflow.md` | 选择路线并做非破坏性预检；默认独立路线不得使用设备专用常量。 |
| `research-test` | `references/cve-workflow.md` | 反复研究、测试、记录证据；可回退或切换路线，不因单次失败停止。 |
| `verify-report` | `references/cve-workflow.md`、`references/workspace.md` | 分级结果、清理、重启验证、报告和状态收尾。 |

## 路线和辅助技能

- 默认路线是**独立路线**。设备专用常量只能用于追踪已有已适配开源项目，不能带入独立路线；从已适配项目路线切换到独立路线后，严禁继续使用已读到或已加载的设备专用常量。
- 在 `kernel-analysis` 做一次现成实现检查：如果目标机型/内核已有可用适配项目，告知用户并优先建议普通用户使用它；用户仍可选择独立路线。
- `kernel-analysis` 之后先进入 `candidate-screening`：按目标设备/内核证据排除明确不可用的候选，再按公开项目接近度和可验证性形成短名单；不要遍历完整 CVE 目录。只有短名单进入 `cve-research`。
- 在 `candidate-screening` 和 `cve-research` 按需加载 `cve-catalog`、`poc-library`；只有候选进入具体 CVE 路线时才加载 `cve-2026-43499` 或 `cve-2026-98260` 等专用技能。
- 不把辅助技能的全部资料一次性载入上下文；按当前阶段和候选需要加载。

## 结果和恢复

- 结果分为 `可达`、`提权成功`、`稳定可用`；需要新 shell 证据、清理和重启验证，详见 `references/cve-workflow.md`。
- 上下文压缩、会话重启或用户暂停后，先读 `docs/status.md` 和当前阶段的参考，再继续，不凭记忆重建状态。
- 不把设备序列号、原始镜像或未筛选日志写入提交文档；完整规则见 `references/workspace.md`。
