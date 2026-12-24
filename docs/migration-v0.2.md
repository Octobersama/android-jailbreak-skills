# 从 v0.1.x 迁移到单技能分发

v0.2.0 将仓库从“主技能 + 76 个独立辅助技能/知识包（`poc-library`、`cve-catalog` 与 74 个 `cve-*`）”迁移为单一可安装技能 `android-jailbreak`。所有只读知识包现在位于 `skills/android-jailbreak/references/knowledge/`，入口是普通 Markdown 文档 `GUIDE.md`，随主技能目录一起分发，不再注册为客户端顶层技能。

v0.1.x 安装过的 `cve-catalog`、`poc-library` 和 `cve-*` 技能不会自动从客户端技能目录消失，可能与新的 `android-jailbreak` 技能并存。本说明给出核实和清理方法；目标是只删除确认由本仓库旧版本创建的入口，不误删其他项目、用户自定义技能或工作区文件。

## 1. 备份和记录现状

先记录当前安装情况，不要直接删除整个客户端技能目录：

```bash
# 全局安装清单（使用 --json 便于记录；不要改动输出中的其他技能）
npx skills list -g --json

# 当前项目安装清单
npx skills list --json
```

如有自定义位置、手动复制安装或客户端私有配置，同时记录实际技能目录路径（见[客户端适配与验收](skill-clients.md)）。如果项目根目录有 `skills-lock.json`，先复制或提交前审查它；不要手工批量重写锁文件。

## 2. 安装新的主技能

按[快速开始](../README.md#快速开始)安装唯一的 `android-jailbreak` 技能：

```bash
npx skills add Octobersama/android-jailbreak-skills --skill android-jailbreak
```

手动安装或其他符合 Agent Skills 规范的安装方式同样可行；必须复制完整的 `skills/android-jailbreak/` 目录，包含 `SKILL.md`、`references/`（含 `references/knowledge/`）、`LICENSE` 和 `NOTICE`。若客户端此前已经安装旧的 `android-jailbreak`，按客户端/CLI 的覆盖或更新方式重新安装同一主技能，不要保留两个旧版本并存。

确认新目录中至少有：

```text
android-jailbreak/SKILL.md
android-jailbreak/references/knowledge/poc-library/GUIDE.md
android-jailbreak/references/knowledge/cve-catalog/GUIDE.md
android-jailbreak/references/knowledge/cve-<编号>/GUIDE.md
android-jailbreak/LICENSE
android-jailbreak/NOTICE
```

## 3. 识别旧辅助入口

旧版本可能留下以下顶层技能目录或链接：

- `cve-catalog`
- `poc-library`
- 名称匹配 `cve-<四位年份>-<编号>` 的 CVE 专用技能目录

只清理**能够确认来自本仓库旧版本**的条目。优先依据 `npx skills list`/`npx skills list -g` 的 JSON 清单中的名称、来源、路径和客户端位置进行核对；若是符号链接，查看其目标是否指向 Skills CLI 为你安装的本仓库技能条目。不要仅按目录名在任意目录中做通配删除。

以下情况不要删除：

- 来源不明、同名的其他项目技能或用户自己维护的本地技能；
- 仍被其他项目锁文件或客户端引用的路径；
- 设备工作区、项目源码目录或用户自定义的 `skills/` 内容；
- 任何不在客户端可发现技能目录中的文件。

## 4. 清理旧入口

### 由 Skills CLI 管理的条目

先确认清单中的技能名、安装范围和目标 Agent，再逐个移除本仓库旧辅助技能。不要把 `--all` 当作清理本仓库旧条目的方式；也不要把项目级和全局级清单混在一起。

```bash
# 示例：在全局范围移除一个已核实的旧辅助技能（先在 skills list -g --json 中核对客户端）
npx skills remove -g --skill cve-catalog -a claude-code -y

# 示例：在项目范围移除一个已核实的旧辅助技能（在项目目录执行）
npx skills remove --skill cve-2012-0056 -a claude-code -y
```

将 `claude-code` 替换为你清单中对应的客户端/Agent；不加 `-a` 会清理所有客户端链接，务必先核对。对 `poc-library` 和每一个确认由旧版本安装的 `cve-*` 条目重复同样步骤。实际参数以当前 Skills CLI 的 `remove --help` 为准。

### 手动复制安装的条目

对每个已核实的旧辅助技能目录，先确认其绝对路径属于当前客户端的技能目录，并且内容是旧版本仓库的独立辅助技能（例如旧版目录中含有 `SKILL.md`，且许可/声明或来源记录对应本仓库）。确认后只移除该确切目录：

- 如果它是符号链接，先确认链接目标，再移除链接本身，不要删除目标目录中的其他内容；
- 如果它是普通目录，只删除已核实的单个旧辅助技能目录；
- 不确定来源时保留文件，并在客户端设置中禁用/忽略该技能，记录待人工确认的路径。

若清理后确认某个旧条目已不再安装，但项目的 `skills-lock.json` 仍保留它，优先使用 `npx skills remove` 完成该条目的移除，让 CLI 同步更新锁文件；不要手工删除其他项目的锁条目。手动复制、未被 CLI 跟踪的旧目录通常不在锁文件中。

不能确认来源的残留入口不要强制清理；它不会破坏新 `android-jailbreak` 的内部资源读取，但可能继续出现在客户端技能列表中，应人工核对后再处理。

## 5. 验证结果

1. 用 `npx skills list -g --json` / `npx skills list --json` 或客户端技能列表确认：来自本仓库的顶层技能只剩 `android-jailbreak`。
2. 确认 `android-jailbreak` 安装目录内有 `references/knowledge/poc-library/GUIDE.md`、`references/knowledge/cve-catalog/GUIDE.md` 和预期覆盖范围内的 `cve-*/GUIDE.md`，且整个技能目录内只有根目录的 `SKILL.md`。
3. 从一个与源仓库无关的工作目录启动新会话，调用 `android-jailbreak`，分别验证主技能 `SKILL.md` 的相对路径和内嵌知识包的 `GUIDE.md` 可读取；不要在未确认授权时调用 ADB。
4. 如果项目使用 `skills-lock.json`，对照安装/移除后的实际技能清单审查锁文件差异，确保没有删除其他项目的条目。若旧辅助技能已无法通过移除命令清理，保留记录并人工检查，不要用全局通配命令。

## 行为差异与常见问题

- **旧命令不再有效**：v0.1.x 的 `--skill cve-catalog`、`--skill poc-library` 或 `--skill cve-*` 单独安装命令不再适用。安装 `android-jailbreak` 后，主工作流通过 `references/knowledge/` 读取知识资源。
- **知识包不是独立技能**：它们使用 `GUIDE.md` 和普通 `references/` 文档，不包含 `SKILL.md`，不会出现在客户端技能选择器中。不要尝试用客户端技能调用命令直接唤起它们。
- **不会因为启动主技能而加载全部知识**：主工作流按任务阶段读取所需 `GUIDE.md` 和相关参考条目；上下文压缩或恢复时按需要重新读取。
- **旧技能残留不等于新技能损坏**：如果清理不确认来源，先保留并禁用误显示入口，再核实客户端目录；不要删除其他项目的技能。
