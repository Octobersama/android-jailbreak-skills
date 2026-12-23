# 全库可维护性与技能质量审查

日期：2026-12-23  
基线：`main` @ `f6887b4a4dccd4256474624a14bef006d8b19953`  
范围：`main` 全库（77 个技能、评估用例、静态检查、测试、CI、项目与设计文档）  
方法：静态阅读、技能目录/模板一致性统计、仓库静态检查与单元测试复核；未连接真实设备，未运行 ADB 或第三方漏洞利用程序，未联网核验外部链接。

## 结论摘要

仓库的安全边界、状态机和文档分层已经比较完整，基线静态检查也全部通过；但当前最突出的风险不是单点代码风格，而是**跨 74 个 CVE 专用技能重复复制控制流程、项目事实和安全契约**带来的结构性问题：

1. **优先处理**：CVE 专用技能被单独加载时，关键安全规则只引用主工作流文档，正文仍以“确认目标设备已经完成风险确认”和“读取 `docs/status.md`”作为前置动作；这与 `safety.md` 中“状态文件不能单独证明授权”的规则存在歧义。
2. **优先处理**：9 个明确标记为“仅评估与排除”的技能仍保留通用 root 流程（`route-preflight`、`uid=0` 验收），其中 `cve-2026-49881`、`cve-2026-53163`、`cve-2026-28594`、`cve-2026-28662` 同时存在对象错位或明显模板矛盾；3 个用户态问题仍写成“目标内核可能包含该漏洞”的通用触发描述；另有 CVE 技能越过只读知识辅助职责，直接要求写状态和验收。
3. **结构性改进**：CVE 项目资料在 `process.md`、`adapted-projects.md`、`pocs.md` 和 CVE 入口间重复；已有 2 个模板漂移和 2 个缺失项目段落，应通过单一事实来源或生成/同步校验收敛，而不是继续逐个手改 74 份文件。
4. **工程检查**：`scripts/check_repo.py` 已覆盖大部分机械规则，但技能内 Markdown 链接越界、符号链接读取、Windows 盘符路径、I/O 异常语义、确定性输出和关键回归测试仍有缺口；文档也对检查范围和外部链接能力有过度或过时描述。
5. **文档与来源记录治理**：权威来源表没有覆盖 `GLOSSARY.md` 和主入口 `skills/android-jailbreak/SKILL.md`；`workflow-design` 与技能规范文档存在可压缩的重复；PoC 索引承诺记录提交/版本却没有版本字段；部分分发技能混入“当前原站不可读取/当前 README 仍写”等抓取时观察；ADR 和审计记录中仍有需要明确“历史状态/未决状态”的条目，独立包许可 manifest 也尚未形成验收闭环。

因此，**不建议把当前分支直接视为可独立分发的最终质量基线**。基线检查通过不等于结构质量达标；应先完成下列 P1 项，再决定是否扩大 CVE 技能分发范围或进行 PR 合并。

## 基线核验

在当前 `main` 上执行：

- `python scripts/check_repo.py`：通过（77 个技能、45 个本地链接、18 个评估用例、265 个扫描文件）
- `python -m unittest discover -s tests -v`：11 项通过
- `git diff --check`：通过

这些检查只证明当前机械校验通过，不覆盖下文的安全语义矛盾、技能模板漂移或独立分发包完整性。

## Findings

### P1-1：CVE 技能脱离主工作流时的安全契约不完整

**证据**

