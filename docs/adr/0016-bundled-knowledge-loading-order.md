# 内置知识资源按任务阶段按需加载

> 关系：配合 [ADR 0017](0017-single-skill-knowledge-distribution.md) 的单技能内置分发约定，规定 `android-jailbreak/references/knowledge/` 内 `poc-library`、`cve-catalog` 与具体 CVE 知识包的读取时机；保留 ADR 0011 的现成实现检查判断时点和设备专用常量规则，以及 ADR 0012 的 `candidate-screening` 短名单边界。

## 决策

主工作流 `android-jailbreak` 是唯一可安装和启动的技能。临时 root 工作流中，主工作流用普通文件读取按相对路径加载 `references/knowledge/` 下的只读知识资源（`GUIDE.md` 与其 `references/` 文件），不通过客户端 `/skill:`、`Skill` 工具或技能名称调用。知识资源不随主技能启动而全部预加载，也不强制每次任务先把完整索引读入上下文，而是按当前阶段和任务需要读取：

1. **`poc-library`**：在需要核对现成适配项目、公开 PoC 线索、仓库版本/许可或验证状态时，读取 `references/knowledge/poc-library/GUIDE.md` 及与目标相关的条目。它只提供只读资料索引，不判断目标适用性，也不提前给出候选队列；`kernel-analysis` 的现成实现检查可以使用它，但设备适配判断仍必须在设备画像、内核分析之后完成。
2. **`cve-catalog`**：取得目标设备画像与内核事实（型号/构建、内核 release、GKI 分类、配置与补丁证据）后，在进入候选筛选/研究且需要目录线索时读取 `references/knowledge/cve-catalog/GUIDE.md`。只能按设备事实筛选 `references/catalog.md` 的相关条目，不遍历完整目录；设备事实不足时先补齐只读信息或记录“未确认”，不能凭版本号或目录级别猜测。
3. **具体 CVE 知识包**：只为 `cve-catalog` 筛选后的短名单或当前重点候选、且属于内置覆盖范围的条目读取 `references/knowledge/cve-<小写编号>/GUIDE.md` 及自带参考文件。覆盖规则（一级、二级全部条目及所有 `CVE-2026-*` 条目）来自 `cve-catalog/references/catalog.md`，检查脚本按该规则核对包完整性，不硬编码固定数量。不要从 `poc-library` 直接跳到具体 CVE 知识包，也不要批量展开无关知识包；目录外候选、无内置知识包的条目不编造目录，继续用 `poc-library` 与公开来源核实。
4. **缺失与恢复**：预期知识包意外缺失时，记录主工作流包不完整，继续用公开来源核实，不要求用户单独安装该知识包。上下文压缩或跨会话恢复后，只按当前阶段重新读取缺少的 `GUIDE.md` 及必要参考，不重新加载已不需要的索引或全部 CVE 包。

## 被否决的备选：无条件固定 `poc-library → cve-catalog → cve-*`

原始 Issue 补丁提议在任何临时 root 流程开始时固定先读 `poc-library`，再读 `cve-catalog`，最后读 CVE 知识包。本决策不采纳“无条件先读 `poc-library`”：

- `poc-library` 是范围较宽的公开实现索引，任务在开始阶段可能需要先完成风险确认、设备画像或内核事实采集，并非所有流程都需要预先展开 PoC 索引；先加载会增加无关上下文并削弱渐进披露。
- 现成实现检查可以在 `kernel-analysis` 阶段按需读取 `poc-library`，而 `cve-catalog` 必须在设备事实足够后才读取；这两个读取点是任务条件触发的，不是每次对话的固定前缀。
- 固定先读 `poc-library` 会改变原有工作流行为，且不能替代安全边界。真正需要保证的是：不能绕过 `cve-catalog` 从 PoC 链接直接进入具体 CVE 知识包；进入具体 CVE 知识包前必须先用 `cve-catalog` 和当前设备事实筛选。

本决策保留了 Issue 所强调的“按相对文件路径读取、避免跨技能调用差异、避免一次加载所有知识包”和“先筛选目录、再读具体 CVE 包”的效果，同时遵守渐进披露与现有工作流阶段。
