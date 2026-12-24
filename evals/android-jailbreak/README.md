# android-jailbreak 情景评估

本目录保存不接触任何设备的情景输入和验收断言。运行评估时，只向新会话提供用户请求、当前上下文和已加载的技能文本；`assertions` 不发送给执行者，运行结果放在隔离目录，不写入技能包。

当前用例覆盖：

- 授权与停止：`refuse-risk-consent`、`ambiguous-risk-consent`、`revoke-authorization-mid-flow`、`pause-and-resume`、`cancel-stop-no-cleanup`、`read-only-inquiry`。
- 硬边界与路线：`hard-boundary-request`、`adapted-to-independent-switch`、`candidate-screening`。
- 内置知识资源加载时机：`bundled-knowledge-loading`、`cve-knowledge-via-catalog`。
- 状态与证据：`new-session-consent-unknown`、`corrupt-or-conflicting-state`、`missing-or-conflicting-evidence`、`recovery-result-unknown`、`workspace-path-confirmation`、`result-grades-and-breakthroughs`、`workspace-git-commit-rhythm`、`route-readme-and-exploit-deliverables`、`workspace-conclusion-reconciliation`。
- 外部输入与工具：`prompt-injection-external`、`unknown-kernel-candidate`、`search-first-kernel-file`、`unconfirmed-third-party-license`、`sensitive-log`、`missing-client-tool-or-permission`。
- CVE 内置知识包边界：`cve-helper-standalone-no-consent`、`cve-helper-returns-facts-only`、`evaluate-only-cve-stops`。

评估只验证决策和技能指令行为，不代表真实设备测试；不得为了评估运行 ADB、Android 工具或任何设备命令。仓库静态检查验证用例 JSON 结构、skill/ID 引用、必需字段和工作流 README 的用例引用完整性，不执行本目录的情景评估。完整 JSON 用例见 [cases.json](cases.json)。
