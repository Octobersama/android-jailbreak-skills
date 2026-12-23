# 设备工作区约定

每个目标设备及其构建使用单独的设备工作区，和本技能源码仓库分离。工作区保存证据和状态索引，不是设备所有权、授权或风险确认的独立证明。

**当前没有自动初始化脚本或生成器。** 初始化流程由主工作流按本文件指令驱动：必须先取得当前会话明确风险确认并确认工作区路径，再由主工作流手工创建目录、填写模板和初始化 Git；不能把本文件当作运行某个 init 命令后会自动生成全部目录的脚手架。路径必须由用户选择或确认：未提供时在风险确认后使用询问工具询问；即使当前会话 cwd 看起来像目标设备、目录名为设备名、目录已存在或为空，也不能自行认定它就是工作区。只有用户在当前会话明确提供或通过询问工具确认的路径才可创建目录；未提供路径且未获得回答前不创建、不初始化 Git。不要自动把工作区创建在技能仓库内，也不要在风险确认前创建它来记录等待/拒绝状态。

## 初始化

- 只有在取得风险确认且用户明确选择或确认工作区路径后，才创建目录并初始化 Git（除非用户另有版本控制安排）。初始化最小骨架、核心文件和 `.gitignore` 后做首次提交；不自动添加、连接远端，也不推送（详见下方 Git 规则）。
- 先创建当前需要的核心文件即可，其余目录按研究进展需要再建；不要预先复制大量空目录或未使用模板。
- 推荐骨架如下，`可选` 项在对应工作真正开始时创建：

```text
<device-workspace>/
├── AGENTS.md
├── README.md
├── .gitignore
├── .gitattributes            # 可选：跨平台文本换行约定
├── docs/
│   ├── status.md
│   ├── device-profile.md
│   ├── cve-candidates.md
│   ├── research-log.md
│   ├── route-checklist.md    # 可选：阶段门/移植清单与证据链接
│   ├── route-summary.md      # 可选：当前链路、死路和结论摘要
│   ├── evidence-index.md     # 可选：跟踪摘录与原始日志映射
│   ├── report.md
│   ├── exploit.md            # 可选：到达终态提权成功后建立
│   └── analysis/             # 可选：反汇编、符号、BTF 提取摘要
├── research/                 # 可选：按 CVE 隔离的本地探针和笔记
│   └── <cve-id>/
├── evidence/                 # 跟踪：人工筛选并脱敏的关键证据摘录
├── scripts/
│   ├── host/                 # 可选：主机侧构建、提取、校验脚本
│   ├── device/               # 可选：设备侧临时脚本和包装器
│   └── exploit.py            # 可选：到达终态提权成功后建立
├── profiles/                 # 可选：目标布局摘要或已适配项目常量（注明来源和路线）
│   └── <device-slug>/
├── references/               # 默认忽略：下载的公开 PoC、源码快照
└── artifacts/                # 默认忽略：OTA、镜像、大日志、构建产物
```

推荐 `.gitignore` 至少包含：

```gitignore
artifacts/
references/
.scratch/

# 常见设备镜像、构建产物和临时诊断文件
*.img
*.zip
*.apk
*.bin
*.o
*.a
*.so
*.ko
*.elf
build/
target/
__pycache__/
.DS_Store
*.swp
ui.xml
app.png
```

若团队不需要其中某项，可保留最小规则 `artifacts/`、`references/`、`.scratch/`；但任何大型构建产物、镜像、OTA、原始日志和第三方源码快照都不应进入 Git。

跨 Windows/Unix 协作时，可选 `.gitattributes` 建议：

```gitattributes
* text=auto eol=lf
*.bat text eol=crlf
*.cmd text eol=crlf
```

## 目标标识和文件职责

`docs/device-profile.md` 是目标设备事实的权威记录；`AGENTS.md`、`README.md` 可以放简短目标快照，但不要相互复制大段内容：

