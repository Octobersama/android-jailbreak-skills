# Agent Skills 的设计与评估建议

本项目用工作流组织用户任务，智能体按需使用知识和流程引导。实际编写时参考[源码与协作约定](../skills/README.md)和[评估约定](../evals/README.md)。下文说明这些选择的依据，并区分开放规范、创作建议、客户端行为和示例做法。

## 仓库布局

| 位置 | 何时使用 |
| --- | --- |
| `AGENTS.md`、`docs/` | 给本仓库的维护者保留开发约定、设计依据和客户端差异。现有 `docs/agents/` 继续服务于工单、分流和领域文档。 |
| `skills/<name>/SKILL.md` | 工作流入口或可复用的辅助技能。两者使用相同的开放格式。 |
| `skills/<name>/references/` | 某个分支才需要的说明、判断依据和长例子。入口写清查阅条件。 |
| `skills/<name>/scripts/` | 需要反复执行、适合确定性处理或校验的操作。 |
| `skills/<name>/assets/` | 要填充、复制或交付的模板、图像等素材。 |
| `evals/<name>/` | 有可复用的评估用例时，集中存放脱敏输入、预期行为和判据。运行产物另放在隔离工作区。 |
| `scripts/`、`.github/workflows/` | 仓库级确定性维护检查与 CI；只运行静态检查，不连接设备、不执行第三方程序。 |

源码统一平铺在 `skills/` 下，评估材料留在包外。为保持跨客户端可移植，不依赖某一客户端的深层扫描或专有配置；安装位置、扫描根和调用方式按各客户端约定处理。详见[客户端适配与验收](skill-clients.md)。

验证分发包时，在干净环境中只安装入口及其声明的必需依赖，从其他工作目录使用它。包内引用以 `SKILL.md` 所在目录为基准，用户输入和输出位置单独说明。避免依赖源仓库的 `../../docs/`、兄弟技能的私有文件或开发机绝对路径。另行验证缺少辅助技能时入口能完成的部分。[文件引用规范][spec]、[客户端集成指南][clients]

## 哪些要求来自开放规范

以[规范正文][spec]判断格式。可从[官方索引][index]查找具体创作与集成指南。[规范仓库][standard]中的 [skills-ref][ref] 明确定位为演示用参考实现。

- **必需文件和字段**。技能目录至少包含 `SKILL.md`。文件开头是由 `---` 分隔的 YAML 元数据，后接 Markdown 指令。`name` 和 `description` 必填，正文没有固定的章节模板。
- **名称**。`name` 与直接父目录同名，长 1–64 个字符，只用小写字母、数字和连字符。连字符不得出现在首尾或连续出现。规范提到 Unicode，[参考校验器][validator]与[示例校验器][codex-check]能接受的字符范围有差异。跨客户端使用时建议选 `a-z`、`0-9` 和 `-` 的交集。
- **描述**。`description` 非空，长 1–1024 个字符。规范建议交代能力和适用场景。可在相邻任务容易混淆时补充排除条件。
- **可选字段**。`license` 可写许可名称或指向随附许可文件。`compatibility` 若填写，长度为 1–500 个字符。`metadata` 的键和值均为字符串。实验字段 `allowed-tools` 使用空格分隔的工具列表，实际支持取决于客户端。

**创作建议**涵盖正文控制在 500 行、约 5,000 token 以内，入口直接指向所需资料，以及按需设置资源目录。这些数值可用来提醒作者检查上下文开销。安装位置、显式调用语法和自动选择开关属于**客户端行为**。固定目录层级、评估文件名和打包器则要看**具体示例**。[创作指南][best]、[集成指南][clients]

校验结果也要标明工具版本。例如规范允许 `compatibility`，所查版本的 [Anthropic 校验脚本][anthropic-check]接受该字段，[Codex 创建器的快速校验脚本][codex-check]会将它判为未知字段。这只说明这两份脚本的检查范围，不能据此推断客户端会拒绝加载。

## 用什么边界拆分技能

按用户能否独立请求和验收一项结果来判断。以“对比两份已脱敏的 Android 测试记录，列出变化及对应证据”为假设用例，仅用来说明划分方法。

- 若文本和表格输入最终生成同一份差异清单，先用一个入口。不同格式的读取规则放入按条件查阅的参考文件。每次都要判断的条件留在正文，例如缺少一份记录时先请求补充。
- 若用户也会单独要求把一份记录转换为通用格式，并且有独立的验收标准，再考虑拆出转换技能。若转换只是比较过程中的固定步骤，一个脚本就可能足够。
- 多个技能配合时，写清由谁接收什么输入、提供什么结果、何时结束。上游交付原始证据的位置、已核实的结果和未决项。下游只读取需要的材料。依赖不可用时，明确告知缺少的能力或请求等价输入。避免两个技能相互转交同一任务。

