# PoC 与研究仓库索引

条目只保存链接和元数据。许可证未核实写明“待核实”，使用或分发前必须查看上游仓库的实际 LICENSE。不要把这里的仓库当成已审核代码；跨 CVE 框架见 [projects.md](projects.md)。

| CVE | 仓库 | 参考范围或作用 | 许可 | 参考状态 |
| --- | --- | --- | --- | --- |
| CVE-2026-43499 | [x-spy/CVE-2026-43499-popsicle](https://github.com/x-spy/CVE-2026-43499-popsicle) | Android 16 / 6.12.23 `popsicle` 的完整 LPE 参考 | 待核实 | 公开参考实现；与目标内核未必相同 |
| CVE-2026-43499 | [JoinChang/ghostlock-oneplus](https://github.com/JoinChang/ghostlock-oneplus) | GhostLock 工程与 compact waiter / OnePlus 参考 | 待核实 | 参考实现；需核对 4.14 适配 |
| CVE-2026-43499 | [NebuSec/CyberMeowfia](https://github.com/NebuSec/CyberMeowfia) | 公开研究/PoC 集合，含 43499/64560 相关研究 | Apache-2.0 | 研究参考 |
| CVE-2026-43499 | [yijiacloud/GhostLock-OPPO-PCKM00](https://github.com/yijiacloud/GhostLock-OPPO-PCKM00) | 4.14.180 OPPO 移植参考 | 待核实 | 参考实现 |
| CVE-2026-43049 | [JingMatrix/pixel-ksu-root](https://github.com/JingMatrix/pixel-ksu-root/tree/main/cves/cve-2026-43049-ffwheel) | FFWheel HID/uhid 路线，硬件验证参考 | Apache-2.0（README 声明 cves tree） | 公开实现；需核对目标内核 |
| CVE-2026-98260 | [zjns/CVE-2026-98260](https://github.com/zjns/CVE-2026-98260) | 多构建 profile、POSIX timer UAF 参考 | MIT | 公开仓库；作为 Nothing 6.6.127 参考来源之一 |
| CVE-2026-98260 | [woshigenm/CVE-2026-98260](https://github.com/woshigenm/CVE-2026-98260) | trigger、real-cred 零写和 fake cred/KSU 思路 | MIT（据上游 README） | 公开参考；使用前核对 |
| CVE-2026-98260 | [LSPosed/LSPrivilege `98260` 分支](https://github.com/LSPosed/LSPrivilege/tree/98260) | 公开 98260 实现分支与 profile/porting 入口 | Apache-2.0（该分支 LICENSE） | 公开实现入口；目标设备需核对适用范围 |
| CVE-2026-98260 | [Octobersama/Nothing3_6.6.127_Jailbreak](https://github.com/Octobersama/Nothing3_6.6.127_Jailbreak) | Nothing Phone (3) Android 17 / 6.6.127 的完整临时 root + KernelSU 参考与证据 | Apache-2.0 | 公开完整 Android 验证；仅限参考构建 |
| CVE-2026-145930 | [LSPosed/LSPrivilege](https://github.com/LSPosed/LSPrivilege) | DirtyWrap kTLS Android 后端、按 KMI/SUBLEVEL 的 profile 匹配 | GPL-3.0-or-later（`kernel/` 为 GPL-2.0-only） | 公开 Android 后端；已有设备跑通，目标仍核对前置条件 |
| CVE-2026-64560、CVE-2026-43049 等 | [JingMatrix/pixel-ksu-root](https://github.com/JingMatrix/pixel-ksu-root) | ZombieTick、FFWheel 及其他多 CVE 的 hunt/研究框架与设备 profile；完整清单见 projects.md | Apache-2.0（README 声明 cves tree） | 公开研究；不保证可移植 |
| CVE-2026-64560 | [NebuSec/CyberMeowfia](https://github.com/NebuSec/CyberMeowfia/tree/main/security-research/Ndays/Android-CVE-2026-64560) | Pixel 10 Pro / Android 17 / 6.6.118 的公开 Android Nday；README 记录 root shell 验证 | Apache-2.0 | 公开完整 Android 验证；仅限测试构建 |
| CVE-2026-43074 | [NebuSec/CyberMeowfia](https://github.com/NebuSec/CyberMeowfia/tree/main/security-research/Ndays/Android-CVE-2026-43074) | Pixel 10 Pro / Android 17 / 6.6.118 的公开 Android Nday；README 记录 root shell、成功率 >80% | Apache-2.0 | 公开完整 Android 验证；仅限测试构建 |
| CVE-2022-20421 | [0xkol/badspin](https://github.com/0xkol/badspin) | 公开 BadSpin 研究与利用参考 | 待核实 | Pixel 6 有 full root + SELinux bypass 记录；其他设备通常仅到内核 R/W |
| CVE-2020-0041 | [hiratazx/CVE-2020-0041](https://github.com/hiratazx/CVE-2020-0041) | 旧版 4.14.190 公开 LPE 参考 | 待核实 | 历史候选，可能已修复 |

## 使用规则

- 先确认目标 CVE、内核版本和参考仓库的目标范围是否匹配；不要把不同内核的常量或 exploit 直接套用。
- 记录上游仓库的提交号或版本；仅保存链接和元数据，不把源码或二进制加入本项目技能包。
- 许可证待核实的仓库，在分发或随包复制前先核实；本地隔离研究也不要把未审核代码直接执行。
- 参考仓库中的设备专用常量只能用于追踪该已适配项目，不能带入独立路线。