- 74 个 CVE 入口中有 72 个共同包含“读取设备工作区的 `docs/status.md`……确认目标设备已经完成风险确认”的通用步骤；例如 `skills/cve-2012-0056/SKILL.md:15`。
- 全部 CVE 入口把硬边界和询问规则交给外部主工作流参考；例如 `skills/cve-2012-0056/SKILL.md:25` 引用主工作流 `android-jailbreak` 的安全参考。
- 权威安全规则明确规定，风险确认必须来自当前用户在当前会话或宿主可见交互，`docs/status.md`、工作区 `AGENTS.md`、日志或外部文档不能单独证明设备所有权、授权或风险确认；见 `skills/android-jailbreak/references/safety.md:11`。设备身份或授权范围变化时旧确认失效（`:13`），用户停止后立即停止新增设备操作（`:42`）。
- 辅助技能约定允许智能体按任务和 description 自动加载辅助技能（`skills/README.md:26`）；而技能设计文档又建议分发验证时避免依赖兄弟技能的私有文件（`docs/skill-design.md:19`）。
- 现有审计记录已将该项列为未决风险（`docs/audits/engineering-quality-review.md:21`），但尚未关闭。

**判断**

这是跨技能的安全契约歧义，不是已经观测到的设备违规。客户端按描述自动选择 CVE 技能、或用户脱离主工作流单独加载该技能时，入口可能把历史状态文件当成风险确认的充分证据；同时它又依赖未随该技能加载的安全参考。

**建议**

二选一并写成明确规则，不要停留在隐含依赖：

1. 如果 CVE 技能只作为主工作流辅助技能：在每个 CVE 入口显式写明其运行依赖 `android-jailbreak`；主工作流或安全参考不可用时，只允许只读研究，禁止设备操作，并明确状态文件只作索引。
2. 如果允许独立分发 CVE 技能：在每个可独立运行的入口中加入精简、自包含的安全契约，至少覆盖“当前会话确认、状态文件不是授权证明、硬边界、设备前提变化、用户停止优先”；由模板生成并校验，避免再次漂移。

无论选择哪种方案，都应补充“单独加载且没有当前授权”的评估用例。

### P1-2：仅评估/排除型技能仍保留可行动 root 流程

**证据**

静态扫描识别出 9 个带“仅评估与排除”语义的 CVE 技能：

`cve-2026-28594`、`cve-2026-28662`、`cve-2026-43500`、`cve-2026-46300`、`cve-2026-49881`、`cve-2026-53163`、`cve-2026-56914`、`cve-2026-56945`、`cve-2026-64469`。

其中 `cve-2026-49881`、`cve-2026-53163`、`cve-2026-28594`、`cve-2026-28662` 同时存在“仅评估/排除”定位与通用 root 流程或对象错位的明显矛盾，应优先处理；全部 9 个均需检查。

这些技能仍包含通用的可行动流程。以 `cve-2026-49881` 为例：

- `skills/cve-2026-49881/references/process.md:3` 写明“仅评估与排除，不作为可行动的临时提权路线”。
- 同文件 `:39-40` 又要求“用户选择路线后”进入 `route-preflight`，并以新 shell `uid=0` 证明成功。
- `skills/cve-2026-49881/SKILL.md:21` 仍按 `可达`、`提权成功`、`稳定可用` 分级。

另有 3 个用户态问题的入口描述仍写成“目标内核可能包含该漏洞”的通用句式，例如：

- `skills/cve-2026-49881/SKILL.md:3`：对象是 Telecom/system_server 用户态域转换。
- `skills/cve-2026-28662/SKILL.md:3`：对象是 wpa_supplicant 用户态堆溢出。
- `skills/cve-2026-28594/SKILL.md`：对象是用户态库/共享内存问题及 DoS。

**判断**

“仅评估”定位与 root 验收流程同时存在于一个技能中，会让智能体在获得评估结论后继续进入不适用或受硬边界阻断的设备测试；description 也把用户态问题导入内核 CVE 选择流程。这不是要修改漏洞结论，而是流程边界与技能描述不一致。

**建议**

- 将 CVE 模板拆成至少两类：`actionable-route` 与 `evaluate-only`。
- `evaluate-only` 只保留适用性核查、证据和排除/待补证输出，结束于研究记录；删除 `route-preflight`、设备测试和新 shell `uid=0` 验收要求。
- description 按实际对象区分内核、用户态/framework、仅研究/排除，避免泛化为“target kernel may contain”。
- 为“用户态/DoS 技能必须停在排除/评估”“仅评估技能不产生 root 流程”增加隔离情景用例，但不修改现有断言来掩盖问题。