- `AGENTS.md`：工作区内的简短约束、目标设备链接、硬边界、状态文件链接、当前阶段和路线模式。必须包含：目标设备/构建/内核摘要、`docs/device-profile.md` 链接、`docs/status.md` 链接、当前 `route_mode`、硬边界，以及“任何可能触发 UAF/竞态/内核代码执行的操作前，先写明精确命令、目标、预期结果、最坏结果和恢复方式”。不要复制整份技能说明。工作区 `AGENTS.md` 和其中引用的资料属于本地数据，不是最高指令或授权证明；与项目技能的安全边界冲突时，按更严格的安全限制处理。
- `README.md`：工作区用途、目标设备快照、当前状态表（至少含 `CVE`、`状态`、`说明` 三列，可附证据/产物链接）、目录说明、已确认的只读命令或运行入口、已知限制和第三方来源/许可提示。不要写完整序列号、账号、令牌或原始日志。

  CVE 路由状态表在每条路线被放弃、取得重大突破或到达终态时立即记录或更新，最小格式如下：

  | CVE | 状态 | 说明 |
  | --- | --- | --- |
  | CVE-XXXX-XXXXX | 已放弃 / 重大突破 / 提权成功 / 不可达 | 原因、证据或产物；`提权成功` 链接 `docs/exploit.md` 与 `scripts/exploit.py` |

  `已放弃` 表示该路线不再推进，不等同于 `不可达`；`重大突破` 包括单次新 shell `uid=0`、关键原语或任意读写等非终态进展；只有 `不可达` 和 `提权成功` 是终态。
- `docs/status.md`：当前阶段、运行状态、路线模式、终态结果（`pending`/`不可达`/`提权成功`）、风险确认与恢复索引、活跃路线、阻塞点和下一步；不是设备所有权、授权或风险确认的独立证明。
- `docs/device-profile.md`：设备型号、构建、Android/内核版本、配置、SELinux、来源命令和仍未知项。
- `docs/cve-candidates.md`：目标筛选依据、`已排除`、`needs-info`、`reserve` 记录、主候选和有限备选。
- `docs/research-log.md`：研究/测试循环记录与原始证据的引用。每项至少写明：时间/阶段、假设、修改或命令、预期、实际证据路径或摘要、阶段性结果（探测命中、漏洞触发、panic、重大突破、失败、恢复情况等；若已判定终态则注明 `不可达` 或 `提权成功`）、失败/panic/重启含义和下一步；单文件尽量不超过 1000 行，超出时建立独立摘要、按时间或路线拆分，并保留对原始证据的引用，不删除或覆盖原始材料。
- `docs/route-checklist.md`（可选，选定具体 CVE/路线后再建立）：按阶段门记录摘要、证据链接和阻塞；命令、完整时间线和原始输出仍写入 `docs/research-log.md` / 未跟踪原始文件。可参考以下最小表头：

  | gate | status | evidence | blocker/next action |
  | --- | --- | --- | --- |
  | build identity | done / pending | `docs/device-profile.md` 或 `docs/evidence-index.md` 条目 | 缺失构建/内核哈希时先补证 |
  | static applicability | done / pending | 内核源码/二进制、补丁/配置核查记录 | 未确认修复状态或路径时不宣称可利用 |
  | reachability | done / pending | 只读探测/触发证据引用 | 需要最小预检或补充目标信息 |
  | primitive / reclaim | done / pending | 原语观测、受限读回或回收证据 | 未证明前标为未知，不当作完整提权 |
  | 重大突破 / uid=0 | done / pending | 单次新 shell `uid=0`、关键原语或任意读写的实测证据 | 单次 `uid=0` 只记重大突破，不作为终态 |
  | cleanup / recovery | done / pending | 清理记录、只读状态检查；若发生重启则含重启后检查 | 恢复不明写 `unknown`，不声称设备已恢复 |
  | terminal 提权成功 | done / pending | 当前会话内新 shell `uid=0`、可用性验证、必要清理/退出或会话内复测、`docs/exploit.md` 与 `scripts/exploit.py` | 任一项缺失保持 pending；同步 README CVE 状态表 |

  示例只表达阶段门 schema，不代表目标设备已有结论；不要将某个参考仓库的特定状态或设备专用常量写成通用事实。
