# 状态机与状态文件

主工作流用技能指令读取和更新设备工作区中的 `docs/status.md`；不依赖独立运行时。`stage` 是主阶段，`run_state` 是执行控制值，`route_mode` 是路线模式，`consent` 和 `recovery` 记录风险确认与恢复验证的索引状态。

## 工作区之前

- 风险确认前不创建或初始化设备工作区，也不为记录“等待确认”“拒绝”或“取消”而创建 `docs/status.md`。
- `consent` 阶段及尚未建立工作区的等待状态只在当前会话和询问工具中保留；取得明确风险确认后，再通过询问工具让用户选择或确认工作区路径并创建工作区。即使当前目录名像目标设备、目录为空或已存在，也不能据此认定路径已确认。
- 用户拒绝、取消或回答含糊时立即停止，不创建工作区、不执行 ADB，也不推进后续阶段。

## 状态字段

`docs/status.md` 在工作区建立后至少包含：

```md
# Status

- stage: workspace
- run_state: active
- route_mode: independent
- consent: recorded
- recovery: not-required
- active_route: none
- result: pending
- blocked_by: none
- next_action: 检查或初始化设备工作区
- updated: YYYY-MM-DD
```

`run_state` 取值：

- `active`：继续推进当前阶段。
- `waiting-user`：已用询问工具向用户提问，等待回答；等待期间不执行新的设备操作。
- `paused`：用户明确暂停，保留当前阶段和下一步；恢复前不执行新的设备操作。
- `blocked`：因硬边界、缺少关键输入、设备状态或恢复结果不明等无法继续；`blocked_by` 写明原因，不能静默越过。
- `canceled`：用户停止、取消或终止流程；立即停止新增设备操作，保留已知证据和未完成项，不自动执行清理或重启验证。
- `complete`：正常流程在 `verify-report` 完成报告、清理验证和状态收尾后使用；不要用它代替用户取消。

`consent` 取值：

- `recorded`：当前会话中记录过明确风险确认的摘要索引。
- `pending`：等待风险确认或工作区尚未建立时使用于会话记录。
- `invalidated`：设备身份、所有权/授权范围、用户意图或重要前提发生变化，旧确认不再有效，必须重新确认。

`consent`、`docs/status.md` 和 `AGENTS.md` 都不是设备所有权、授权或风险确认的独立证明；当前会话中的用户确认和系统/宿主记录仍是核实依据。

`recovery` 取值：

- `not-required`：尚未执行需要清理或恢复验证的设备操作。
- `pending`：已执行可能需要清理/恢复验证的操作，清理或恢复检查尚未完成，或因用户停止而暂停；可与 `canceled` 并存，恢复操作前必须重新核实授权。
- `verified`：已完成当前阶段要求的清理和只读状态检查并记录证据；若过程已发生重启或该路线恢复方案要求重启，则包含重启后检查。
- `unknown`：无法确认设备状态或恢复结果；不得声称设备已恢复或已达到终态 `提权成功`。

`run_state` 表示工作流是否结束；`complete` 只表示正常流程完成，不等于终态 `提权成功`。`canceled` 只表示用户终止流程，不表示设备恢复成功或失败。结果终态由 `result` 记录：尚未收口为 `pending`；收口时只能是 `不可达` 或 `提权成功`。`不可达` 要求确认当前已收录及联网检索到的公开 CVE 均已在目标上修复且不独立挖掘新漏洞；`提权成功` 要求当前会话内由新 shell 实测证明 `uid=0`，验证临时 root 可正常使用并完成该路线必要清理、退出或会话内复测，到达后还须产出利用方法文档和 Python 脚本、更新 README CVE 状态表。单次 `uid=0`、关键原语等属于 `重大突破`，是研究日志和 README 表中的非终态里程碑，不是 `result` 终态；探测命中、UAF 触发、panic、任意读写是阶段性观测，不得写成 `可达` 或终态。`recovery` 独立记录清理/恢复情况；`canceled` 且清理/恢复验证未完成时，设备最后状态已知但未验证写 `pending`，无法确认写 `unknown`；两者都不得写成 `verified`。

`route_mode` 取值：

- `independent`：默认；不得使用设备专用常量。
- `adapted-project`：使用已有已适配开源项目；只在用户选择该路线时设置。

## 主阶段