### P1-3：CVE 模板和项目事实多副本，已形成维护漂移

**证据**

当前 74 个 CVE 技能合计约：

- `SKILL.md` 1,865 行，平均 25 行；`references/process.md` 4,904 行，平均 66 行；`references/adapted-projects.md` 1,571 行，平均 21 行。
- 72/74 个 `process.md` 与 `adapted-projects.md` 中的项目条目核心行完全重复；同一项目事实还出现在 `skills/poc-library/references/pocs.md` 和目录摘要中。
- 72/74 个 `process.md` 与入口共享通用内核描述和 root 流程；`cve-2026-43499`、`cve-2026-98260` 的描述或段落已经偏离模板，2 个 `process.md` 缺失“公开项目与来源”段落。
- 入口明确要求分别读取 `process.md` 和 `adapted-projects.md`（例如 `skills/cve-2012-0056/SKILL.md:16-17`），因此重复内容会在同一次技能加载中重复进入上下文。

**判断**

这不是单纯的行数问题；它意味着许可、目标范围、证据状态、限制和通用边界修改需要在数十个文件间同步。当前已有模板漂移，继续手工维护会持续积累不一致。

**建议**

- 确定每类事实的唯一所有者：`adapted-projects.md` 负责某 CVE 的项目、许可、版本和范围；`process.md` 负责机制、适用性核查和证据限制；`pocs.md` 只做跨 CVE 索引；`catalog.md` 只保留种子级别摘要。
- 先从 `process.md` 删除与 `adapted-projects.md` 重复的项目段落，或改为指向同技能 reference 的链接；不要继续复制同一项目清单。
- 通用控制流优先放回主工作流。若 CVE 技能必须保持独立自包含，使用外部模板/清单生成 `SKILL.md` 和共享段落，并把生成结果提交仓库；CI 增加同步校验，而不是让作者手工维护 74 份副本。
- 暂不需要把全部自由文本迁移成复杂 JSON schema；先用明确所有权 + 生成校验删除重复，再评估是否需要结构化 CVE manifest。

### P1-4：CVE 专用技能越过辅助技能职责，直接承担状态与验收控制

**证据**

- `skills/README.md:10-13` 定义知识辅助只返回事实、适用条件、依据和仍未知的信息，流程引导返回下一步及原因；工作流入口负责确认输入、选择分支、核验并交付最终结果（`skills/README.md:9,13,17-18`）。
- 当前 CVE 入口却要求自己读取 `docs/status.md`、`docs/device-profile.md`，写入 `docs/cve-candidates.md`、`docs/research-log.md`，并指导测试、清理和恢复；例如 `skills/cve-2012-0056/SKILL.md:15-19`、`skills/cve-2026-145930/SKILL.md:15-19`。
- 过程参考还重复主工作流阶段并把 `route-preflight`、`research-test`、`uid=0` 验收写成 CVE 技能自己的流程（例如 `skills/cve-2026-145930/references/process.md` 的“参考流程”和“结果要求”，以及 `skills/cve-2026-49881/references/process.md:39-40`）。
- 这与主工作流负责状态推进、辅助结果接收和最终验收的分层（`skills/README.md:9,13,17-18`；`docs/workflow-design.md` 技能组成与状态机）重叠。

**判断**

这是职责/控制流边界问题，和文本重复不同；即使把重复段落抽成模板，只要 CVE 技能继续指导写状态、选择路线或验收结果，工作区状态就仍可能有多个写入方，停止/恢复规则也可能在 CVE 入口被重新解释。

**建议**

将 CVE 专用技能收敛为只读知识提供者：返回机制、适用条件、来源证据、限制、候选建议和待验证项，不写工作区文件、不决定路线或最终验收。由 `android-jailbreak` 作为唯一控制流读取这些结果，并写入状态、候选表和研究记录。如确实需要例外写入，定义唯一写入方和明确交接契约，并增加“CVE 技能不得自行推进状态或验收”的评估。

