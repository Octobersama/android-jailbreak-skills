# 状态机与状态文件

主工作流用技能指令读取和更新设备工作区中的 `docs/status.md`；不依赖独立运行时。`stage` 是主阶段，`run_state` 是执行控制值，`route_mode` 是路线模式。

## 状态字段

`docs/status.md` 至少包含：

```md
# Status

- stage: consent
- run_state: active
- route_mode: independent
- consent: required
- active_route: none
- blocked_by: none
- next_action: 取得一次风险确认
- updated: YYYY-MM-DD
```

`run_state` 取值：

- `active`：继续推进。
- `waiting-user`：已用询问工具向用户提问，等待回答。
- `paused`：用户明确暂停，保留当前阶段和下一步。
- `complete`：报告已完成，或用户明确终止后已完成收尾。

`route_mode` 取值：

- `independent`：默认；不得使用设备专用常量。
- `adapted-project`：使用已有已适配开源项目；只在用户选择该路线时设置。

## 主阶段

| 阶段 | 进入条件 | 必须产物 | 完成后前往 |
| --- | --- | --- | --- |
| `consent` | 新流程或用户请求开始 | 一次风险确认摘要；拒绝则停止 | `workspace` |
| `workspace` | 已确认且工作区路径明确 | 独立 Git 工作区与目录骨架 | `adb` |
| `adb` | 工作区已建立 | ADB 可用、选中并授权的设备 | `device-profile` |
| `device-profile` | ADB 可用 | `docs/device-profile.md` 的只读事实 | `kernel-file` |
| `kernel-file` | 已有设备与内核信息 | 匹配内核源码/二进制，或已记录无法取得的原因 | `kernel-analysis` |
| `kernel-analysis` | 有设备与内核资料 | GKI 分类、静态/动态证据、现成实现检查结果 | `candidate-screening` |
| `candidate-screening` | 有设备画像、内核分析和现成实现检查 | `docs/cve-candidates.md` 中的目标筛选依据、排除/待补证/备选记录和优先候选短名单 | `cve-research` |
| `cve-research` | 有筛选后的候选短名单 | `docs/cve-candidates.md` 中候选的深入证据，或筛选后无候选的记录 | `route-preflight` |
| `route-preflight` | 有候选路线 | 路线模式、非破坏性预检结果和验证计划 | `research-test` |
| `research-test` | 预检通过 | `docs/research-log.md` 与设备证据 | `verify-report` |
| `verify-report` | 有结果或用户决定停止 | 分级结果、清理/重启验证、`docs/report.md` | `complete` |

## 回退和循环

- 状态不要求线性完成；先看需要解决什么问题，再回到能解决问题的最早阶段。
- 内核或设备信息不足：回到 `device-profile` 或 `kernel-file`。
- 内核分析发现新补丁/配置证据：回到 `kernel-analysis`，再回到 `candidate-screening` 重新筛选。
- 目标事实变化、发现新候选或短名单耗尽：回到 `candidate-screening`。
- 候选需要进一步公开研究或核实：进入/留在 `cve-research`，只处理筛选短名单；需要扩大候选时回到 `candidate-screening`。
- 预检失败或路线需要切换：回到 `route-preflight`、`cve-research`；必要时回到 `candidate-screening` 或 `kernel-analysis`。
- 测试失败、panic 或重启：记录证据，调整假设后留在 `research-test`，或按证据回到 `route-preflight`/`cve-research`/`kernel-analysis`。
- `verify-report` 发现未稳定或证据不足：用户决定继续时回到 `research-test`，并保留之前记录。

## 用户暂停和等待

- 需要用户提供设备/文件、确认路线、允许安装或改 `PATH`、执行物理操作，或遇到无法自行查明的信息时，使用询问工具，将 `run_state` 设为 `waiting-user`；收到回答后恢复为 `active`。
- 用户明确暂停时设为 `paused`，保留当前阶段和 `next_action`；恢复时先重读本文件和当前阶段参考。
- 用户要求结束时进入 `verify-report` 做必要清理、记录部分结果和更新状态，不能无记录停止。
- `run_state=complete` 只在 `verify-report` 完成或用户明确终止并完成收尾后使用。

## 跨会话恢复

上下文压缩或新会话开始时：

1. 读取 `docs/status.md`、`docs/device-profile.md` 和当前阶段参考。
2. 检查 `blocked_by`、未完成的 `next_action` 与最近证据。
3. 对设备状态和文件做必要的只读复核，再继续当前阶段。
4. 不因会话重启而重复已完成的高风险动作；不凭记忆覆盖状态文件中的证据。
