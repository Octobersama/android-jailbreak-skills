# 技能的客户端适配与验收

本页依据官方文档与静态源码，比较本地客户端的默认行为。源码取自 [OMP 5fe8db315726](https://github.com/can1357/oh-my-pi/commit/5fe8db315726) 和 [Codex 9568d2fec9b1](https://github.com/openai/codex/commit/9568d2fec9b1)。实际行为还取决于安装版本、运行模式和配置。下文的验收方法供实测时使用。

## 规范与实现的边界

开放规范定义了[技能目录内的格式][spec]。[客户端集成指南][guide]推荐用 `.agents/skills/` 共享技能，各客户端自行决定扫描范围、调用语法和权限。本项目的源码统一放在 [skills/](../skills/README.md) 下。

## 通过 GitHub、skills CLI 与手动安装

推荐使用 [vercel-labs/skills](https://github.com/vercel-labs/skills) 的 `npx skills` 从 GitHub 安装（需要 Node.js 22.20+），仓库只提供一个顶层技能 `android-jailbreak`（`skills/android-jailbreak/SKILL.md`）。同时支持按 [Agent Skills 开放规范][spec] 手动复制完整的 `skills/android-jailbreak/` 目录，或使用其他符合规范的安装器；内置知识包不单独安装。具体命令和目录要求见[技能源码与协作约定](../skills/README.md#安装与分发)。

所查版本的 `skills` CLI 会复制或链接整个技能目录，因此 `references/knowledge/` 下的所有 `GUIDE.md`、参考文件、`LICENSE` 和 `NOTICE` 会随主技能一起到达客户端。CLI 的主发现器是否递归子目录属于具体版本的实现行为，不是开放规范保证；本仓库不依赖该行为：整个分发包只有一个 `SKILL.md`，内部知识入口都是普通 Markdown `GUIDE.md`，因此即使使用 `--full-depth` 或递归扫描 `SKILL.md` 的工具，也不会把知识包当作独立技能。

## 本地发现与调用

| 客户端 | 常用发现位置 | 显式调用 | 隐式调用 |
| --- | --- | --- | --- |
| OMP | 项目 `.omp/skills/`、`.agents/skills/`、`.agent/skills/` 会从启动目录向上查找至仓库根。用户默认位置包括 `~/.omp/agent/skills/`、`~/.agents/skills/`、`~/.agent/skills/`。[原生源码][omp-native]、[共享目录源码][omp-agents] | `/skill:<name> [args]`，受 `skills.enableSkillCommands` 控制。[技能说明][omp-skills] | 向模型展示可见技能的名称和描述，模型按任务选择并读取 `skill://<name>`。[技能说明][omp-skills] |
| Claude Code | 用户 `~/.claude/skills/` 和项目 `.claude/skills/`，项目查找包含启动目录至仓库根的祖先目录。[官方文档][claude] | 消息开头的 `/<name> [args]` 直接调用。[调用位置][claude-call] | 默认根据描述选择，通过 `Skill` 工具调用。`disable-model-invocation` 和 `user-invocable` 分别控制模型与用户入口。[调用控制][claude-control] |
| Codex CLI | 用户 `~/.agents/skills/` 和启动目录至仓库根各层的 `.agents/skills/`。官方另列管理员和内置来源。[官方文档][codex] | 用 `/skills` 选择，或在提示中输入 `$skill-name`。[官方文档][codex] | 0.176.0 起默认初始目录仅含名称和位置，按名称匹配任务。0.175.0 默认还包含描述。[版本差异][codex-desc] |

若要让 OMP 和 Codex 在同一项目发现同一份技能，可考虑 `.agents/skills/`。Claude Code 的[本地目录说明][claude]列出的是 `.claude/skills/`，需单独核对安装位置。

本项目的客户端调用只针对顶层技能 `android-jailbreak`。内置知识包不在客户端技能列表中注册，主工作流用普通文件读取按 `references/knowledge/<包名>/GUIDE.md` 相对路径加载它们，因此不依赖客户端跨技能调用协议，也不要求为内置知识包开启隐式调用开关。

Codex CLI 即使省略初始列表中的描述，仍要求填写 `description`。选择器在没有短描述时会显示它。若需恢复初始列表中的描述，可将 `[features]` 下的 `omit_skill_descriptions` 设为 `false` 后重启。[官方版本说明][codex-desc]、[解析源码][codex-parser]

## OMP 的发现与配置细节

- OMP 默认不会扫描普通仓库顶层的 `skills/`。可将它登记到 `skills.customDirectories`。常规目录和自定义目录都只扫描下一层的 `<name>/SKILL.md`。对于 `skills/group/name/SKILL.md`，扫描根应指向 `skills/group/`。[发现说明][omp-skills]、[扫描源码][omp-scan]、[加载源码][omp-runtime]
- 用户原生默认路径是 `~/.omp/agent/skills/`。配置档案和 agent 目录覆盖会改变实际位置，不能把 `~/.omp/skills/` 当成相同入口。[原生源码][omp-native]、[配置档案说明][omp-loading]
- `skills.enabled` 控制总开关。原生用户和项目来源仍使用 `enablePiUser`、`enablePiProject` 这两个配置名，共享目录来源使用独立的 `enableAgentsUser`、`enableAgentsProject`。[设置源码][omp-settings]、[过滤源码][omp-runtime]
- `ignoredSkills`、`includeSkills` 和 `disabledExtensions` 中的 `skill:<name>` 会影响发现结果。常规扫描时，`manualSkills`、`hide` 和 `disable-model-invocation` 可把技能从模型列表中隐藏，仍可通过 `skill://` 读取或用已启用的命令显式调用。Agent Plugins 包校验更严格，会拒绝 `hide` 等 OMP 专有字段。[技能说明][omp-skills]
- `globs`、`alwaysApply` 在技能中仅为元数据，不会自动触发技能。模型目录还依赖活动工具具备 `readsSkillUris` 能力，单纯发现成功不能证明模型能自行加载。[技能说明][omp-skills]、[提示构建源码][omp-prompt]
- OMP 还兼容项目 `.claude/skills/`、启动目录的 `.codex/skills/` 等来源，但不会因此读取 `~/.claude/skills/` 或 `~/.codex/skills/`。这是 OMP 自己的兼容实现，不能据此推断另两个客户端的行为。[技能说明][omp-skills]

## 包内资源路径与扩展边界

- 主工作流 `SKILL.md` 中的内置资源路径统一以主技能目录为基准写作 `references/knowledge/<包名>/GUIDE.md`；知识包 `GUIDE.md` 自身的 `references/...` 以该知识包目录为基准，跨包引用写作 `../<同级包>/GUIDE.md` 等不越出主技能目录的相对路径。主工作流按客户端解析出的主技能根目录拼接相对路径读取资源，可避开不同客户端对内嵌文件工作目录解释的差异。内置包内部的相对引用只在 `android-jailbreak/` 边界内解析，不使用客户端专有的技能 URI 语法。
- 手动安装时把完整的 `android-jailbreak/` 目录放入客户端技能根目录，保留 `SKILL.md`、`references/`（含 `references/knowledge/`）、`LICENSE`、`NOTICE` 与各包自带许可证；不要把 `references/knowledge/` 下的目录移出或单独复制为顶层技能。Skills CLI 的复制/链接方式与手动安装的验收都以“技能根目录有唯一 `SKILL.md`，其余资源可按相对路径读取”为准。
- OMP 显式调用会附带技能绝对目录，要求相对资源从该目录定位。`skill://<name>/<path>` 在技能目录内解析，拒绝绝对路径和 `..` 越界，资源缺失时不会另找替代文件。[调用模板][omp-invoke]、[协议源码][omp-uri]
- Claude Code 提供 `${CLAUDE_SKILL_DIR}` 定位随技能安装的文件，动态命令本身在会话 shell 的当前目录执行。Codex 的本地技能提示要求相对引用先相对于 `SKILL.md` 所在目录解析。[Claude 变量说明][claude-vars]、[命令工作目录][claude-shell]、[Codex 提示源码][codex-prompt]
- OMP 扩展是能注册工具、命令和事件处理器的 TS/JS 模块。需要这些运行时能力时再考虑扩展。通过 `extensions` 或 `-e` 登记扩展包目录，OMP 可发现包内的 `skills/`。单独登记一个扩展文件不会触发同级技能扫描。[扩展说明][omp-extensions]、[扩展包源码][omp-roots]
- `skill://`、OMP 扩展 API、Claude 的变量替换和 `context: fork`、Codex 的 `agents/openai.yaml` 都需按对应客户端处理，不能作为三者共有能力。Codex 的 `policy.allow_implicit_invocation = false` 保留显式 `$skill` 调用。[OMP 说明][omp-skills]、[Claude 文档][claude]、[Codex 文档][codex]
- 同名技能的处理取决于来源。OMP 会对内容不同的同名技能分配带命名空间的别名。Claude Code 对企业、个人、项目来源依次排序。Codex 允许同名项同时出现在选择器中。遇到同名条目时核对实际加载路径。[OMP 说明][omp-skills]、[Claude 同名规则][claude-collision]、[Codex 文档][codex]

## 分开验收发现、显式调用和隐式调用

1. 在目标安装位置启动新会话，**检查发现结果**。OMP 可用 `omp skill list --json` 查看名称、路径、来源、隐藏状态和警告。Claude Code、Codex 可用 `/skills` 查看本地技能。若需支持从子目录启动，再验证祖先目录中的技能是否可见。[OMP 列表源码][omp-list]、[Claude 文档][claude]、[Codex 文档][codex]
2. **显式调用**时使用表中的客户端语法，核对实际加载的指令、源路径和参数。对于声称可独立安装的技能，单独安装它，从其他工作目录请求使用包内资源；再以手动复制完整技能目录的方式重复核对资源可读性。按客户端的命令开关和调用策略判断预期结果。[OMP 说明][omp-skills]、[Claude 调用控制][claude-control]
3. **隐式调用**时在新会话中只描述任务。观察技能读取或调用记录，再用相似但不适用的请求检查误触发。记录所测版本、模型和有效配置，包括 Codex 初始列表是否展示描述。对仅允许手动调用的技能，检查它能否保持不被自动选择。[Claude 评估说明][claude-eval]、[Codex 版本说明][codex-desc]、[OMP 说明][omp-skills]

[spec]: https://agentskills.io/specification.md
[guide]: https://agentskills.io/client-implementation/adding-skills-support.md
[omp-skills]: https://github.com/can1357/oh-my-pi/blob/main/docs/skills.md
[omp-extensions]: https://github.com/can1357/oh-my-pi/blob/main/docs/extensions.md
[omp-native]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/discovery/builtin.ts#L327-L352
[omp-agents]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/discovery/agents.ts#L126-L168
[omp-runtime]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/extensibility/skills.ts
[omp-scan]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/discovery/helpers.ts#L412-L520
[omp-settings]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/extensibility/settings.ts
[omp-prompt]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/system-prompt.ts#L1083-L1102
[omp-invoke]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/prompts/skills/user-invocation.md
[omp-uri]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/internal-urls/skill-protocol.ts
[omp-roots]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/discovery/omp-extension-roots.ts
[omp-loading]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/docs/extension-loading.md
[omp-list]: https://github.com/can1357/oh-my-pi/blob/5fe8db315726/packages/coding-agent/src/cli/skill-list.ts
[claude]: https://code.claude.com/docs/en/skills
[claude-call]: https://code.claude.com/docs/en/skills#where-you-write-the-skills-name
[claude-control]: https://code.claude.com/docs/en/skills#control-who-invokes-a-skill
[claude-vars]: https://code.claude.com/docs/en/skills#available-string-substitutions
[claude-shell]: https://code.claude.com/docs/en/skills#how-injected-commands-run
[claude-collision]: https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name
[claude-eval]: https://code.claude.com/docs/en/skills#evaluate-and-iterate-on-a-skill
[codex]: https://learn.chatgpt.com/docs/build-skills
[codex-desc]: https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli
[codex-parser]: https://github.com/openai/codex/blob/9568d2fec9b1/codex-rs/skills/src/parser.rs
[codex-prompt]: https://github.com/openai/codex/blob/9568d2fec9b1/codex-rs/ext/skills/src/catalog_prompt.rs