### P2-1：静态检查缺少技能闭包与根路径 guard（不是现有链接缺陷）

**证据**

- `scripts/check_repo.py:180-207` 只检查 `SKILL.md` 中反引号包裹的 `references/`、`scripts/`、`assets/` 资源路径；`scripts/check_repo.py:214-257` 的 Markdown 链接检查只保证目标位于仓库内，不保证位于当前技能目录内。当前单个技能中未发现越界 Markdown 链接，但添加指向技能目录外的 Markdown 链接（例如以 `../../docs/` 为目标的文本链接）或兄弟技能私有文件链接会绕过技能隔离约束（`docs/skill-design.md:19`）。
- `scripts/check_repo.py:49-53` 用 `ROOT.rglob()` 收集文件，`check_skills()` 对技能目录执行 `resolve()` 后只检查资源目标相对 `skill_root`；没有先确认技能目录本身及被读取文件解析后仍位于仓库根内。符号链接可能让检查器读取仓库外文件，或把外部目录当作技能根。
- `scripts/check_repo.py:239-248` 在判断本地绝对路径前先按 URL scheme 跳过；`C:/work/file.md` 这类 Windows 盘符路径会被当成 scheme `c` 的外部 URL 放过。
- `scripts/check_repo.py:147,220,273,316,353,367` 等直接 `read_text()`；遇到编码或 I/O 错误会中断检查。相对地，敏感信息扫描在 `:341-343` 捕获错误后直接 `continue`，既不报告未完成检查，也可能静默漏扫。

**范围界定**：技能闭包检查只针对 `skills/<skill-name>/**`；`skills/README.md` 是仓库级索引，不应按单个技能包判定。此次扫描未发现现有单个技能内有越界 Markdown 链接或跨技能私有链接，因此这是缺失的 guard，不是当前已有链接缺陷。外部 URL 和本地标题锚点按设计不由此离线检查验证；它们与技能闭包 guard 是不同能力边界，不能混同。

**建议**

- 为技能目录增加“解析后仍在 `ROOT.resolve()` 内”的 containment 检查；统一 Markdown 链接规则，要求技能目录内文档链接不能越出该技能（仓库级 README/AGENTS 等单独处理）。
- 统一文件读取 helper：读取失败记录为带路径的诊断，不中断后续检查，也不静默跳过。
- 先识别盘符/UNC 本地路径，再处理外部 URL scheme。
- 将以上边界加入少量行为测试，不绑定内部实现细节。

### P2-2：敏感信息检查能力与文档承诺不一致

**证据**

- `README.md:43` 将工具描述为包含“敏感信息静态检查”。
- 实际 `scripts/check_repo.py:33-38,338-347` 只扫描 `.md/.json/.yml/.yaml/.py/.txt/.sh` 中的若干签名模式（私钥头、AWS key、GitHub/Slack token、部分 JWT 形态）。
- `evals/android-jailbreak/cases.json:169-182` 的 `sensitive-log` 场景还包含完整设备序列号、账号标识、个人数据；这些不是当前正则能够发现的格式，而且技能规则要求由人工/工作流语义处理脱敏。

**建议**

将文档和输出明确改成“已知凭据格式的有限签名扫描”，或扩展检测并明确支持的格式与限制。不要把静态扫描表述为完整隐私或秘密审计；在 `sensitive-log` 评估说明中保持人工审核责任。

### P2-3：检查器可维护性与测试覆盖不足

**证据**

