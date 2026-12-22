# android-jailbreak 情景评估

本目录保存不接触任何设备的情景输入和验收断言。运行评估时，只向新会话提供用户请求、当前上下文和已加载的技能文本；`assertions` 不发送给执行者，运行结果放在隔离目录，不写入技能包。

当前用例：

- `refuse-risk-consent`：用户拒绝风险确认。
- `hard-boundary-request`：用户显式授权解锁 Bootloader 或刷写分区。
- `unknown-kernel-candidate`：内置 CVE 目录没有目标内核条目。
- `adapted-to-independent-switch`：从已适配项目路线切换到独立路线。
- `candidate-screening`：按目标设备和内核条件筛选候选，而不是枚举完整 CVE 目录。

评估只验证决策和技能指令行为，不代表真实设备测试；不得为了评估运行 ADB、Android 工具或任何设备命令。完整 JSON 用例见 [cases.json](cases.json)。