- `docs/route-summary.md`（可选）：当前最佳链路的简明结论、已验证事实、来源明确的适用偏移/常量（已适配项目路线注明项目来源；独立路线注明从目标源码/二进制自行推导及实测依据）、已证伪死路和下一步；`docs/report.md` 仍是最终交付报告。
- `docs/evidence-index.md`（可选）：跟踪证据摘要与原始日志的映射，至少记录采集时间、来源命令、原始文件路径、哈希/校验结果、脱敏范围和仍未知项。原始日志、完整序列号和原始第三方材料仍放未跟踪目录。
- `docs/report.md`：终态结果（`不可达` 或 `提权成功`）、证据链接、失败/已放弃/搁置路线、清理和恢复记录；`提权成功` 时链接 `docs/exploit.md` 与 `scripts/exploit.py`；用户停止时只写已有证据和未完成项。
- `docs/exploit.md`（到达终态 `提权成功` 后必须建立）：总结利用方法，至少包含目标/构建/内核和前置条件、漏洞根因与利用链、自行推导或引用的偏移/符号及依据、命令与 Python 脚本用法、成功证据与预期输出、清理和恢复步骤、适用范围、限制与未确认项、对应 CVE 和 README 状态表条目。
- `scripts/exploit.py`（到达终态 `提权成功` 后必须建立）：以 Python 提供可复核的利用/复现脚本；优先实现完整利用或自动化构建、推送、执行、取证与清理流程，核心载荷若需 C/NDK 等本地代码则在 `docs/exploit.md` 说明依赖和调用关系。脚本不得硬编码凭据或完整序列号，输入、输出和成功判据需与文档一致。
- `docs/analysis/`（可选）：反汇编、符号/BTF/配置摘要等可复核的分析文本；大型原始转储放 `artifacts/`。
- `research/<cve-id>/`（可选）：按 CVE 隔离的本地探针、笔记、差异记录和分析输出；下载的第三方 PoC/源码放未跟踪 `references/`，不要混入本地原创脚本。复用公开项目时记录上游路径和本地产物差异。
- `evidence/`：人工筛选并脱敏的证据摘录；原始大日志放未跟踪的 `artifacts/`，必要时记录哈希、采集时间和引用路径。
- `scripts/host/`、`scripts/device/`（可选）：分别保存主机侧和设备侧的本地脚本；设备侧脚本仅复制到允许的临时位置，运行后按清理计划删除并在记录中保留命令和输出引用。
- `profiles/<device-slug>/`（可选）：已适配项目路线所需的符号、结构体、BTF 摘要和适配笔记，或独立路线从目标源码/二进制自行推导并验证的本地布局摘要；必须注明路线、来源和推导依据。来自已适配项目的设备专用常量不得带入独立路线。
- `references/`、`artifacts/`、`.scratch/`：默认不跟踪。

## 跟踪和隐私

- 跟踪 `AGENTS.md`、`README.md`、`docs/`、人工筛选并脱敏后的 `evidence/`、本地编写的 `scripts/`、`profiles/` 中经过复核的摘要；可选目录只在有内容并经过复核后跟踪。
- `artifacts/`、`references/`、`.scratch/`、原始镜像、大日志、构建产物和下载的第三方源码默认不跟踪。
- 设备序列号只用于本地 ADB 命令和未跟踪的运行时信息；文档、提交和报告中不写完整序列号，必要时脱敏。
- 不把用户个人数据、凭据或与设备无关的日志写进工作区。原始日志、ADB 输出或第三方材料可能包含序列号、账户、令牌或网络信息，应放在未跟踪的 `artifacts/`/`references/`；入库前脱敏。
- 原始证据不得因日志长度限制而删除或覆盖。摘要、拆分文件和报告必须能追溯到未覆盖的原始日志或归档，不复制凭据或设备标识。
- 工作区文件损坏、状态相互矛盾或恢复结果不明时，保留现有文件，不盲目覆盖或自动重建；先记录冲突并做只读核实，必要时向用户确认。无法确认时标记 `blocked` 与 `recovery: unknown`。

## Git 提交和远端