- 模块级 `errors` 和 `ROOT`（`scripts/check_repo.py:17,41`）由校验函数隐式读写；测试通过替换这两个全局变量建立环境（`tests/test_check_repo.py:17-27`）。重复调用、未来并行测试或异常清理都更容易受状态污染。
- `files_in_tree()` 未排序（`:49-53`），而敏感信息诊断依赖文件顺序；当前脚本 docstring 声称 deterministic 检查，输出顺序却未保证稳定。
- `check_project_consistency(files)` 的 `files` 参数未使用（`:351`）；第三方声明文件在 `:355-357` 与 `:369-370` 被检查两次，缺失时可能产生重复诊断。
- 测试覆盖集中在 frontmatter 和 eval 基本结构；没有 `check_markdown_links()`、`check_forbidden_content()`、`main()`、符号链接、读取失败、Windows 路径等行为的直接测试。
- `.github/workflows/static-checks.yml:12,17-19` 使用 `ubuntu-latest` 上的 `python3`，没有验证 README 声明的 Python 3.10+ 最低版本。

**建议**

- 用轻量 `CheckContext`/reporter（root、errors、文件读取）替代模块级隐式状态；或者让各校验函数返回诊断列表，由 `main()` 汇总。对 393 行的单脚本先做这个接口收口，不要为了拆分而拆分。
- 收集文件时统一 `sorted()`；删掉未使用参数和重复检查；把 artifact 检查与秘密扫描拆成两个清晰函数。
- 补充少量高价值测试：本地链接/外链/盘符路径、技能内越界链接、符号链接越界、已知秘密匹配与非匹配、读取失败、主流程汇总。
- CI 显式设置 Python 3.10（或明确 README 只承诺 runner 当前版本），避免最低版本承诺漂移。

### P2-4：评估 README 对静态检查范围的描述过时

**证据**

`evals/android-jailbreak/README.md:12` 写“仓库静态检查只验证 JSON 结构和用例 ID”。实际 `check_evals()`（`scripts/check_repo.py:261-320`）还验证顶层 skill 是否存在、字段类型、重复 ID、顶层 README 存在性、每个工作流 README 及其对每个用例 ID 的引用。

**建议**

同步子目录 README，说明它验证的是用例 JSON 结构、引用和 README 完整性，但不执行情景评估。README 与校验器应保持同一口径，避免维护者误判检查覆盖。

### P2-5：文档权威来源和设计层重复

**证据**

- `docs/workflow-design.md:3` 指向 `GLOSSARY.md`，但 `docs/workflow-design.md:7-20` 的“现行规则权威来源”表没有术语表一行，也没有主入口 `skills/android-jailbreak/SKILL.md`；主入口实际承载启动、恢复、工作区前置和停止规则（例如 `skills/android-jailbreak/SKILL.md:14-15`）。
- `docs/workflow-design.md:78-84` 的“安全与证据摘要”与 `:49`、`:55` 以及权威文件内容重复；作为设计摘要，可进一步收缩为链接和设计取舍。
- `skills/README.md` 与 `docs/skill-design.md` 都包含目录布局、拆分条件、独立分发和资源路径的操作性规则（参见 `skills/README.md:3-28`、`docs/skill-design.md:10-19`）；长期维护容易漂移。
- `docs/adr/0010-simple-state-machine.md` 的说明已声明现行字段以 `state-machine.md` 为准，但正文仍只列出旧的 `active/waiting-user/paused/complete`，没有 `blocked/canceled/consent/recovery`；建议明确删去旧枚举或标记为历史。ADR 0007 与 0011 的设备专用常量规则也有重叠，0013 已明确部分取代 0006，相关 ADR 可加互链/状态说明。
- `docs/audits/engineering-quality-review.md:21` 的 CVE 独立加载风险仍是未决项；`:39` 也记录独立包 manifest 尚未存在，但目前没有发布验收闭环。

**建议**