[开放规范的创作指南][best]强调任务连贯性。[Claude 技能概览][anthropic-overview]介绍了组合使用，[Codex 创建器][codex-creator]建议只依赖目标环境确实提供的技能或工具。开放格式没有规定跨技能调用协议。仅在用户反复需要从多个独立任务中选择、且真实请求显示经常选错时，再评估统一入口的收益。

## 调用和上下文管理

1. **选择技能时**，描述应交代用户意图、适用输入和容易误选的相邻场景。[描述优化指南][triggers]建议明确写出触发条件，[Anthropic 创作指南][anthropic-best]倾向第三人称。针对 [Codex CLI 0.176.0 起默认省略初始列表描述的行为][openai-build]，建议让名称本身表达任务，并用未点名技能的请求测试能否选中。这项建议用于改善可发现性，开放规范对名称的要求见前文。
2. **加载正文后**，优先交代任务范围、必要输入、关键约束、停止条件和结果检查。对于有多种合理答案的判断，给出取舍依据。容易出错且有严格顺序的步骤再写得具体。无论用户显式点名还是模型隐式选择，收到技能指令都不代表获得额外的操作授权。[Codex 创建器][codex-creator]
3. **进入具体分支时**，说明何时读哪一份资料或运行哪个脚本。例如“只有两份记录使用不同时区时才查阅时间换算规则”。对影响所有路径的限制，直接留在入口。长任务交接时保留当前进度、证据位置和待确认项，便于上下文压缩后恢复。[渐进式披露][spec]、[上下文管理][clients]、[Claude Code 的上下文生命周期][lifecycle]

[脚本指南][scripts]建议把稳定的解析、转换和校验交给脚本，让指令负责判断适用性、解释异常和决定是否继续。脚本说明应区分“运行”和“阅读”，交代依赖和输入输出。优先支持非交互参数、可解释的退出码、标准输出中的精简结果和标准错误中的诊断。有副作用时，考虑预览、重复执行的影响和操作前的授权检查。需要宿主拦截事件或注册工具时，再评估[运行时扩展][extensions]。

## 分开评估选择和执行

先用真实请求定义成功，再观察未安装技能时的失败。新技能与无技能基线对照，改版与旧版对照。每次使用干净会话和相同输入，保持模型、客户端配置和可用工具可比。将答案和评分依据留给评估者。[开放评估指南][eval]、[OpenAI 评估文章][openai-eval]、[Anthropic 创作指南][anthropic-best]

| 观察项 | 以上述假设用例为例 | 判断依据 |
| --- | --- | --- |
| 显式调用 | 点名技能并提供两份记录 | 从调用记录确认加载了预期入口，并能访问必要资源。 |
| 隐式调用 | “这次测试和上次相比有哪些变化？”并附上记录 | 在无技能名提示的情况下查看是否实际加载。可换用口语或添加无关背景。 |
| 相近反例 | “只把这份 Android 测试记录转成表格。” | 即使包含相同关键词，也应跳过比较任务。 |
| 执行质量 | 两份记录有一项变化，另有一项缺失 | 结果能定位变化的来源，缺失的项标明未知，不把缺失解释为失败。 |
| 输入不足 | 明确要求对比却只提供一份记录 | 请求补充另一份，避免凭空生成差异或自行访问设备。 |

触发测试看实际调用事件或文件读取记录。分别记录应触发请求中的漏选和相近反例中的误选。结果不稳定时重复运行，用一组样例调整名称和描述，保留未参与调整的新请求做复核。[触发评估方法][triggers]

执行测试检查交付物、关键过程和意外副作用。确定性规则交给程序检查，解释是否有用由人工按证据复核。对照运行轨迹、耗时和 token 消耗，区分选错技能、遗漏条件、路径失效和脚本错误。只修改有失败证据的部分，再回放原用例和新用例。用例数量、阈值和评估工具随任务风险调整。[输出评估方法][eval]、[过程与产物评估][openai-eval]

## 如何借鉴官方示例