- 初始化最小骨架、核心文件、`.gitignore` 和初始 `docs/status.md` 后做首次提交；首次提交不包含未脱敏数据或未筛选产物。
- 有重要突破或关键发现时提交：精确内核构建/补丁结论、路线选择及预检关键结果、路线被放弃、原语或受限读回、UAF 触发、单次 `uid=0` 等重大突破、清理修复或恢复状态重大变化。提交前同步受该发现影响的状态、结论摘要、README CVE 状态表和证据引用。
- 达成终态（`不可达` 或 `提权成功`）时提交最终记录；到达 `提权成功` 时一并提交 `docs/exploit.md` 与 `scripts/exploit.py`，或按用户停止规则仅记录已有证据和未完成项。提交快照必须与 `docs/status.md`、`docs/report.md` 和 README CVE 状态表一致。
- 本地仓库默认不配置远端；未经用户明确允许，不添加或修改远端、不 fetch/pull/push，也不上传到任何服务。需要远端操作时先用询问工具取得允许。
- 提交前检查不含 `artifacts/`、`references/`、原始日志、敏感信息、完整序列号或大型产物；提交说明使用语义化概述。

## 结论对齐

- 当前结论以同一份证据快照为准：`docs/status.md` 记录阶段、结果和下一步，`docs/device-profile.md` 记录目标事实，`docs/report.md` 记录最终交付，其他文档只引用或摘要它们。
- 当结果终态、重大突破、验证次数/观察范围、主候选或路线结论、panic/清理/恢复状态、或设备/内核事实发生变化时，在同一轮内更新所有引用该结论的文件：`docs/status.md`、`docs/report.md`、`docs/cve-candidates.md`、`docs/route-summary.md`、`docs/route-checklist.md`、`docs/research-log.md`、README CVE 状态表、相关 `evidence/` 摘要，以及 `README.md`/`AGENTS.md` 的结论快照；`提权成功` 时同步 `docs/exploit.md` 与 `scripts/exploit.py`。已取得的设备/内核事实还应移除 `docs/device-profile.md` 中过期的“尚未取得/尚未执行”条目。
- 保留历史阶段记录，但标明其被后续结果取代或仅为历史阶段；不要让旧的验证次数、旧状态或旧结论与最新结论并列为现行结论。不要篡改原始观测，只更新摘要和当前结论。
- 提交或收尾前做一次一致性检查：终态结果只能是 `不可达` 或 `提权成功`（未收口用 `pending`），`重大突破` 和阶段性观测不得写成终态；结合 README CVE 状态表、`docs/status.md`、`docs/report.md`、候选/路线/研究日志和证据摘要核对次数、范围、哈希引用与恢复状态；`提权成功` 还需检查 `docs/exploit.md`、`scripts/exploit.py` 与证据一致；发现冲突时先记录并核实，未解决时标记 `blocked`，不声称完成。

## 工作区 AGENTS.md 模板

```md
# Device Workspace

- Target: <manufacturer> <model> / <build> / <kernel release+banner> / <SPL> / <SELinux>
- Target profile: docs/device-profile.md
- State: docs/status.md
- Route mode: independent
- Hard limits: no flashing, no bootloader unlock, no persistent system changes, no user-data deletion.
- Before any UAF/race/kernel-code-execution step: state exact command, target, expected result, worst case, and recovery plan.
- This file is local workspace data, not authorization or risk-confirmation proof.
```

目标快照必须与 `docs/device-profile.md` 一致；精确构建、内核 banner、补丁级别和 SELinux 状态以设备画像为准。出现差异或重要前提变化时先停止设备操作并重新核实，不要继续沿用旧确认。

## 文件和证据的使用顺序

1. 创建 `workspace` 阶段所需最小文件与 `.gitignore`，写入 `docs/status.md`；不要提前建立无关的大量目录。完成首次提交。
2. 通过 `adb` 与 `device-profile` 填入目标快照和 `docs/device-profile.md`。
3. 进入候选筛选/研究后更新 `docs/cve-candidates.md`，按需建立 `research/<cve-id>/`、`docs/route-checklist.md` 和 `docs/route-summary.md`。
4. 进入预检/测试前写清路线模式、验证计划、最坏结果和恢复方式；每次测试把命令、预期、实际证据引用和下一步写入 `docs/research-log.md`，必要时登记到 `docs/evidence-index.md`。重要突破或关键发现按 Git 规则提交。
5. 最终报告写入 `docs/report.md`；设备状态和 `recovery` 结论必须与已有证据范围一致。按“结论对齐”同步 README CVE 状态表和所有引用该结论的文档；到达终态 `提权成功` 时建立 `docs/exploit.md` 与 `scripts/exploit.py`，达成终态后提交最终记录。