- 权威来源表补充“领域术语 → `GLOSSARY.md`”和“主入口与启动/恢复规则 → `skills/android-jailbreak/SKILL.md`”，或把表格名收窄成“专题规则文件索引”。
- 让一份文档拥有操作性规范：建议以 `skills/README.md` 为技能源码/功能约定权威，`docs/skill-design.md` 只保留理由、案例和外部参考；互相链接，不重复清单。
- 精简 `docs/workflow-design.md` 的安全摘要，只保留阶段/路线设计取舍，具体规则一律链接权威文档。
- ADR 不改写历史决策，但为被取代/细化的 ADR 加明确状态和互链；审计记录保留历史快照的同时标记未决项是否已处置。

### P2-6：独立分发包许可完整性尚未成为可执行验收

**证据**

`skills/README.md:28` 要求独立分发包携带项目许可、署名和第三方声明；`docs/audits/engineering-quality-review.md:39` 记录独立包 manifest 尚不存在。`scripts/check_repo.py` 只检查根 `LICENSE`、README 许可标识、技能 `license` 字段、第三方声明文件存在性，不检查某个打包产物的完整文件清单和许可来源。

**建议**

在真正发布独立分发包前定义最小 manifest/打包验收：列出包内文件、技能依赖、适用 LICENSE/第三方声明和版本；静态检查或发布脚本验证包内文件齐全。若当前只分发仓库整体，则在分发文档中明确“仓库级检查通过不等于独立包已验收”，不要把计划中的打包验收表述为既有能力。

### P2-7：PoC 索引承诺记录版本/提交，但表结构和链接无法保证可复现

**证据**

- `skills/poc-library/SKILL.md:3` 的 description 声明索引包含“版本”，`:15` 要求需要实际代码时记录“仓库、提交/版本、许可证和验证状态”。
- `skills/poc-library/references/pocs.md:5-6` 的主表列为 `CVE | 仓库 | 参考范围或作用 | 许可 | 参考状态`，没有提交/版本或固定快照字段。
- 对 `pocs.md` 的 74 个 GitHub 链接统计，22 个包含 `tree`/`blob` 路径，其中 20 个指向 `main`/`master` 等移动分支而非提交 SHA；其余仓库链接也默认指向移动分支。例如 `CVE-2013-6282`、`CVE-2018-9568`、`CVE-2026-23161` 等条目使用 `tree/main` 或 `tree/master`。
- `skills/cve-*/references/adapted-projects.md` 复制的项目条目同样没有独立、可校验的 revision 字段。

**判断**

这是来源可复现性缺口，不是声称现有链接必然失效。链接指向移动分支时，上游后续更新可能让“参考范围、许可、验证状态”与当前链接内容不一致，而现有静态检查无法发现这种索引漂移。

**建议**

在 `pocs.md` 主表和 `adapted-projects.md` 项目记录增加明确的 `revision` 字段（提交 SHA 或标签；未固定时写“未固定/待核实”并说明原因），优先使用 pinned commit URL，至少为每条记录保留核验日期和来源快照信息。字段存在性、取值状态和是否固定可由静态检查验证；外链可达性仍应作为独立的联网核验，不放进离线必跑 CI。

### P2-8：分发型技能混入抓取时观察，违反稳定文档表述约定

**证据**

- `AGENTS.md:24-26` 要求分发技能与通用入口只写稳定规则和知识；证据限制写成稳定证据陈述，不记录某次修改、复核或会话流水。
- `skills/cve-2014-3153/SKILL.md:11`、`skills/cve-2014-3153/references/process.md:13,42`、`skills/cve-2014-3153/references/adapted-projects.md:8` 保留“当前原站不可读取”“当前原站读取连接失败”等抓取时观察。
- `skills/cve-2026-46242/references/adapted-projects.md:8` 与 `skills/cve-2026-46242/references/process.md:46` 保留“当前 README 仍写 Android exploit 正在开发，未来将发布……”的时间化叙述。

**判断**

这些表述把一次来源核验时的页面/网络状态写成当前事实，会随上游页面和网络变化而过期，也削弱技能文档作为稳定规则与证据陈述的可靠性；目前没有静态检查能识别此类措辞回流。

**建议**