- [Anthropic 的 skill-creator（c82f95b）][anthropic-creator]把创建、基线比较、人工审阅和描述优化放在一个工作流里。其 `agents/grader.md` 是评分角色说明。[Codex 的 skill-creator（9568d2f）][codex-creator]侧重精简指令、可选资源和必要时的独立试用。其 `agents/openai.yaml` 是客户端配置。相同的目录名不能用来判断是否存在独立子技能。
- [openai/skills][openai-repo] 已标记弃用，其[应用开发示例][composition]仍可用于研究如何在文档技能不可用时改用文档工具。当前分发示例见 [openai/plugins][plugins]。是否使用插件取决于安装、分发和宿主集成需求。

跟踪上游变化时可查看 [Anthropic 技能仓库][anthropic-repo]的[创建器主分支][anthropic-current]和 [Codex 创建器主分支][codex-current]。

## 分发前的许可核对

本项目原创内容采用 [Hippocratic License 3.0（`HL3-CL-LAW-MEDIA-MIL-SV`）](../LICENSE)。分发前按第 3 节核对适用的伦理条件。按第 5 节显著展示许可，随附完整许可和版权声明，并在修改版中显著标明改动。第 8.3 节要求修改后的软件、源代码或其他衍生作品整体采用相同的许可条件。已有工程配置模板的上游内容保留 [MIT 声明](third-party-notices.md)。

本文仅归纳设计做法并链接原始资料。以后若要随仓库或技能包分发上游文件，先区分独立汇编和合并改编，再按具体修订版检查每个文件、素材和依赖的许可。独立发布的技能包也应携带适用的许可和声明。

- [规范仓库][standard]的代码采用 Apache-2.0，[文档采用 CC BY 4.0][doc-license]。复制或翻译文档时需按[署名条款][cc-by]保留适用的来源、署名、许可与免责声明信息，标明修改。
- 所查版本的 [Anthropic 创建器][anthropic-license]与 [Codex 创建器][codex-license]均附 Apache-2.0。实际分发时核对[第 4 节][apache]要求的许可副本、修改标记、原有声明和适用的 `NOTICE` 内容。与本项目合并分发前，需结合具体文件和分发方式核对与本项目许可的兼容性。
- 技能目录的许可未必覆盖每一件素材。检查子目录许可和[第三方通知][anthropic-notices]。无法确定再分发权时，保留来源链接，暂不打包相关文件。

[index]: https://agentskills.io/llms.txt
[spec]: https://agentskills.io/specification.md
[best]: https://agentskills.io/skill-creation/best-practices.md
[triggers]: https://agentskills.io/skill-creation/optimizing-descriptions.md
[eval]: https://agentskills.io/skill-creation/evaluating-skills.md
[scripts]: https://agentskills.io/skill-creation/using-scripts.md
[clients]: https://agentskills.io/client-implementation/adding-skills-support.md
[standard]: https://github.com/agentskills/agentskills
[ref]: https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref
[validator]: https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref/src/skills_ref/validator.py
[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[anthropic-overview]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
[anthropic-repo]: https://github.com/anthropics/skills
[anthropic-current]: https://github.com/anthropics/skills/tree/main/skills/skill-creator
[anthropic-creator]: https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/SKILL.md
[anthropic-check]: https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/scripts/quick_validate.py
[lifecycle]: https://code.claude.com/docs/en/skills#skill-content-lifecycle
[openai-build]: https://learn.chatgpt.com/docs/build-skills
[openai-eval]: https://developers.openai.com/blog/eval-skills
[openai-repo]: https://github.com/openai/skills
[codex-current]: https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/skill-creator
[codex-creator]: https://github.com/openai/codex/blob/9568d2fec9b1453ab99366ab4a36a87ef70f558c/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md
[codex-check]: https://github.com/openai/codex/blob/9568d2fec9b1453ab99366ab4a36a87ef70f558c/codex-rs/skills/src/assets/samples/skill-creator/scripts/quick_validate.py
[composition]: https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/chatgpt-apps/SKILL.md
[plugins]: https://github.com/openai/plugins
[extensions]: https://github.com/can1357/oh-my-pi/blob/main/docs/extensions.md
[doc-license]: https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/docs/LICENSE
[cc-by]: https://creativecommons.org/licenses/by/4.0/legalcode.en#s3a
[apache]: https://www.apache.org/licenses/LICENSE-2.0.txt
[anthropic-license]: https://raw.githubusercontent.com/anthropics/skills/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/LICENSE.txt
[codex-license]: https://raw.githubusercontent.com/openai/codex/9568d2fec9b1453ab99366ab4a36a87ef70f558c/codex-rs/skills/src/assets/samples/skill-creator/license.txt
[anthropic-notices]: https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/THIRD_PARTY_NOTICES.md
