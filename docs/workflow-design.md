# Android Jailbreak 工作流设计

这是 `android-jailbreak` 主工作流及其内置知识资源的设计基线。术语见[领域术语表](../GLOSSARY.md)，关键决策见[架构决策记录](adr/)。

## 规范权威来源

以下文件是现行规则的权威来源；其他文档只做摘要或导航，ADR 只保存架构决策与历史背景，不作为现行规则的重复副本。发生冲突时采用更严格的安全限制：

| 规则范围 | 权威来源 |
| --- | --- |
| 领域术语、角色边界和结果分级 | `GLOSSARY.md` |
| 主入口、用户触发范围、启动与恢复、总体工作流 | `skills/android-jailbreak/SKILL.md` |
| 风险确认、硬边界、不可信输入、用户停止和恢复结果 | `skills/android-jailbreak/references/safety.md` |
| 状态字段、主阶段、运行状态和跨会话处理 | `skills/android-jailbreak/references/state-machine.md` |
| 设备工作区、证据、隐私和损坏处理 | `skills/android-jailbreak/references/workspace.md` |
| 设备画像、内核文件与 GKI 分类 | `skills/android-jailbreak/references/device-profile.md` |
| 候选筛选、路线、验证和报告循环 | `skills/android-jailbreak/references/candidate-screening.md`、`cve-workflow.md` |
| 技能角色、编排、资源路径、GitHub 分发与分包约定 | `skills/README.md` |
| 开放规范、设计依据、评估建议与外部参考 | `docs/skill-design.md` |
| 评估约定和用例 | `evals/README.md`、`evals/android-jailbreak/README.md` |
| 项目许可与第三方授权 | `LICENSE`、`docs/third-party-notices.md` |
| 项目版本与变更日志 | `VERSION`、`CHANGELOG.md`、`docs/versioning.md` |
| 架构决策与历史背景 | `docs/adr/`（历史依据；与现行规则冲突时以专门规则文档为准） |
| 审查与来源核验历史 | `docs/audits/`（历史记录，不替代现行规则） |

## 组件组成

| 组件 | 职责 |
| --- | --- |
| `android-jailbreak` | 用户入口主工作流与唯一顶层可安装技能，负责确认风险、推进状态机、按阶段读取内置知识资源和验收结果。 |
| `poc-library`（`references/knowledge/poc-library/GUIDE.md`） | 内置只读知识包，提供公开 PoC 项目仓库链接、版本、许可和验证状态索引。 |
| `cve-catalog`（`references/knowledge/cve-catalog/GUIDE.md`） | 内置只读知识包，提供有来源的 CVE 目录、适用条件线索及对应内置 CVE 知识包目录名。 |
| CVE 知识包（`references/knowledge/cve-*/GUIDE.md`） | 随主技能内置分发的只读知识包；提供机制、公开证据与限制、适用性核查依据和公开项目线索，不写工作区状态、不决定路线或验收，不携带可执行利用代码。 |

所有内置知识包都位于 `skills/android-jailbreak/references/knowledge/` 下并随主技能整目录分发；入口是普通 Markdown `GUIDE.md`，不包含 `SKILL.md`，不作为客户端顶层技能注册，也不单独安装。CVE 知识包用于承载单个 CVE 的机制说明、证据等级、限制、目标核查依据和公开项目资料；内置该知识包不表示对应 CVE 已有完整 Android 提权验证。主工作流按当前阶段和任务按需读取它们：需要现成实现或公开 PoC 线索时读取 `poc-library`；取得设备画像和内核事实后按实际条件读取 `cve-catalog` 并筛选相关条目；只为 `cve-catalog` 匹配出的短名单或重点候选读取对应的 `cve-*/GUIDE.md`。不预加载全部索引，不从 `poc-library` 绕过 `cve-catalog` 直接展开具体 CVE 知识包；知识包只返回事实、条件、限制和待验证建议，由主工作流统一写入候选表、研究记录和状态文件。