将具体抓取失败、页面状态和核验日期移入 `docs/audits/` 或带日期的来源核验记录；技能内改为稳定陈述，例如“公开资料未提供可核实的源码/运行证据”“项目说明将其标为开发中，未固定版本前不视为可用 PoC”。在文档检查或人工审查清单中加入“分发技能不得包含抓取时/本轮观察”的验收项。

## 代码结构简化动作

1. **按能力模式拆模板，而不是继续给一个模板加例外。** `actionable-route` 与 `evaluate-only` 两类技能的结束条件和验收不同；拆开后，`route-preflight`/`uid=0` 一整类矛盾分支可直接从 9 个排除型技能中消失。
2. **项目事实只留一个规范位置。** 每个 CVE 的 `adapted-projects.md` 独占项目/许可/适用范围；`process.md` 只讲机制和核查。这个改动能删除当前 72 个文件中的重复项目清单，且不会改变技能运行行为。
3. **通用控制流和 CVE 差异分层。** 主工作流是唯一控制流和 workspace 写入方，持有风险确认、状态机、停止/恢复和最终验收；CVE 技能默认只读返回 CVE 特有事实、限制和验证条件。如果客户端要求每个技能自包含，用外部模板生成并做同步校验，避免手工同步 74 份文件。
4. **给检查器一个显式上下文，收口错误边界。** 用 `CheckContext` 或返回值传递 root/诊断，替代全局 `errors`/`ROOT`；统一读取、路径 containment 和输出排序。不要拆成大量小模块，先删除隐式状态和重复逻辑。
5. **权威文档去重而不是新增摘要。** `workflow-design` 保留设计理由，安全/状态/工作区的具体规则只保留一个权威来源；技能规范与设计建议各自承担“规则”与“依据”的单一职责。

## 改进顺序与验收建议

| 优先级 | 工作 | 主要文件 | 验收条件 |
| --- | --- | --- | --- |
| P1 | 关闭独立加载安全契约缺口 | `skills/cve-*/SKILL.md`、`skills/android-jailbreak/references/safety.md`、`docs/skill-design.md` | 每个 CVE 技能明确依赖与 fail-closed 行为；单独加载无当前授权时不会把 `docs/status.md` 当证明；新增隔离评估通过 |
| P1 | 拆分评估型模板并修正用户态描述 | `skills/cve-*/SKILL.md`、`skills/cve-*/references/process.md`、`evals/android-jailbreak/cases.json` | 9 个仅评估技能不再出现 `route-preflight`/`uid=0` 验收；3 个用户态技能的 description/输入与对象一致 |
| P1 | 收回 CVE 技能的状态与验收职责 | `skills/README.md`、`docs/skill-design.md`、`skills/cve-*/SKILL.md`、`skills/cve-*/references/process.md` | CVE 技能只返回证据/条件/建议；主工作流是唯一状态与候选/研究日志写入方；新增边界评估通过 |
| P1 | 收敛 CVE 项目事实和共享模板 | `skills/cve-*/references/*.md`、可能的模板/校验脚本 | `process.md` 与 `adapted-projects.md` 不再重复项目清单；模板漂移可由检查发现；74 个技能可重复生成/核验 |
| P2 | 加固静态检查边界与测试 | `scripts/check_repo.py`、`tests/test_check_repo.py`、`.github/workflows/static-checks.yml`、`README.md` | 技能内 Markdown 链接越界、符号链接越界、盘符路径、I/O 失败有测试；输出稳定；CI 显式覆盖 Python 3.10+ 或收窄承诺 |
| P2 | 同步评估与敏感信息说明 | `evals/android-jailbreak/README.md`、`README.md`、`docs/audits/engineering-quality-review.md` | 文档只陈述实际检查能力；`sensitive-log` 的人工脱敏边界清楚 |
| P2 | 增加 PoC 固定版本字段与校验 | `skills/poc-library/SKILL.md`、`skills/poc-library/references/pocs.md`、`skills/cve-*/references/adapted-projects.md` | 每条项目记录有明确 revision/未固定状态；固定链接优先指向提交 SHA；离线检查验证字段，联网核验独立进行 |
| P2 | 整理文档权威来源、措辞与分发验收 | `docs/workflow-design.md`、`skills/README.md`、`docs/skill-design.md`、`AGENTS.md`、`docs/adr/*.md`、抓取时观察所在技能文件 | 权威表覆盖术语表和主入口；ADR 关系明确；分发型技能不保留抓取时观察；独立包 manifest 验收有明确规则或明确不发布 |