| 阶段 | 进入条件 | 必须产物 | 完成后前往 |
| --- | --- | --- | --- |
| `consent` | 新流程、重新开始，或风险确认已失效/无法确认 | 当前用户明确的一次风险确认摘要；拒绝或含糊则停止，不创建工作区 | `workspace` |
| `workspace` | 已确认且用户已选择或确认工作区路径 | 独立 Git 工作区、目录骨架与首次提交 | `adb` |
| `adb` | 工作区已建立且风险确认仍有效 | ADB 可用、选中并授权的设备；设备身份与授权范围已核对 | `device-profile` |
| `device-profile` | ADB 可用且目标设备已授权 | `docs/device-profile.md` 的只读事实 | `kernel-file` |
| `kernel-file` | 已有设备与内核信息 | 匹配内核源码/二进制，或已记录无法取得的原因 | `kernel-analysis` |
| `kernel-analysis` | 有设备与内核资料 | GKI 分类、静态/动态证据、现成实现检查结果 | `candidate-screening` |
| `candidate-screening` | 有设备画像、内核分析和现成实现检查 | `docs/cve-candidates.md` 中的目标筛选依据、排除/待补证/备选记录和优先候选短名单 | `cve-research` |
| `cve-research` | 有筛选后的候选短名单 | `docs/cve-candidates.md` 中候选的深入证据，或筛选后无候选的记录 | `route-preflight` |
| `route-preflight` | 有候选路线且风险确认仍有效 | 路线模式、非破坏性预检结果和验证计划 | `research-test` |
| `research-test` | 预检通过 | `docs/research-log.md` 与设备证据 | `verify-report` |
| `verify-report` | 有终态候选、用户要求收尾，或用户停止/取消 | 按 `不可达`/`提权成功` 收口；更新 README CVE 状态表并对齐文档与证据，完成清理/恢复记录、`docs/report.md` 和终态提交；`提权成功` 时产出 `docs/exploit.md` 与 `scripts/exploit.py`；用户停止时不执行新的设备操作 | `complete`（正常完成）或 `canceled`（用户终止） |

## 回退和循环

- 状态不要求线性完成；先看需要解决什么问题，再回到能解决问题的最早阶段。
- 内核或设备信息不足：回到 `device-profile` 或 `kernel-file`。
- 内核分析发现新补丁/配置证据：回到 `kernel-analysis`，再回到 `candidate-screening` 重新筛选。
- 目标事实变化、发现新候选或短名单耗尽：回到 `candidate-screening`。
- 候选需要进一步公开研究或核实：进入/留在 `cve-research`，只处理筛选短名单；需要扩大候选时回到 `candidate-screening`。
- 预检失败或路线需要切换：回到 `route-preflight`、`cve-research`；必要时回到 `candidate-screening` 或 `kernel-analysis`。
- 测试失败、panic 或重启：先确认设备是否恢复，再记录证据、调整假设并决定留在 `research-test`，或按证据回到 `route-preflight`/`cve-research`/`kernel-analysis`。
- 设备身份、所有权/授权范围、用户意图或重要前提发生变化：立即停止新增设备操作，将 `consent` 置为 `invalidated`，回到 `consent` 重新确认；不得沿用旧授权。
- `verify-report` 发现未稳定或证据不足：用户明确要求继续时回到 `research-test` 并保留之前记录；证据不足时标记 `recovery: pending` 或 `unknown`。

## 用户暂停、等待、阻塞和停止

- 需要用户提供设备/文件、确认路线、允许安装或改 `PATH`、执行物理操作，或遇到无法自行查明的信息时，使用询问工具，将 `run_state` 设为 `waiting-user`；收到回答后恢复为 `active`。等待期间不执行新的设备操作。
- 用户明确暂停时设为 `paused`，保留当前阶段和 `next_action`；恢复时先重读本文件和当前阶段参考，并核实当前用户同意和设备身份。
- 遇到硬边界、缺失必要资源、状态文件/证据矛盾或恢复结果无法确认时，设为 `blocked` 并记录 `blocked_by`；不得静默跳过或假设成功。
- 用户要求停止、取消或结束时，立即停止所有新增设备操作并设为 `canceled`。清理、重启验证、恢复设备和最终报告都不能被解释为继续执行设备操作的授权；如仍需这些操作，必须向用户说明并由用户明确同意后另行执行。报告只能基于已有证据记录已知结果：清理/恢复验证未完成但设备最后状态已知写 `recovery: pending`，无法确认设备状态写 `recovery: unknown`；已有验证证据才写 `verified`，且不得声称设备已恢复或流程已完成。
- 正常完成必须走完 `verify-report`，满足当前终态的证据与清理/恢复记录要求，更新 README CVE 状态表、对齐所有引用该结论的文档并提交终态；到达 `提权成功` 时必须产出利用方法文档和 Python 脚本；`complete` 不等于 `提权成功`。

## 跨会话和文件损坏

1. 读取 `docs/status.md`、`docs/device-profile.md` 和当前阶段参考；同时核实当前会话中的用户授权和目标设备身份。若当前上下文缺少所需知识资源且仍需继续，按当前阶段重新读取 `references/knowledge/poc-library/GUIDE.md`、`references/knowledge/cve-catalog/GUIDE.md` 或已由 `cve-catalog` 匹配出的 `references/knowledge/cve-<编号>/GUIDE.md`；不一次性批量加载无关知识包。
2. 检查 `consent`、`blocked_by`、`recovery`、未完成的 `next_action` 与最近证据；如果无法确认授权、设备身份或恢复状态，先停止新增设备操作并询问用户，不凭旧文件或记忆继续。
3. 对设备状态和文件做必要的只读复核，再继续当前阶段；不因会话重启而重复已完成的高风险动作，也不凭记忆覆盖状态文件中的证据。
4. 状态文件缺失、损坏、相互矛盾或工作区文件损坏时，保留现有文件，不盲目覆盖或重建；记录冲突，先做只读检查并向用户确认。无法确认时标记 `blocked` 与 `recovery: unknown`，不得声称设备已恢复或操作成功。
5. 恢复 `canceled` 流程前，先确认用户明确要求继续、设备身份和授权范围未变化，且旧风险确认仍有效；重要前提变化时重新执行风险确认。