内置知识包只通过主工作流按相对路径读取加载，不在客户端技能菜单中单独出现，用户也无需单独安装或调用它们。主工作流和内置知识包均用 Markdown 指令及参考资料表达，不引入独立运行时；状态逻辑写在主工作流的 `references/state-machine.md`，实例状态写入设备工作区。

## 主状态

| 阶段 | 主要产物或动作 |
| --- | --- |
| `consent` | 用询问工具告知风险、设备所有权/授权、备份与救砖要求；确认前不创建工作区，取得明确确认并记录摘要；拒绝即停止。 |
| `workspace` | 用询问工具让用户选择或确认工作区路径，创建或确认单个目标设备的独立 Git 工作区，初始化约定目录和忽略项并做首次提交。 |
| `adb` | 检查 ADB、连接及授权；缺少 ADB 时用询问工具取得允许后安装或改 `PATH`；多设备时让用户选择目标。 |
| `device-profile` | 通过 ADB 采集只读设备与内核信息，写入 `docs/device-profile.md`。 |
| `kernel-file` | 用户主动提供时核验并采用匹配内核源码或二进制；未主动提供时优先根据设备画像联网搜索官方来源，确认匹配后下载；搜索无法确认时再询问用户；文件用于静态分析，不刷写分区。 |
| `kernel-analysis` | 结合静态与动态证据分析内核并给出 GKI 分类 `GKI2.0`、`GKI1.0`、`non-GKI` 或 `不确定`；按需读取内置 `poc-library` 做一次现成实现检查，观察该机型/内核是否已有可用适配项目。 |
| `candidate-screening` | 取得设备画像和内核事实后按实际条件读取内置 `cve-catalog` 筛选相关条目，用设备证据先排除目标明确不可用的候选，再按内核/设备接近度、公开 PoC 质量、移植成本和可验证性形成优先短名单。 |
| `cve-research` | 读取筛选短名单，根据 `cve-catalog` 的对应关系按需读取内置 CVE 知识包，结合按需读取的 `poc-library` 和联网检索深入核实候选，由主工作流写入 `docs/cve-candidates.md`。 |
| `route-preflight` | 选择路线并做非破坏性预检；来自已适配项目的设备专用常量只能用于该项目路线，独立路线不得使用，但可记录从目标源码/二进制自行推导的布局与偏移。 |
| `research-test` | 最长的不确定性循环：反复研究、预检、测试和调整；单次失败、panic 或重启是诊断信号，不是路线失败。 |
| `verify-report` | 按 `不可达` 或 `提权成功` 收口，更新 README CVE 状态表并对齐文档与证据，记录清理/恢复状态、写报告并更新状态；`提权成功` 时产出利用方法文档和 Python 脚本；用户停止后不新增设备操作。 |

`stage` 表示主阶段；另用 `run_state` 记录 `active`、`waiting-user`、`paused`、`blocked`、`canceled` 或 `complete`，并用 `consent` 和 `recovery` 记录风险确认与恢复验证的索引状态。`docs/status.md` 记录当前阶段、运行状态、活跃路线、阻塞点、关键证据链接和下一步；它不是设备所有权、授权或风险确认的独立证明。状态可回退或循环，不要求线性完成；需要用户决定时使用询问工具，不能用停止汇报代替问题。用户要求停止或取消时立即停止新增设备操作，记录已有证据和未完成项，不自动执行清理、恢复验证或恢复操作；正常完成与用户取消必须区分。

## 路线模式

默认路线是**独立路线**，不使用已有已适配项目的设备专用常量。完成设备画像和内核分析后，做一次现成实现检查；如果该机型或内核已有可用的适配开源项目，告知用户并优先建议普通用户使用它，用户仍可选择独立路线。设备专用常量只在已适配项目路线中加载；从已适配项目路线切换到独立路线时，可保留研究记录，但严禁继续使用任何已读到或已加载的外部设备专用常量，必须从漏洞原理和当前设备事实重新研究。独立路线从目标内核源码/二进制自行推导并经目标实测验证的布局、偏移与符号，属于本次研究产物，应记录推导和验证依据。