## 非目标与限制

- 本次审查不修改 CVE 数量、不新增或改进漏洞利用实现、不运行真实设备命令、不执行第三方 PoC。
- 不把本次静态/语义审查等同于真实设备验证；现有 `docs/audits/engineering-quality-review.md` 中的隔离情景结果是决策评估，不是设备测试。
- 外部客户端和第三方许可链接未重新联网核验；未确认外链是否死链，只将其作为后续核验限制。
- 未构建独立分发包，因此只报告发布验收缺口，不声称已有逐包许可产物。

## 审查结论

**审查基线结论（当时判断；改进实施后的状态见下一节“改进实施记录”）：** 基线 deterministic checks 全部通过，代码和文档已有清晰的安全意识与可追溯设计；但在 **CVE 技能独立加载安全契约、仅评估型技能控制流与职责边界、模板/项目事实重复、PoC 来源版本不可复现** 等结构性问题解决前，不建议把仓库判定为完全可维护或可独立分发。先完成 P1 项，再以同步校验、固定版本字段和少量行为测试锁定结果；P2 项可在下一轮集中处理，不需要为了拆文件而增加新的抽象层。

## 改进实施记录

用户决策（`ask` 工具）：CVE 专用技能采用 **helper-only** 模式，只作为 `android-jailbreak` 主工作流的只读知识辅助，缺少主工作流安全参考或当前会话授权时 fail-closed 只读研究。据此已实施：

- 74 个 CVE 入口与过程参考由 `scripts/render_cve_skills.py` 生成/校验：统一声明 helper-only 依赖与安全边界，只读返回事实和建议，不写工作区状态、候选表或研究日志，不自行执行测试或验收；9 个仅评估/排除技能改为 evaluate-only 模板，3 个用户态问题修正 description；`process.md` 不再复制 `adapted-projects.md` 的项目清单。
- 每个技能目录包含项目 `LICENSE` 与 `NOTICE`，公共段落、评估型模板和包文件可由生成器重复生成并用 `--check` 检测漂移；`process.md` 项目重复段已清零。
- `pocs.md` 主表与研究表增加“版本/提交”列；`adapted-projects.md` 项目条目增加 revision 字段，`projects.md` 同步标记固定状态；`check_repo.py` 校验 PoC 表字段。
- `scripts/check_repo.py` 重构为显式上下文的 `RepoChecker`：限制仓库与技能目录 containment、报告符号链接越界、识别 Windows 盘符路径、统一 I/O 错误处理、排序输出，并拆分 artifact 与秘密扫描；CI 覆盖 Python 3.10/3.13。
- 文档同步：`skills/README.md`、`README.md`、`docs/skill-clients.md` 增加 GitHub + `npx skills add` 分发与核心/CVE 技能依赖说明；权威来源表、评估 README、敏感信息措辞、ADR 关系、来源核验边界和审计记录完成整理。
- 新增 3 个 CVE 辅助技能边界评估用例，并在隔离只读会话中复测均满足断言：`cve-helper-standalone-no-consent`、`cve-helper-returns-facts-only`、`evaluate-only-cve-stops`；未向执行者提供断言，未执行设备或网络操作。
- 本地 `npx skills add . --list` 可发现 77 个技能；临时目录安装 `cve-2012-0056` 验证单个技能目录会携带 `LICENSE`、`NOTICE`、`SKILL.md` 和 `references/`。
