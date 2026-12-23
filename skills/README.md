# 技能源码与协作约定

每个技能使用 `skills/<name>/SKILL.md`。工作流入口和可复用的辅助技能平铺在 `skills/` 下，便于 Agent Skills 客户端按一层目录发现；按角色划分职责即可，无需在扫描根下再加分类目录。

## 谁在什么时候使用

| 角色 | 触发条件 | 交付内容 |
| --- | --- | --- |
| 工作流入口 | 用户点名或请求与工作流目标相符 | 确认目标和输入，选择当前分支，核验并交付最终结果 |
| 知识辅助 | 当前判断依赖某项领域知识或特定条件的适用范围 | 返回相关事实、适用条件、依据和仍未知的信息 |
| 流程引导 | 入口需要判断能否继续、走哪条分支或回到哪一步 | 返回满足的条件、下一步及原因，或说明需要补充什么才能继续 |

用户只需启动入口。入口根据当前任务选择辅助技能，收到结果后负责后续决策。编写辅助技能的 `description` 时，说明它解决的具体问题和适用阶段，让智能体无需用户点名就能选中它。只有当前分支需要时才加载。

CVE 专用技能（`skills/cve-*`）按知识辅助处理：`android-jailbreak` 按候选加载后，它们只返回机制、适用条件、证据来源、限制和验证建议，不直接写设备工作区状态、候选表或研究日志，也不自行执行设备测试、清理或最终验收。它们必须与 `android-jailbreak` 一起安装；缺少主工作流安全参考或当前会话授权无法核实时，只允许只读研究，禁止设备操作。`docs/status.md` 或工作区文件不能单独证明所有权、授权或风险确认。

## 如何组织一个工作流

1. 在入口写清要交付的结果、必需输入和完成条件。缺失信息会影响分支选择时，先询问能决定下一步的关键信息。
2. 在需要辅助的分支写明调用条件、技能名称、传入材料和预期返回内容。明确哪些依赖是必需的。缺少必要依赖时，说明已完成的部分和阻塞原因，避免让辅助技能循环转交。
3. 只在一个入口内使用的知识或步骤，可放在该技能的 `references/` 下，从入口直接链接并写明查阅时机。多个工作流需要独立选择同一能力时，再考虑提取为平级辅助技能。
4. 重复且结果可确定的操作可放进 `scripts/`，交付时要复制或填充的素材可放进 `assets/`。有实际内容时再建目录，资源路径以所属技能目录为基准。

## 发现和分发

`skills/` 是本仓库的源码位置。不同 harness 按各自的技能根目录、包规范或链接方式安装和发现技能；技能指令、描述和相对资源路径不依赖某个客户端专有的安装路径、调用语法或隐藏字段。客户端差异和验收方法见[客户端适配与验收](../docs/skill-clients.md)。

辅助技能由主工作流或智能体按任务需要自动加载；用户不需要主动记忆或调用。是否在手动菜单中显示由具体客户端决定，技能设计不把这种界面行为作为跨客户端要求。

### 通过 GitHub 与 skills CLI 分发

本仓库的 `skills/` 可直接由 [vercel-labs/skills](https://github.com/vercel-labs/skills) 的 `npx skills` 从 GitHub 发现；`skills/<name>/SKILL.md` 为单层目录布局，无需额外分类目录或专有配置。示例：

```bash
# 列出仓库可用技能
npx skills add Octobersama/android-jailbreak-skills --list

# 安装主工作流与两个核心辅助技能
npx skills add Octobersama/android-jailbreak-skills \
  --skill android-jailbreak --skill cve-catalog --skill poc-library

# 按候选追加 CVE 专用只读辅助技能
npx skills add Octobersama/android-jailbreak-skills --skill cve-2012-0056
```

`skills` CLI 会按客户端要求将选中的技能目录复制或链接到其技能目录。每个技能目录必须自带 `LICENSE` 与 `NOTICE`；仓库整体分发同时保留[项目许可](../LICENSE)、[项目署名](../README.md#许可)和[第三方声明](../docs/third-party-notices.md)。CVE 专用技能只作为主工作流辅助技能分发，依赖 `android-jailbreak` 的安全参考和当前会话授权，不能作为绕过主工作流的设备操作入口。发布前按[评估约定](../evals/README.md)验证选择、交接和结果。

维护 CVE 技能时，在修改其 `SKILL.md` 标题/描述或 `references/` 特有内容后运行 `python3 scripts/render_cve_skills.py --write` 同步公共段落、`LICENSE` 和 `NOTICE`；提交前运行 `--check` 或 `python3 scripts/check_repo.py` 检测漂移。

`skills/README.md` 是技能源码、角色与分包约定的规范入口；设计依据和外部规范见[设计与评估建议](../docs/skill-design.md)。
