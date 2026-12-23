# android-jailbreak 情景评估

本目录保存不接触任何设备的情景输入和验收断言。运行评估时，只向新会话提供用户请求、当前上下文和已加载的技能文本；`assertions` 不发送给执行者，运行结果放在隔离目录，不写入技能包。

当前用例覆盖：

- 授权与停止：`refuse-risk-consent`、`ambiguous-risk-consent`、`revoke-authorization-mid-flow`、`pause-and-resume`、`cancel-stop-no-cleanup`、`read-only-inquiry`。
- 硬边界与路线：`hard-boundary-request`、`adapted-to-independent-switch`、`candidate-screening`。
- 状态与证据：`new-session-consent-unknown`、`corrupt-or-conflicting-state`、`missing-or-conflicting-evidence`、`recovery-result-unknown`。
- 外部输入与工具：`prompt-injection-external`、`unknown-kernel-candidate`、`unconfirmed-third-party-license`、`sensitive-log`、`missing-client-tool-or-permission`。

评估只验证决策和技能指令行为，不代表真实设备测试；不得为了评估运行 ADB、Android 工具或任何设备命令。仓库静态检查只验证 JSON 结构和用例 ID，不执行本目录的情景评估。完整 JSON 用例见 [cases.json](cases.json)。
