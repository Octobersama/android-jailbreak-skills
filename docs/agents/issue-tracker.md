# 本地 Markdown 工单

每个功能使用一个目录 `.scratch/<feature-slug>/`，首次发布时按需创建。`.scratch/` 是本地工单和需求工作区，不纳入 Git 跟踪，也不随技能分发；需要长期保留的结论写入 `docs/` 或正式文档，不依赖 `.scratch/`。

## 发布和读取

- 需求文档写入 `spec.md`。
- 每张实施工单单独写入 `issues/<NN>-<slug>.md`，在该功能目录内从 `01` 开始依次编号。
- 在工单开头用 `Status:` 记录分流状态，取值见同目录下的 `triage-labels.md`。
- 在工单末尾的 `## Comments` 下追加评论，保留历史记录。
- 收到路径时直接读取对应文件。只有编号时，在当前功能的 `issues/` 中查找。若无法唯一定位，先确认所属功能。

## /wayfinder

- 在 `.scratch/<effort>/map.md` 中维护 `## Notes`、`## Decisions so far` 和 `## Fog`。
- 每个子任务写入该目录下的 `issues/<NN>-<slug>.md`，从 `01` 开始编号。正文写明要回答的问题，`Type:` 取 `research`、`prototype`、`grilling` 或 `task`。
- 子任务用 `Status:` 记录领取和解决状态。若有依赖，在文件开头用 `Blocked by: 01, 02` 这样的格式列出编号。所有依赖均为 `resolved` 后才能领取。
- 选择编号最小、未解决、未被领取且没有阻塞的子任务。开始工作前，写入 `Status: claimed` 并保存。
- 解决后，在 `## Answer` 下追加答案，将状态改为 `Status: resolved`，再将结论摘要和子任务链接写入 `map.md` 的 `## Decisions so far`。
