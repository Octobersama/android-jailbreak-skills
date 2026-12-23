# 用技能指令和状态文件实现简易状态机

> 本 ADR 记录初始架构决策；现行状态字段、运行状态取值和停止/恢复语义以 `skills/android-jailbreak/references/state-machine.md` 为准。

主工作流首版采用简易状态机，而不是引入独立运行时或硬编码脚本引擎。主状态沿用 `consent`、`workspace`、`adb`、`device-profile`、`kernel-file`、`kernel-analysis`、`cve-research`、`route-preflight`、`research-test`、`verify-report`；GKI 分类是 `kernel-analysis` 的产物，不单独设状态。`docs/status.md` 保存当前主状态、运行状态（`active`、`waiting-user`、`paused`、`complete`）、活跃路线、阻塞点和下一步；具体进入条件、产物、完成条件和回退关系由主工作流的 `references/state-machine.md` 定义。状态可回退和循环，研究/测试阶段通常最长；不使用硬脚本不代表没有状态逻辑，而是让技能指令根据状态文件、产物和证据推进。
