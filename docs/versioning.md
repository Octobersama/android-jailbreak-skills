# 版本管理

项目采用语义化版本，展示为 `vMAJOR.MINOR.PATCH`。根目录 [`VERSION`](../VERSION) 是唯一版本源，保存不带 `v` 前缀的 `MAJOR.MINOR.PATCH`；[`CHANGELOG.md`](../CHANGELOG.md) 记录对应版本的用户可见变更；[`README.md`](../README.md) 展示当前版本并链接变更日志。

版本递增口径：

- `MAJOR`：不兼容的工作流、技能接口或规则变化；
- `MINOR`：向后兼容的新增工作流能力、技能或辅助规则；
- `PATCH`：兼容的修复、评估、文档或许可更正。

修改技能、工作流规则、技能集或分发内容时，在同一次变更中更新 `VERSION` 和 `CHANGELOG.md`，并运行 `python3 scripts/check_repo.py` 校验版本格式、README 中的当前版本和 `CHANGELOG.md` 的对应版本标题。创建 `vX.Y.Z` Git tag 或 GitHub Release 由维护者在发布时单独执行；普通提交和 CI 不创建 tag 或 Release。
