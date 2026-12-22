# PoC 与研究仓库索引

条目只保存链接和元数据。许可证未核实写明“待核实”，使用或分发前必须查看上游仓库的实际 LICENSE。不要把这里的仓库当成已审核代码。

| CVE | 仓库 | 参考范围或作用 | 许可 | 参考状态 |
| --- | --- | --- | --- | --- |
| CVE-2026-43499 | [x-spy/CVE-2026-43499-popsicle](https://github.com/x-spy/CVE-2026-43499-popsicle) | Android 16 / 6.12.23 `popsicle` 的完整 LPE 参考 | 待核实 | 公开参考实现；与目标内核未必相同 |
| CVE-2026-43499 | [JoinChang/ghostlock-oneplus](https://github.com/JoinChang/ghostlock-oneplus) | GhostLock 工程与 compact waiter / OnePlus 参考 | 待核实 | 参考实现；需核对 4.14 适配 |
| CVE-2026-43499 | [NebuSec/CyberMeowfia](https://github.com/NebuSec/CyberMeowfia) | 公开研究/PoC 集合，含 43499/64560 相关研究 | 待核实 | 研究参考 |
| CVE-2026-43499 | [yijiacloud/GhostLock-OPPO-PCKM00](https://github.com/yijiacloud/GhostLock-OPPO-PCKM00) | 4.14.180 OPPO 移植参考 | 待核实 | 参考实现 |
| CVE-2026-98260 | [zjns/CVE-2026-98260](https://github.com/zjns/CVE-2026-98260) | 多构建 profile、POSIX timer UAF 参考 | MIT | 公开仓库；作为 Nothing 6.6.127 参考来源之一 |
| CVE-2026-98260 | [woshigenm/CVE-2026-98260](https://github.com/woshigenm/CVE-2026-98260) | trigger、real-cred 零写和 fake cred/KSU 思路 | MIT（据上游 README） | 公开参考；使用前核对 |
| CVE-2026-64560 | [NebuSec/CyberMeowfia](https://github.com/NebuSec/CyberMeowfia) | 公开研究集合中的 Android CVE-2026-64560 参考 | 待核实 | 目标设备受设备限制，未验证 |
| CVE-2026-64560、CVE-2026-43049 | [JingMatrix/pixel-ksu-root](https://github.com/JingMatrix/pixel-ksu-root) | ZombieTick / FFWheel 研究框架与设备 profile 参考 | 待核实 | 公开研究；不保证可移植 |
| CVE-2022-20421 | [0xkol/badspin](https://github.com/0xkol/badspin) | 早期 BadSpin 研究参考 | 待核实 | 参考设备研究尝试未成功 |
| CVE-2020-0041 | [hiratazx/CVE-2020-0041](https://github.com/hiratazx/CVE-2020-0041) | 旧版 4.14.190 公开 LPE 参考 | 待核实 | 历史候选，可能已修复 |

## 使用规则

- 先确认目标 CVE、内核版本和参考仓库的目标范围是否匹配；不要把不同内核的常量或 exploit 直接套用。
- 记录上游仓库的提交号或版本；仅保存链接和元数据，不把源码或二进制加入本项目技能包。
- 许可证待核实的仓库，在分发或随包复制前先核实；本地隔离研究也不要把未审核代码直接执行。
- 参考仓库中的设备专用常量只能用于追踪该已适配项目，不能带入独立路线。
