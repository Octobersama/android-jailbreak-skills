# 跨 CVE 漏洞利用研究项目

这些项目覆盖多个 CVE、设备或 kernel profile，用于 `kernel-analysis` 的现存实现检查和 `cve-research` 的来源扩展。它们不是本项目审核过的 exploit 包；使用前仍要检查许可、来源、目标内核匹配和硬边界。

## JingMatrix/pixel-ksu-root

- **地址**：<https://github.com/JingMatrix/pixel-ksu-root>
- **范围和状态**：面向 stock、locked-bootloader Google Pixel 的主机侧 adb 工具；提供多个 CVE 的 recipe/hunt、目标头、resolver、runner 和安全回收逻辑。README 状态表区分硬件验证 root、候选、部分利用和已关闭。
- **已见 CVE 目录**：CVE-2026-43499、CVE-2026-43049、CVE-2026-93189、CVE-2026-46242、CVE-2026-56945、CVE-2026-56914、CVE-2026-64468、CVE-2026-64469、CVE-2026-64560、CVE-2026-49881、P0 465827985、CVE-2026-28594、CVE-2026-28662、CVE-2026-43284。
- **数据**：`data/vulns.json` 记录部分 CVE 的修复 commit、受测内核判定；`cves/README.md` 定义 baseline/candidate 的晋升门和共享基础设施；`runner/README.md` 说明状态与运行预算。
- **许可**：README 声明 `cves/` tree 及其继承部分为 Apache-2.0，保留 `NOTICE`；复用前核对仓库实际许可和具体目录。
- **用途**：参考它的多 CVE 组织方式、设备 profile、状态分级、panic 分析和 KernelSU handover；不要直接假设其 Pixel 偏移适用于其他设备。

## LSPosed/LSPrivilege

- **地址**：<https://github.com/LSPosed/LSPrivilege>
- **范围**：模块化 Android 内核提权应用；当前 README 列出 CVE-2026-43499（精确 `uname -r` profile）与 CVE-2026-145930 / DirtyWrap（实验性 clean-room backend）。
- **成熟度**：CVE-2026-43499 有明确的 supported devices 列表；DirtyWrap 明确标注未冷机验证，KMI/`SUBLEVEL` 范围匹配只是 probe candidate。
- **许可**：仓库代码 GPL-3.0-or-later，`kernel/` GPL-2.0-only（依据 README）；本项目只链接和总结，不复制其代码。
- **用途**：参考 profile 生成、OTA/boot 解析、设备适配矩阵、后续 root manager 交接；不要把 profile 输出当作设备可用性证明。

## NebuSec/CyberMeowfia

- **地址**：<https://github.com/NebuSec/CyberMeowfia>
- **范围**：Apache-2.0 公开 PoC/exploit 集合；含 Android/Linux 的 CVE-2026-43499、Android Ndays 的 CVE-2026-64560、CVE-2026-43074，以及多个 Linux kernelCTF/发行版 LPE 研究。
- **用途**：查找公开原始 exploit、内核漏洞研究思路和跨平台技术；Android 目标仍需重新核对设备配置和补丁。

## BuSung-dev/Root-My-Galaxy-Payloads

- **地址**：<https://github.com/BuSung-dev/Root-My-Galaxy-Payloads>
- **范围**：Samsung Galaxy 设备的 CVE-2026-43499 payload、profile 和 KernelSU late-load 工件；README 列出 device-tested 内核与型号（如 5.10.237、5.15.189、6.1.145、6.1.157、6.6.46、6.6.98、6.6.102 等不同构建）。
- **许可**：Apache-2.0。
- **用途**：设备适配矩阵及“既有适配项目”参考；仅限对应设备/构建，不能直接把 Samsung 偏移用于其他品牌。

## Google KernelCTF / security-research

- **地址**：<https://google.github.io/security-research/kernelctf/>、<https://github.com/google/security-research>
- **范围**：Linux kernelCTF 漏洞利用研究、披露和源码；不是 Android 专用，target kernel、配置、mitigations 和可达性与 Android 不同。
- **用途**：补充 Linux 内核 LPE 方法、patch 分析、exploit 结构研究；不能自动列为 Android 候选，需先在 Android 内核源码上核实。