## 设备工作区

当前没有自动初始化脚本；风险确认和工作区路径确认后，由主工作流按 `skills/android-jailbreak/references/workspace.md` 的指令手工创建最小骨架，再按研究进展建立可选目录：

```text
<device-workspace>/
├── AGENTS.md
├── README.md
├── .gitignore
├── .gitattributes            # 可选：跨平台换行约定
├── docs/
│   ├── status.md
│   ├── device-profile.md
│   ├── cve-candidates.md
│   ├── research-log.md
│   ├── route-checklist.md    # 可选：阶段门与证据链接
│   ├── route-summary.md      # 可选：当前链路/死路摘要
│   ├── evidence-index.md     # 可选：证据摘录与原始日志映射
│   ├── report.md
│   ├── exploit.md            # 可选：到达终态提权成功后建立
│   └── analysis/             # 可选：反汇编/符号/BTF 摘要
├── research/<cve-id>/        # 可选：按 CVE 隔离笔记和本地探针
├── evidence/                 # 跟踪：脱敏证据摘录
├── scripts/
│   ├── host/                 # 可选：主机侧脚本
│   ├── device/               # 可选：设备侧脚本
│   └── exploit.py            # 可选：到达终态提权成功后建立
├── profiles/<device-slug>/   # 可选：适配项目的符号/结构体常量
├── references/               # 默认忽略：公开 PoC、源码快照
└── artifacts/                # 默认忽略：OTA、镜像、大日志、构建产物
```

工作区 Git 跟踪核心文档、人工筛选并脱敏后的证据和状态索引；`AGENTS.md` 与 `README.md` 保留简短目标快照和运行入口，详细事实以 `docs/device-profile.md` 为准。README 维护 CVE 路线状态表（至少 `CVE`、`状态`、`说明`），在路线被放弃、取得重大突破或到达终态时更新。初始化最小骨架后做首次提交；精确内核/补丁结论、路线被放弃、原语/单次 `uid=0` 等重大突破、清理/恢复重大变化时提交；达成终态（`不可达`/`提权成功`）时提交最终记录；到达 `提权成功` 时同时产出 `docs/exploit.md` 和 `scripts/exploit.py`。默认不配置远端，未经用户明确允许不连接远端或推送。终态或关键事实变化时，同步对齐 `docs/status.md`、`docs/report.md`、候选/路线/研究文档、相关证据摘要和 README 状态表，历史阶段记录标明被后续结果取代。序列号只用于本地命令和未跟踪信息，不在提交文档中记录。原始日志和敏感信息保存在未跟踪目录；`docs/research-log.md` 记录每次假设、修改/命令、预期、实际证据和下一步，单文件尽量不超过 1000 行，超出时建立独立摘要、按时间或路线拆分，并保留对原始证据的引用，不删除或覆盖原始材料。`.gitignore` 的推荐二进制/产物规则见设备工作区约定。

## 安全与证据摘要

具体规则以权威文档为准：[安全边界与风险确认](../skills/android-jailbreak/references/safety.md)、[状态机与状态文件](../skills/android-jailbreak/references/state-machine.md)、[设备工作区约定](../skills/android-jailbreak/references/workspace.md)、[候选与验证循环](../skills/android-jailbreak/references/cve-workflow.md)。

本页只保留设计级取舍：风险确认先于工作区；硬边界不能通过授权、内置知识包或外部资料跨越；用户停止优先于继续设备操作；状态文件不是所有权或授权证明；恢复结果不明不声称成功或恢复；公开资料声明与实际观测分开记录。具体字段、停止/恢复语义、工作区证据和路线规则不再在此重复。
